import { fillApplicationFields } from './form-fields.js'

const host = 'com.nexaplyx.agent'
const pending = new Map()
let connection

function native(action, details) {
  if (!connection) {
    connection = chrome.runtime.connectNative(host)
    connection.onMessage.addListener(reply => {
      const waiter = pending.get(reply.id)
      if (!waiter) return
      pending.delete(reply.id)
      clearTimeout(waiter.timer)
      waiter.resolve(reply)
    })
    connection.onDisconnect.addListener(() => {
      // Read lastError to prevent an unchecked platform error.
      void chrome.runtime.lastError
      connection = undefined
      for (const waiter of pending.values()) {
        clearTimeout(waiter.timer)
        waiter.resolve({ error: 'Native host unavailable. Start the desktop app and check Chrome setup.' })
      }
      pending.clear()
    })
  }
  return new Promise(resolve => {
    const id = crypto.randomUUID()
    const timer = setTimeout(() => {
      pending.delete(id)
      resolve({ error: 'The local agent did not respond.' })
    }, 12000)
    pending.set(id, { resolve, timer })
    connection.postMessage({ ...details, id, version: 1, action })
  })
}

async function process(message) {
  if (!message || !['pair', 'status', 'start', 'pause', 'resume', 'disconnect', 'dashboard', 'form-contact', 'form-profile', 'form-resume'].includes(message.action)) {
    return { error: 'Unknown extension action.' }
  }
  const { session } = await chrome.storage.session.get('session')
  if (['form-contact', 'form-profile', 'form-resume'].includes(message.action)) {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true })
    if (!tab?.id || !tab.url?.startsWith('https://') || tab.url !== message.url) return { error: 'Reopen the extension on the intended application tab.' }
    const result = await native(message.action, { session, job_id: message.job_id, url: tab.url })
    if (!result.data) return result
    const [filled] = await chrome.scripting.executeScript({
      target: { tabId: tab.id }, func: fillApplicationFields, args: [tab.url, message.action, result.data],
    })
    return { data: { count: filled.result } }
  }
  const response = await native(message.action, {
    session: session ?? '',
    analysis_mode: message.analysis_mode === 'local' ? 'local' : 'gemini',
    code: typeof message.code === 'string' ? message.code.trim().slice(0, 64) : '',
    url: typeof message.url === 'string' ? message.url.trim().slice(0, 3000) : '',
    job_id: Number.isSafeInteger(message.job_id) ? message.job_id : 0,
  })
  if (message.action === 'pair' && response.data?.session) {
    await chrome.storage.session.set({ session: response.data.session })
    return { data: { paired: true } }
  }
  if (response.status === 401 || message.action === 'disconnect') {
    await chrome.storage.session.remove('session')
  }
  if (message.action === 'dashboard' && response.data) {
    const { code, port } = response.data
    if (Number.isSafeInteger(port) && port > 0 && port < 65536 && /^[\w-]{43}$/.test(code)) {
      await chrome.tabs.create({ url: 'http://127.0.0.1:' + port + '/#pair=' + encodeURIComponent(code) })
      return { data: { opened: true } }
    }
    return { error: 'Invalid dashboard address.' }
  }
  return response
}

chrome.runtime.onMessage.addListener((message, sender, reply) => {
  if (sender.id !== chrome.runtime.id || sender.url !== chrome.runtime.getURL('workspace.html')) return false
  process(message).then(reply, () => reply({ error: 'Unable to reach the local agent.' }))
  return true
})

// The hosted tracker can open an editable draft. Starting a job requires a click inside the extension.
chrome.runtime.onMessageExternal.addListener((message, sender, reply) => {
  if (!['https://nexaplyx-ai.vercel.app', 'https://nexaplyxai.vercel.app'].includes(sender.origin) || sender.frameId !== 0 ||
      message?.action !== 'open-job-draft' || typeof message.url !== 'string' || message.url.length > 3000) return false
  let job
  try { job = new URL(message.url) } catch { return false }
  if (job.protocol !== 'https:' || job.username || job.password || job.port) return false
  const workspace = new URL(chrome.runtime.getURL('workspace.html'))
  workspace.hash = new URLSearchParams({ job: job.href }).toString()
  chrome.tabs.create({ url: workspace.href }).then(() => reply({ opened: true }), () => reply({ opened: false }))
  return true
})
