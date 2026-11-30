const webActions: Record<string, [string, string]> = {
  health: ['GET', '/health'], profile: ['GET', '/api/profile'], saveProfile: ['PUT', '/api/profile'],
  analytics: ['GET', '/api/analytics'],
  jobs: ['GET', '/api/jobs'], enqueue: ['POST', '/api/jobs'],
  connectGemini: ['POST', '/api/gemini/connect'], models: ['GET', '/api/gemini/models'],
  model: ['PUT', '/api/gemini/model'], disconnectGemini: ['DELETE', '/api/gemini'],
  gmailMessages: ['GET', '/api/gmail/messages'], disconnectGmail: ['DELETE', '/api/gmail'],
}

async function webRequest(route: string, method = 'GET', body?: BodyInit, extra?: Record<string, string>) {
  const result = await fetch(route, {
    method, body, redirect: 'error', cache: 'no-store',
    headers: { 'X-Nexaplyx-Web': '1', 'Content-Type': 'application/json', ...extra },
  })
  if (!result.ok) {
    const response = await result.json()
    throw new Error(response.detail || 'The local web service encountered an error.')
  }
  return result
}

const pairing = window.nexaplyx ? null : (() => {
  const code = new URLSearchParams(location.hash.slice(1)).get('pair')
  if (!code) return null
  history.replaceState(null, '', location.pathname)
  return webRequest('/web/exchange', 'POST', JSON.stringify({ code })).then(() => null, error => error)
})()

function pickFile(accept: string): Promise<File | null> {
  return new Promise(resolve => {
    const input = document.createElement('input')
    input.type = 'file'
    input.accept = accept
    input.addEventListener('change', () => resolve(input.files?.[0] ?? null), { once: true })
    input.addEventListener('cancel', () => resolve(null), { once: true })
    input.click()
  })
}

function saveDownload(blob: Blob, name: string) {
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = name
  anchor.click()
  window.setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export async function localWebAction(action: string, payload?: unknown): Promise<unknown> {
  // File and popup functions call their native opening action during the user gesture.
  const job = payload as { id?: number } | undefined
  if (action === 'importProfile' || action === 'exportProfile') {
    const { passphrase } = payload as { passphrase: string }
    if (action === 'exportProfile') {
      const response = await webRequest('/api/profile/backup/export', 'POST', JSON.stringify({ passphrase }))
      const { backup } = await response.json()
      saveDownload(new Blob([backup], { type: 'application/octet-stream' }), 'nexaplyx-profile.nxprofile')
      return { saved: true }
    }
    const file = await pickFile('.nxprofile')
    if (!file) return { cancelled: true }
    if (file.size > 1400000) throw new Error('Choose an encrypted profile file smaller than 1.4 MB.')
    const backup = await file.text()
    return (await webRequest('/api/profile/backup/preview', 'POST', JSON.stringify({ passphrase, backup }))).json()
  }
  if (action === 'openPosting') {
    const id = job?.id
    if (!Number.isSafeInteger(id) || !id || id < 1) throw new Error('Invalid application ID.')
    const win = window.open('about:blank', '_blank')
    if (!win) throw new Error('Allow popups for this local web app to open the posting.')
    win.opener = null
    try {
      const detail = await (await webRequest('/api/jobs/' + id)).json()
      const destination = new URL(detail.url)
      if (destination.protocol !== 'https:' || destination.username || destination.password || destination.port) {
        throw new Error('External navigation is unavailable for this posting.')
      }
      win.location.replace(detail.url)
      return null
    } catch (error) {
      win.close()
      throw error
    }
  }
  if (action === 'importResume' || action === 'connectGmail') {
    const gmail = action === 'connectGmail'
    const file = await pickFile(gmail ? '.json' : '.pdf,.docx,.txt')
    if (!file) return { cancelled: true }
    if (file.size > (gmail ? 64000 : 8000000)) throw new Error('Selected file is too large.')
    const extension = /\.(pdf|docx|txt)$/i.exec(file.name)?.[0].toLowerCase()
    if (!gmail && !extension) throw new Error('Choose a PDF, DOCX or TXT resume.')
    const response = await webRequest(gmail ? '/api/gmail/connect' : '/api/resume/import', 'POST', file,
      { 'X-Document-Name': 'resume' + (extension ?? ''), 'Content-Type': 'application/octet-stream' })
    return response.json()
  }

  const pairingError = await pairing
  if (pairingError && action !== 'health') throw pairingError
  if (Object.hasOwn(webActions, action)) {
    const [method, route] = webActions[action]
    return (await webRequest(route, method, method === 'GET' ? undefined : JSON.stringify(payload))).json()
  }
  if (!Number.isSafeInteger(job?.id) || !job?.id || job.id < 1) throw new Error('Invalid application ID.')
  const route = '/api/jobs/' + job.id
  if (action === 'job') return (await webRequest(route)).json()
  if (action === 'interview') return (await webRequest(route + '/interview')).json()
  if (action === 'outcome') return (await webRequest(route + '/outcome', 'PUT', JSON.stringify(payload))).json()
  if (['answer', 'assist', 'start', 'prepare-local', 'prepare-review', 'submit', 'pause', 'skip'].includes(action)) {
    return (await webRequest(route + '/' + action, 'POST', JSON.stringify(payload))).json()
  }
  const files = {
    openDocument: ['document', `resume-${job.id}.pdf`],
    openCoverLetter: ['cover_letter', `cover-letter-${job.id}.pdf`],
    openEvidence: ['evidence', `receipt-${job.id}.png`],
  } as const
  if (Object.hasOwn(files, action)) {
    const [kind, name] = files[action as keyof typeof files]
    const result = await webRequest(route + '/file/' + kind)
    saveDownload(await result.blob(), name)
    return null
  }
  throw new Error('Unknown local web action.')
}
