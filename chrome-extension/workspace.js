const get = id => document.getElementById(id)
const theme = get('theme')
const savedTheme = localStorage.getItem('nexaplyx-theme')
const preferredTheme = savedTheme === 'light' || savedTheme === 'dark' ? savedTheme : 'system'
theme.value = preferredTheme
document.documentElement.dataset.theme = preferredTheme
theme.addEventListener('change', () => {
  document.documentElement.dataset.theme = theme.value
  localStorage.setItem('nexaplyx-theme', theme.value)
})

const controls = {
  running: 'Pause', submitting: 'Pause', queued: 'Resume', paused: 'Resume', failed: 'Resume',
}
const states = {
  queued: 'Queued', running: 'Preparing application', review: 'Ready for approval', applied: 'Confirmed',
  manual: 'Ready for assisted completion', paused: 'Paused', failed: 'Needs attention',
  needs_answer: 'Screening answer needed in dashboard',
  submitting: 'Submitting', uncertain: 'Verify submission result', skipped: 'Skipped',
}

let activeWindow
let activeUrl
let refreshing = false

async function request(action, fields = {}) {
  const reply = await chrome.runtime.sendMessage({ action, ...fields })
  if (reply.error) throw new Error(reply.error)
  return reply.data
}

async function act(action, fields) {
  try {
    get('message').textContent = ''
    await request(action, fields)
    await refresh()
  } catch (error) {
    get('message').textContent = error.message
  }
}

function jobs(items) {
  const list = get('jobs')
  list.replaceChildren()
  for (const item of items) {
    const row = document.createElement('li')
    let site = item.url
    try { site = new URL(item.url).hostname } catch { /* fallback to the stored label */ }
    row.textContent = '#' + item.id + ' · ' + site + ' · ' + (states[item.state] ?? item.state)
    if (item.confirmation) row.append(' · ' + item.confirmation)
    if (activeUrl && ['review', 'manual'].includes(item.state)) {
      const target = new URL(item.url)
      const active = new URL(activeUrl)
      const jobPath = path => path.replace(/\/$/, '').replace(/\/(?:apply|application)(?:\/(?:applyManually|my-information|my-experience|application-questions|step-[1-9][0-9]?))?$/, '')
      if (target.origin === active.origin && target.search === active.search && target.hash === active.hash &&
          (target.pathname === active.pathname || (jobPath(target.pathname) && jobPath(target.pathname) === jobPath(active.pathname)))) {
        const fill = document.createElement('button')
        fill.type = 'button'
        fill.textContent = 'Fill verified contact fields on ' + active.hostname
        fill.addEventListener('click', async () => {
          try {
            const { count } = await request('form-contact', { job_id: item.id, url: activeUrl })
            get('message').textContent = count ? 'Filled ' + count + ' contact fields. Review the form.' : 'No empty, uniquely labeled contact fields found on an identifiable application form.'
          } catch (error) { get('message').textContent = error.message }
        })
        row.append(document.createElement('br'), fill)
        const professional = document.createElement('button')
        professional.type = 'button'
        professional.textContent = 'Fill verified education, work and profile links on ' + active.hostname
        professional.addEventListener('click', async () => {
          try {
            const { count } = await request('form-profile', { job_id: item.id, url: activeUrl })
            get('message').textContent = count ? 'Filled ' + count + ' profile fields. Review them before continuing.' : 'No matching empty fields with verified profile values.'
          } catch (error) { get('message').textContent = error.message }
        })
        row.append(document.createElement('br'), professional)
        const resume = document.createElement('button')
        resume.type = 'button'
        resume.textContent = 'Share generated resume with ' + active.hostname
        resume.addEventListener('click', async () => {
          try {
            const { count } = await request('form-resume', { job_id: item.id, url: activeUrl })
            get('message').textContent = count ? 'Resume selected. Review the attachment on the employer form.' : 'A unique empty resume upload was unavailable. Attach the PDF from the dashboard.'
          } catch (error) { get('message').textContent = error.message }
        })
        row.append(document.createElement('br'), resume)
      }
    }
    const label = controls[item.state]
    if (label) {
      const button = document.createElement('button')
      button.textContent = label
      button.addEventListener('click', () => void act(label.toLowerCase(), { job_id: item.id }))
      row.append(document.createElement('br'), button)
    }
    list.append(row)
  }
}

async function refresh() {
  if (refreshing) return
  refreshing = true
  try {
    const state = await request('status')
    get('connection').textContent = 'Connected to the local agent'
    get('profile').textContent = (state.profile_verified ? 'Profile verified' : 'Verify your profile in Settings') +
      ' · ' + (state.gemini_configured ? 'Gemini configured' : 'Configure Gemini in Settings')
    get('coverage').textContent = state.fixture ? 'Local recruitment fixture enabled for synthetic testing.' :
      'Start with a public HTTPS job posting. Open the dashboard for document review, submission or employer handoff.'
    get('pair').hidden = true
    get('connected').hidden = false
    get('start-button').disabled = !state.profile_verified || (get('preparation').value === 'gemini' && !state.gemini_configured)
    jobs(state.jobs)
  } catch (error) {
    get('connection').textContent = error.message
    get('pair').hidden = false
    get('connected').hidden = true
  } finally {
    refreshing = false
  }
}

get('pair').addEventListener('submit', event => {
  event.preventDefault()
  const code = get('code').value
  get('code').value = ''
  void act('pair', { code })
})
get('preparation').addEventListener('change', refresh)
get('start').addEventListener('submit', event => {
  event.preventDefault()
  void act('start', { url: get('url').value, analysis_mode: get('preparation').value })
})
for (const action of ['dashboard', 'disconnect']) {
  get(action).addEventListener('click', () => void act(action))
}
get('panel').addEventListener('click', () => {
  if (activeWindow === undefined) return
  chrome.sidePanel.open({ windowId: activeWindow }).catch(error => { get('message').textContent = error.message })
})

const [tab] = await chrome.tabs.query({ active: true, currentWindow: true })
if (tab) {
  activeWindow = tab.windowId
  if (tab.url?.startsWith('https://')) activeUrl = tab.url
  if (/^https?:\/\//.test(tab.url ?? '')) get('url').value = tab.url
}
const draft = new URLSearchParams(location.hash.slice(1)).get('job')
if (draft?.startsWith('https://') && draft.length <= 3000) {
  get('url').value = draft
  history.replaceState(null, '', location.pathname)
}
await refresh()
setInterval(() => { if (!document.hidden) void refresh() }, 4500)
