const { app, BrowserWindow, clipboard, dialog, globalShortcut, ipcMain, Notification, shell } = require('electron')
const { spawn } = require('node:child_process')
const { randomBytes } = require('node:crypto')
const { readFile, stat, writeFile } = require('node:fs/promises')
const path = require('node:path')
const readline = require('node:readline')
const { pathToFileURL } = require('node:url')

let mainWindow
let backend
let endpoint
let token
const root = path.join(__dirname, '..')
const renderer = app.isPackaged
  ? pathToFileURL(path.join(root, 'dist', 'index.html')).href
  : 'http://127.0.0.1:5173/'

function startBackend() {
  token = randomBytes(32).toString('hex')
  const env = { ...process.env, NEXAPLYX_API_TOKEN: token, NEXAPLYX_ENABLE_CHROME: '1' }
  if (app.isPackaged) {
    delete env.NEXAPLYX_TEST_PORTAL
    delete env.NEXAPLYX_DATA
    env.PLAYWRIGHT_BROWSERS_PATH = path.join(process.resourcesPath, 'chromium')
  } else {
    env.PYTHONPATH = [path.join(root, '.deps'), process.env.PYTHONPATH].filter(Boolean).join(path.delimiter)
  }
  const command = app.isPackaged
    ? path.join(process.resourcesPath, 'backend', 'nexaplyx-backend.exe')
    : process.env.NEXAPLYX_PYTHON || 'python'
  backend = spawn(command, app.isPackaged ? [] : ['-m', 'backend.main'], {
    cwd: app.isPackaged ? process.resourcesPath : root, env, windowsHide: true,
    stdio: ['ignore', 'pipe', 'pipe'],
  })
  backend.stderr.resume()
  backend.on('error', () => { endpoint = undefined })
  backend.on('exit', () => { endpoint = undefined })
  readline.createInterface({ input: backend.stdout }).on('line', line => {
    const match = /^NEXAPLYX_PORT=(\d{1,5})$/.exec(line)
    if (match && Number(match[1]) > 0 && Number(match[1]) <= 65535) endpoint = 'http://127.0.0.1:' + match[1]
  })
}

async function request(method, route, data, extraHeaders = {}) {
  if (!endpoint) throw new Error('The local backend is starting or has exited.')
  const result = await fetch(endpoint + route, {
    method, redirect: 'error',
    headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json', ...extraHeaders },
    body: Buffer.isBuffer(data) ? data : data === undefined ? undefined : JSON.stringify(data),
    signal: AbortSignal.timeout(route === '/api/gmail/connect' || route === '/api/gemini/connect' || route === '/api/gmail/messages' ? 240000 : 40000),
  })
  const value = await result.json()
  if (!result.ok) throw new Error(value.detail || 'The local service encountered an error.')
  return value
}

const allowed = {
  health: ['GET', '/health'], profile: ['GET', '/api/profile'], saveProfile: ['PUT', '/api/profile'],
  analytics: ['GET', '/api/analytics'],
  jobs: ['GET', '/api/jobs'], enqueue: ['POST', '/api/jobs'],
  connectGemini: ['POST', '/api/gemini/connect'], models: ['GET', '/api/gemini/models'],
  pairWorker: ['POST', '/api/remote/device'], disconnectWorker: ['DELETE', '/api/remote/device'],
  model: ['PUT', '/api/gemini/model'], disconnectGemini: ['DELETE', '/api/gemini'],
  gmailMessages: ['GET', '/api/gmail/messages'], disconnectGmail: ['DELETE', '/api/gmail'],
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1380, height: 850, minWidth: 850, minHeight: 600, title: 'NEXAPLYX AI',
    backgroundColor: '#09090b',
    webPreferences: {
      contextIsolation: true, sandbox: true, nodeIntegration: false,
      preload: path.join(__dirname, 'preload.cjs'),
    },
  })
  mainWindow.webContents.on('will-navigate', event => event.preventDefault())
  mainWindow.webContents.setWindowOpenHandler(() => ({ action: 'deny' }))
  mainWindow.webContents.session.setPermissionRequestHandler((_contents, _permission, callback) => callback(false))
  if (app.isPackaged) void mainWindow.loadFile(path.join(root, 'dist', 'index.html'))
  else void mainWindow.loadURL(renderer)
}

async function pickFile(gmail) {
  const response = await dialog.showOpenDialog(mainWindow, {
    properties: ['openFile'],
    filters: gmail ? [{ name: 'Google OAuth Desktop client', extensions: ['json'] }]
      : [{ name: 'Resume', extensions: ['pdf', 'docx', 'txt'] }],
  })
  if (response.canceled) return { cancelled: true }
  const file = response.filePaths[0]
  const info = await stat(file)
  if (!info.isFile() || info.size > (gmail ? 64000 : 8000000)) throw new Error('Selected file is too large.')
  const data = await readFile(file)
  return gmail ? request('POST', '/api/gmail/connect', data)
    : request('POST', '/api/resume/import', data, { 'x-document-name': 'resume' + path.extname(file).toLowerCase() })
}

async function transferProfile(action, passphrase) {
  const filters = [{ name: 'Encrypted NEXAPLYX profile', extensions: ['nxprofile'] }]
  if (action === 'exportProfile') {
    const target = await dialog.showSaveDialog(mainWindow, { defaultPath: 'nexaplyx-profile.nxprofile', filters })
    if (target.canceled) return { cancelled: true }
    const { backup } = await request('POST', '/api/profile/backup/export', { passphrase })
    try {
      await writeFile(target.filePath, backup, { encoding: 'utf8', flag: 'wx' })
    } catch (error) {
      if (error.code === 'EEXIST') throw new Error('Choose a new filename for the encrypted profile.')
      throw error
    }
    return { saved: true }
  }
  const selected = await dialog.showOpenDialog(mainWindow, { filters, properties: ['openFile'] })
  if (selected.canceled) return { cancelled: true }
  const file = selected.filePaths[0]
  const info = await stat(file)
  if (!info.isFile() || info.size > 1400000) throw new Error('Choose an encrypted profile file smaller than 1.4 MB.')
  const backup = await readFile(file, 'utf8')
  return request('POST', '/api/profile/backup/preview', { passphrase, backup })
}

ipcMain.handle('nexaplyx:request', async (event, action, payload) => {
  if (!mainWindow || event.sender !== mainWindow.webContents || event.senderFrame !== mainWindow.webContents.mainFrame
      || event.senderFrame.url !== renderer) return { error: 'Untrusted desktop frame.' }
  try {
    if (typeof action !== 'string' || JSON.stringify(payload ?? null).length > 180000) throw new Error('Invalid desktop request.')
    if (Object.hasOwn(allowed, action)) {
      const [method, route] = allowed[action]
      return { data: await request(method, route, method === 'GET' ? undefined : payload) }
    }
    if (action === 'pairChrome') {
      const result = await request('POST', '/api/chrome/pair')
      clipboard.writeText(result.code)
      const copied = result.code
      setTimeout(() => { if (clipboard.readText() === copied) clipboard.clear() }, 120000).unref()
      return { data: null }
    }
    if (action === 'revokeChrome') return { data: await request('POST', '/api/chrome/revoke') }
    if (action === 'openWeb') {
      const pairing = await request('POST', '/api/web/pair')
      await shell.openExternal(endpoint + '/#pair=' + encodeURIComponent(pairing.code))
      return { data: null }
    }
    if (action === 'importResume' || action === 'connectGmail') return { data: await pickFile(action === 'connectGmail') }
    if (action === 'importProfile' || action === 'exportProfile') return { data: await transferProfile(action, payload?.passphrase) }
    if (!Number.isSafeInteger(payload?.id) || payload.id < 1) throw new Error('Invalid application ID.')
    const route = '/api/jobs/' + payload.id
    if (action === 'interview') return { data: await request('GET', route + '/interview') }
    if (action === 'outcome') return { data: await request('PUT', route + '/outcome', { stage: payload.stage }) }
    if (action === 'assist') return { data: await request('POST', route + '/assist', { first_name: payload.first_name, last_name: payload.last_name, attach_resume: payload.attach_resume }) }
    if (action === 'answer') return { data: await request('POST', route + '/answer', { question: payload.question, prompt_id: payload.prompt_id, answer: payload.answer, reusable: payload.reusable }) }
    if (action === 'notify') {
      const job = await request('GET', route)
      const states = { applied: 'Application confirmed', review: 'Application ready for approval', needs_answer: 'Screening answer needed', manual: 'Application ready in NEXAPLYX AI', failed: 'Application needs attention', uncertain: 'Verify the submission result' }
      if (Object.hasOwn(states, job.state) && Notification.isSupported()) {
        new Notification({ title: states[job.state], body: 'Open NEXAPLYX AI to review application #' + job.id + '.' }).show()
      }
      return { data: null }
    }
    if (action === 'job') return { data: await request('GET', route) }
    if (['start', 'prepare-local', 'prepare-review', 'submit', 'pause', 'skip'].includes(action)) return { data: await request('POST', route + '/' + action) }
    const fileKinds = { openDocument: 'document', openCoverLetter: 'cover_letter', openEvidence: 'evidence' }
    if (Object.hasOwn(fileKinds, action)) {
      const result = await request('GET', route + '/file/' + fileKinds[action])
      const error = await shell.openPath(result.path)
      if (error) throw new Error('Windows could not open this file.')
      return { data: null }
    }
    if (action === 'openPosting') {
      const job = await request('GET', route)
      const destination = new URL(job.url)
      if (destination.protocol !== 'https:' || destination.username || destination.password || destination.port) {
        throw new Error('External navigation is unavailable for this posting.')
      }
      await shell.openExternal(job.url)
      return { data: null }
    }
    throw new Error('Unknown desktop action.')
  } catch (error) {
    return { error: error instanceof Error ? error.message : 'Desktop request failed.' }
  }
})

async function emergencyStop() {
  try {
    await request('POST', '/api/assist/stop')
    const jobs = await request('GET', '/api/jobs')
    const current = jobs.find(job => ['running', 'submitting'].includes(job.state))
    if (current) await request('POST', '/api/jobs/' + current.id + '/pause')
  } catch {
    // The renderer displays backend status on its next refresh.
  }
}

if (!app.requestSingleInstanceLock()) app.quit()
else {
  app.on('second-instance', () => mainWindow?.focus())
  app.whenReady().then(() => {
    startBackend()
    createWindow()
    globalShortcut.register('Control+Shift+F12', () => void emergencyStop())
  })
}
app.on('window-all-closed', () => app.quit())
app.on('before-quit', () => {
  globalShortcut.unregisterAll()
  if (backend && !backend.killed) backend.kill()
})
