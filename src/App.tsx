import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react'
import { Activity, ArrowUpRight, Bot, BriefcaseBusiness, FileText, Globe2, LayoutDashboard, ListOrdered, Mail, Settings, ShieldCheck, UserRound, Zap } from 'lucide-react'
import './App.css'
import { localWebAction } from './web'

type Health = { model: string | null; gmail: boolean; profile_verified: boolean; tokens: number; test_portal: boolean }
type Candidate = { name: string; email: string; facts: string[]; preferences: string; verified: boolean }
type Job = { id: number; url: string; state: string; created: string; confirmation: string | null; document: string | null; error: string | null }
type Detail = Job & {
  analysis: { company: string; title: string; location: string; summary: string; required_skills: string[] } | null
  frame?: { url: string; image: string }
  events: { message: string; created: string }[]
  evidence?: string
}
type Inbox = { email: string; messages: { subject?: string; from?: string; date?: string }[] }
type Theme = 'system' | 'dark' | 'light'

declare global {
  interface Window {
    nexaplyx?: { request: (action: string, payload?: unknown) => Promise<{ data?: unknown; error?: string }> }
  }
}

async function api<T>(action: string, payload?: unknown): Promise<T> {
  if (!window.nexaplyx) return await localWebAction(action, payload) as T
  const result = await window.nexaplyx.request(action, payload)
  if (result.error) throw new Error(result.error)
  return result.data as T
}

const navigation = [
  ['Dashboard', LayoutDashboard], ['Live Agent', Bot], ['Candidate Profile', UserRound],
  ['Resume Studio', FileText], ['Applications', BriefcaseBusiness], ['Job Queue', ListOrdered],
  ['Email Center', Mail], ['Settings', Settings],
] as const
type Page = typeof navigation[number][0]
const blank: Candidate = { name: '', email: '', facts: [], preferences: '', verified: false }
const labels: Record<string, string> = {
  queued: 'Queued', running: 'Preparing', paused: 'Paused', failed: 'Needs attention', review: 'Awaiting approval',
  manual: 'Ready for manual application', submitting: 'Submitting', uncertain: 'Submission uncertain',
  applied: 'Applied', skipped: 'Skipped',
}
const status = (job: Job) => labels[job.state] || job.state

function App() {
  const [page, setPage] = useState<Page>('Dashboard')
  const [health, setHealth] = useState<Health | null>(null)
  const [theme, setTheme] = useState<Theme>(() => (localStorage.getItem('theme') as Theme) || 'system')
  const [collapsed, setCollapsed] = useState(false)
  const [jobs, setJobs] = useState<Job[]>([])
  const [alerts, setAlerts] = useState(() => localStorage.getItem('job-alerts') === 'on')
  const lastStates = useRef<Map<number, string> | null>(null)
  const [selected, setSelected] = useState<number | null>(null)
  const [detail, setDetail] = useState<Detail | null>(null)
  const [urls, setUrls] = useState('')
  const [profile, setProfile] = useState<Candidate>(blank)
  const [facts, setFacts] = useState('')
  const [models, setModels] = useState<string[]>([])
  const [inbox, setInbox] = useState<Inbox | null>(null)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [approval, setApproval] = useState(false)
  const [assist, setAssist] = useState(false)
  const [firstName, setFirstName] = useState('')
  const [lastName, setLastName] = useState('')
  const [attachResume, setAttachResume] = useState(false)
  const seenErrors = useRef(new Set<string>())
  const dialogRef = useRef<HTMLDialogElement>(null)

  useEffect(() => { localStorage.setItem('theme', theme) }, [theme])
  useEffect(() => {
    const dialog = dialogRef.current
    if (error || approval || assist) {
      if (dialog && !dialog.open) dialog.showModal()
    } else if (dialog?.open) dialog.close()
  }, [approval, assist, error])

  const refresh = useCallback(async () => {
    const [state, list] = await Promise.all([api<Health>('health'), api<Job[]>('jobs')])
    setHealth(state)
    setJobs(list)
    const previous = lastStates.current
    lastStates.current = new Map(list.map(job => [job.id, job.state]))
    if (alerts && previous) for (const job of list) {
      if (previous.get(job.id) === job.state || !['applied', 'review', 'manual', 'failed', 'uncertain'].includes(job.state)) continue
      if (window.nexaplyx) void api('notify', { id: job.id }).catch(() => undefined)
      else if ('Notification' in window && Notification.permission === 'granted') {
        new Notification(status(job), { body: 'Open NEXAPLYX AI to review application #' + job.id + '.' })
      }
    }
  }, [alerts])

  useEffect(() => {
    let alive = true
    let timer = 0
    const poll = async () => {
      try {
        await refresh()
        if (selected !== null) {
          const current = await api<Detail>('job', { id: selected })
          if (alive) {
            setDetail(current)
            const key = current.id + ':' + current.error
            if (current.error && !seenErrors.current.has(key)) {
              seenErrors.current.add(key)
              setError(current.error)
            }
          }
        }
      } catch { if (alive) setHealth(null) }
      finally { if (alive) timer = window.setTimeout(poll, 1400) }
    }
    void poll()
    return () => { alive = false; window.clearTimeout(timer) }
  }, [refresh, selected])

  async function run(action: () => Promise<void>) {
    setBusy(true)
    setNotice('')
    try { await action(); await refresh() }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Request failed.') }
    finally { setBusy(false) }
  }

  const visit = (next: Page) => {
    setPage(next)
    if (next === 'Candidate Profile') void run(async () => {
      const saved = await api<Candidate | null>('profile')
      if (saved) { setProfile(saved); setFacts(saved.facts.join('\n')) }
    })
  }

  const inspect = (id: number) => { setSelected(id); setDetail(null); setPage('Live Agent') }
  const act = (action: string, id: number) => void run(async () => {
    await api(action, { id })
    if (selected === id) setDetail(await api<Detail>('job', { id }))
  })
  const edit = (values: Partial<Candidate>) => setProfile(current => ({ ...current, verified: false, ...values }))
  const save = (event: FormEvent) => {
    event.preventDefault()
    void run(async () => {
      const saved = await api<Candidate>('saveProfile', { ...profile, facts: facts.split('\n').filter(line => line.trim()) })
      setProfile(saved)
      setFacts(saved.facts.join('\n'))
      setNotice(saved.verified ? 'Verified profile saved.' : 'Profile draft saved.')
    })
  }

  const start = (event: FormEvent) => {
    event.preventDefault()
    void run(async () => {
      const started = await api<{ id: number }>('enqueue', { urls: urls.split('\n').filter(line => line.trim()) })
      setUrls('')
      inspect(started.id)
    })
  }

  const importResume = () => void run(async () => {
    const result = await api<{ cancelled?: boolean; facts: string[] }>('importResume')
    if (!result.cancelled) {
      setFacts(result.facts.join('\n'))
      edit({})
      setPage('Candidate Profile')
      setNotice('Resume text imported. Review each fact before verifying your profile.')
    }
  })

  async function toggleAlerts() {
    if (alerts) {
      localStorage.removeItem('job-alerts')
      setAlerts(false)
      return
    }
    if (!window.nexaplyx && (!('Notification' in window) || await Notification.requestPermission() !== 'granted')) {
      setError('Allow notifications in this browser to enable application alerts.')
      return
    }
    localStorage.setItem('job-alerts', 'on')
    setAlerts(true)
  }

  const closeDialog = () => { setError(''); setApproval(false); setAssist(false) }
  const prepareInEdge = (event: FormEvent) => {
    event.preventDefault()
    if (!detail) return
    const id = detail.id
    closeDialog()
    void run(async () => {
      await api('assist', { id, first_name: firstName.trim(), last_name: lastName.trim(), attach_resume: attachResume })
      setDetail(await api<Detail>('job', { id }))
    })
  }

  const complete = jobs.filter(job => job.state === 'applied').length
  const attention = jobs.filter(job => ['failed', 'uncertain', 'review', 'manual'].includes(job.state)).length

  function jobRows(rows: Job[], empty: string) {
    return rows.length ? <ul className="job-list">{rows.map(job =>
      <li key={job.id}>
        <button className="job-link" onClick={() => inspect(job.id)}><span>{job.url}</span><small>{job.confirmation || job.created}</small></button>
        <span className={job.state === 'applied' ? 'pill success' : 'pill'}>{status(job)}</span>
      </li>)}</ul> : <p className="muted">{empty}</p>
  }

  return <div className={'app theme-' + theme + (collapsed ? ' collapsed' : '')}>
    <aside className="sidebar">
      <button className="brand" onClick={() => setCollapsed(!collapsed)} title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'} aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}>
        <span className="mark"><Zap size={19} fill="currentColor" /></span><strong>NEXAPLYX <em>AI</em></strong>
      </button>
      <nav aria-label="Workspace">{navigation.map(([name, Icon]) =>
        <button key={name} title={name} aria-current={page === name ? 'page' : undefined} onClick={() => visit(name)}>
          <Icon size={18} /><span>{name}</span>
        </button>)}</nav>
      <footer><span className={health ? 'dot online' : 'dot'} /><span>{health ? 'Local backend online' : 'Backend unavailable'}</span></footer>
    </aside>
    <main>
      <header className="topbar"><div><span className="kicker">Career workspace</span><h1>{page}</h1></div>
        <div className="header-status">{window.nexaplyx && <button className="pill" disabled={!health || busy} onClick={() => void run(async () => { await api('openWeb') })}>Open web app <ArrowUpRight size={14}/></button>}<span className="pill"><ShieldCheck size={15} /> Local data</span>
          <button onClick={() => setPage('Settings')} className="pill">{health?.model ? 'Gemini configured' : 'Configure Gemini'} <ArrowUpRight size={14}/></button></div>
      </header>
      <div className="content">
        {!window.nexaplyx && !health && <p className="notice">Use Open web app in NEXAPLYX AI on this computer to connect this tab.</p>}
        {notice && <p className="notice" role="status">{notice}</p>}
        {page === 'Dashboard' && <>
          <form className="start-card" onSubmit={start}>
            <div className="section-heading"><div><span className="kicker">Application preparation</span><h2>One Link. Total Automation.</h2></div><Globe2 size={29} /></div>
            <label htmlFor="urls">Job URLs</label>
            <div className="start-row"><textarea id="urls" rows={2} required value={urls} onChange={event => setUrls(event.target.value)} placeholder="https://job-boards.greenhouse.io/company/jobs/123" />
              <button className="primary" disabled={busy || !health}>Start Agent</button></div>
            <p className="muted">{health?.test_portal ? 'Local recruitment test mode is enabled.' : 'Paste one hosted Greenhouse job link per line.'}</p>
          </form>
          <section className="metrics" aria-label="Application totals">
            {[[jobs.length, 'Tracked applications'], [complete, 'Verified submissions'], [attention, 'Need attention'], [health?.tokens ?? 0, 'Gemini tokens']].map(([value, label]) =>
              <article className="panel metric" key={label}><strong>{value}</strong><span>{label}</span></article>)}
          </section>
          <div className="columns">
            <section className="panel"><h2>Recent applications</h2>{jobRows(jobs.slice(0, 5), 'New applications appear here.')}</section>
            <section className="panel readiness"><h2>Application readiness</h2>
              <button onClick={() => visit('Settings')}><span>Gemini</span><strong>{health?.model || 'Configure'}</strong></button>
              <button onClick={() => visit('Candidate Profile')}><span>Candidate profile</span><strong>{health?.profile_verified ? 'Verified' : 'Verify profile'}</strong></button>
              <button onClick={() => visit('Email Center')}><span>Gmail</span><strong>{health?.gmail ? 'Connected' : 'Connect'}</strong></button>
            </section>
          </div>
        </>}
        {page === 'Candidate Profile' && <form className="panel form" onSubmit={save}>
          <div className="section-heading"><h2>Verified candidate information</h2><button type="button" onClick={importResume} disabled={busy}>Import resume</button></div>
          <div className="fields"><label>Full name<input required maxLength={160} value={profile.name} onChange={e => edit({ name: e.target.value })} /></label>
            <label>Email address<input required type="email" value={profile.email} onChange={e => edit({ email: e.target.value })} /></label></div>
          <label>Experience, education, skills and projects <small>One verified fact per line</small>
            <textarea required rows={10} value={facts} onChange={e => { setFacts(e.target.value); edit({}) }} /></label>
          <label>Job preferences<textarea rows={3} value={profile.preferences} onChange={e => edit({ preferences: e.target.value })} /></label>
          <label className="check"><input type="checkbox" checked={profile.verified} onChange={e => edit({ verified: e.target.checked })} /> I verified the information above.</label>
          <button className="primary" disabled={busy}>Save profile</button>
        </form>}
        {page === 'Live Agent' && (detail ? <div className="workspace">
          <section className="panel"><span className="pill">{status(detail)}</span><h2>{detail.analysis?.title || 'Application'}</h2>
            {detail.analysis && <><p>{detail.analysis.company} · {detail.analysis.location}</p><p className="muted">{detail.analysis.summary}</p>
            <h3>Required skills</h3><ul>{detail.analysis.required_skills.map((skill, index) => <li key={index}>{skill}</li>)}</ul></>}
            {detail.confirmation && <p>Portal reference <strong>{detail.confirmation}</strong></p>}
            <div className="actions">
              {detail.document && <button onClick={() => act('openDocument', detail.id)}>Open resume PDF</button>}
              {detail.evidence && <button onClick={() => act('openEvidence', detail.id)}>Open evidence</button>}
              {detail.state === 'manual' && <>
                <button className="primary" disabled={busy} onClick={() => { setAttachResume(false); setAssist(true) }}>Fill contact details in Edge</button>
                <button onClick={() => act('openPosting', detail.id)}>Open Greenhouse posting</button>
              </>}
              {detail.state === 'review' && <button className="primary" onClick={() => setApproval(true)}>Review approval</button>}
              {['running', 'submitting'].includes(detail.state) && <button disabled={busy} onClick={() => act('pause', detail.id)}>Stop run</button>}
              {['queued', 'paused', 'failed'].includes(detail.state) && <button disabled={busy} onClick={() => act('start', detail.id)}>{detail.state === 'queued' ? 'Start' : 'Resume preparation'}</button>}
              {['queued', 'paused', 'failed', 'review', 'manual'].includes(detail.state) && <button disabled={busy} onClick={() => act('skip', detail.id)}>Skip</button>}
            </div>
          </section>
          <section className="panel browser"><div className="address"><Globe2 size={15} />{detail.frame?.url || detail.url}</div>
            {detail.frame ? <img alt="Latest recruitment portal screenshot" src={'data:image/jpeg;base64,' + detail.frame.image} /> :
              <p className="muted">{detail.state === 'manual' ? 'Open the posting in your browser to continue.' : 'Browser screenshots appear when a managed portal page is open.'}</p>}</section>
          <section className="panel"><h2><Activity size={17} /> Activity</h2>
            <ol className="events">{detail.events.map((event, index) => <li key={index}><small>{event.created}</small>{event.message}</li>)}</ol>
          </section>
        </div> : <section className="panel"><h2>Select an application</h2>{jobRows(jobs, 'Start from the dashboard to see agent activity.')}</section>)}
        {page === 'Applications' && <section className="panel"><h2>Application history</h2>{jobRows(jobs, 'No applications tracked yet.')}</section>}
        {page === 'Job Queue' && <section className="panel"><h2>Queued and interrupted jobs</h2>{jobRows(jobs.filter(job => ['queued', 'paused', 'running', 'failed', 'review', 'manual', 'submitting'].includes(job.state)), 'No jobs awaiting action.')}</section>}
        {page === 'Resume Studio' && <section className="panel"><div className="section-heading"><h2>Generated resumes</h2><button onClick={importResume} disabled={busy}>Import resume</button></div>
          {jobRows(jobs.filter(job => job.document), 'Tailored resumes appear here after a job is analyzed.')}</section>}
        {page === 'Settings' && <div className="columns settings">
          <section className="panel"><h2>Gemini API</h2><p>Enter your key in the desktop credential dialog. The app stores it in Windows Credential Manager.</p>
            <div className="actions"><button className="primary" disabled={busy} onClick={() => void run(async () => {
              const result = await api<{ cancelled?: boolean; models: string[] }>('connectGemini')
              if (!result.cancelled) { setModels(result.models); setNotice('Gemini key validated and saved.') }
            })}>{health?.model ? 'Replace API key' : 'Configure API key'}</button>
            {health?.model && <><button disabled={busy} onClick={() => void run(async () => setModels((await api<{ models: string[] }>('models')).models))}>Discover models</button>
              <button disabled={busy} onClick={() => void run(async () => { await api('disconnectGemini'); setModels([]) })}>Remove key</button></>}</div>
            {models.length > 0 && <label>Gemini model<select disabled={busy} value={health?.model ?? ''} onChange={e => {
              const model = e.target.value
              void run(async () => { await api('model', { model }) })
            }}>{models.map(model => <option key={model}>{model}</option>)}</select></label>}
          </section>
          <section className="panel"><h2>Appearance and privacy</h2><label>Theme<select value={theme} onChange={e => setTheme(e.target.value as Theme)}><option value="system">System</option><option value="dark">Dark</option><option value="light">Light</option></select></label>
            <p>Gemini processes posting text and verified candidate facts. The app uses your Google API project and its billing settings.</p>
            <button onClick={() => void toggleAlerts()}>{alerts ? 'Disable application alerts' : 'Enable application alerts'}</button>
            <p>Use <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>F12</kbd> to stop an active run.</p></section>
        </div>}
        {page === 'Email Center' && <section className="panel"><h2>Gmail</h2><p>Connect using a Google Desktop OAuth client JSON file to view recent application-related email headers.</p>
          <div className="actions"><button className="primary" disabled={busy} onClick={() => void run(async () => {
            const result = await api<{ cancelled?: boolean }>('connectGmail')
            if (!result.cancelled) setNotice('Gmail connected.')
          })}>{health?.gmail ? 'Reconnect Gmail' : 'Connect Gmail'}</button>
          {health?.gmail && <><button disabled={busy} onClick={() => void run(async () => setInbox(await api<Inbox>('gmailMessages')))}>Check messages</button>
            <button disabled={busy} onClick={() => void run(async () => { await api('disconnectGmail'); setInbox(null) })}>Disconnect</button></>}</div>
          {inbox && <><h3>{inbox.email}</h3>{inbox.messages.length ? <ul className="events">{inbox.messages.map((message, index) =>
            <li key={index}><strong>{message.subject || '(No subject)'}</strong><small>{message.from} · {message.date}</small></li>)}</ul> : <p>No matching messages.</p>}</>}
        </section>}
      </div>
    </main>
    <dialog ref={dialogRef} onCancel={closeDialog} aria-labelledby="dialog-title">
      <h2 id="dialog-title">{error ? 'Action needs attention' : assist ? 'Confirm contact details' : 'Approve test submission'}</h2>
      {!error && assist ? <form onSubmit={prepareInEdge}>
        <p>Edge will fill these names and the verified email used to prepare this application. Review the application and submit it in Edge.</p>
        <label>First name<input autoFocus required maxLength={160} value={firstName} onChange={event => setFirstName(event.target.value)} /></label>
        <label>Last name<input required maxLength={160} value={lastName} onChange={event => setLastName(event.target.value)} /></label>
        <label className="check"><input type="checkbox" checked={attachResume} onChange={event => setAttachResume(event.target.checked)} /> Attach the generated resume PDF to this application</label>
        <div className="actions"><button type="button" onClick={closeDialog}>Cancel</button><button className="primary" disabled={!firstName.trim() || !lastName.trim()}>Open and fill</button></div>
      </form> : <>
        <p>{error || 'Submit the verified profile and generated resume to the local recruitment test portal?'}</p>
        <div className="actions"><button autoFocus onClick={closeDialog}>{error ? 'Dismiss' : 'Cancel'}</button>
          {!error && approval && detail && <button className="primary" onClick={() => { setApproval(false); act('submit', detail.id) }}>Approve and submit</button>}</div>
      </>}
    </dialog>
  </div>
}

export default App
