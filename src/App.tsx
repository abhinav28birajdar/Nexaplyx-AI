import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react'
import { Activity, ArrowUpRight, Bot, BriefcaseBusiness, ChartNoAxesColumn, FileText, Globe2, LayoutDashboard, ListOrdered, Mail, MessageCircle, Settings, ShieldCheck, UserRound } from 'lucide-react'
import './App.css'
import { Analytics, type AnalyticsSummary } from './Analytics'
import { outcomeLabels, type ApplicationOutcome } from './applicationOutcomes'
import { InterviewPrep, type InterviewPlan } from './InterviewPrep'
import { localWebAction } from './web'

type Health = { model: string | null; gmail: boolean; profile_verified: boolean; tokens: number; test_portal: boolean; remote_status?: string }
const applicationFields = { city: 'City', country: 'Country of residence', current_company: 'Current employer', current_title: 'Current job title', school: 'School or university', degree: 'Degree', field_of_study: 'Field of study', linkedin: 'LinkedIn URL', github: 'GitHub URL', portfolio: 'Portfolio URL' }
type Candidate = { id: number | null; name: string; first_name?: string; last_name?: string; phone?: string; email: string; facts: string[]; preferences: string; verified: boolean; application_fields?: Partial<Record<keyof typeof applicationFields, string>> }
type Job = { id: number; url: string; state: string; created: string; confirmation: string | null; document: string | null; error: string | null; outcome: ApplicationOutcome | null }
type Detail = Job & {
  analysis_mode: 'gemini' | 'local'
  test_portal: boolean
  greenhouse: boolean
  analysis: {
    company: string; title: string; location: string; summary: string; required_skills: string[]
    required_qualifications?: string[]
    preferred_qualifications?: string[]
    skill_coverage?: {
      covered: number; total: number; percent: number
      skills: { skill: string; evidence: string | null }[]
    } | null
  } | null
  frame?: { url: string; image: string }
  events: { message: string; created: string }[]
  evidence?: string
  cover_letter?: string | null
  screening: { question: string; answer: string | null; prompt_id?: string; kind?: string; choices?: string[] } | null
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
  ['Resume Studio', FileText], ['Applications', BriefcaseBusiness], ['Job Queue', ListOrdered], ['Analytics', ChartNoAxesColumn],
  ['Interview Prep', MessageCircle], ['Email Center', Mail], ['Settings', Settings],
] as const
type Page = typeof navigation[number][0]
const blank: Candidate = { id: null, name: '', email: '', facts: [], preferences: '', verified: false }
const labels: Record<string, string> = {
  queued: 'Queued', running: 'Preparing', paused: 'Paused', failed: 'Needs attention', review: 'Awaiting approval',
  manual: 'Ready for manual application', submitting: 'Submitting', uncertain: 'Submission uncertain',
  applied: 'Applied', skipped: 'Skipped', needs_answer: 'Screening answer needed',
  researched: 'Research ready', prepared: 'Documents ready',
}
const status = (job: Job) => labels[job.state] || job.state
const canPrepareInterview = (job: Job) => Boolean(job.outcome || (job.state === 'applied' && job.confirmation))

function App() {
  const [page, setPage] = useState<Page>('Dashboard')
  const [health, setHealth] = useState<Health | null>(null)
  const [theme, setTheme] = useState<Theme>(() => (localStorage.getItem('theme') as Theme) || 'system')
  const [collapsed, setCollapsed] = useState(false)
  const [jobs, setJobs] = useState<Job[]>([])
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null)
  const [interviewPlan, setInterviewPlan] = useState<InterviewPlan | null>(null)
  const [alerts, setAlerts] = useState(() => localStorage.getItem('job-alerts') === 'on')
  const lastStates = useRef<Map<number, string> | null>(null)
  const [selected, setSelected] = useState<number | null>(null)
  const [detail, setDetail] = useState<Detail | null>(null)
  const [urls, setUrls] = useState('')
  const [taskMode, setTaskMode] = useState('review')
  const [analysisMode, setAnalysisMode] = useState('local')
  const [profile, setProfile] = useState<Candidate>(blank)
  const [facts, setFacts] = useState('')
  const [models, setModels] = useState<string[]>([])
  const [inbox, setInbox] = useState<Inbox | null>(null)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [approval, setApproval] = useState(false)
  const [profileTransfer, setProfileTransfer] = useState<'import' | 'export' | null>(null)
  const [assist, setAssist] = useState(false)
  const [firstName, setFirstName] = useState('')
  const [lastName, setLastName] = useState('')
  const [attachResume, setAttachResume] = useState(false)
  const seenErrors = useRef(new Set<string>())
  const dialogRef = useRef<HTMLDialogElement>(null)

  useEffect(() => { localStorage.setItem('theme', theme) }, [theme])
  useEffect(() => {
    const dialog = dialogRef.current
    if (error || approval || assist || profileTransfer) {
      if (dialog && !dialog.open) dialog.showModal()
    } else if (dialog?.open) dialog.close()
  }, [approval, assist, error, profileTransfer])

  const refresh = useCallback(async () => {
    const [state, list] = await Promise.all([api<Health>('health'), api<Job[]>('jobs')])
    setHealth(state)
    setJobs(list)
    const previous = lastStates.current
    lastStates.current = new Map(list.map(job => [job.id, job.state]))
    if (alerts && previous) for (const job of list) {
      if (previous.get(job.id) === job.state || !['applied', 'review', 'needs_answer', 'manual', 'failed', 'uncertain'].includes(job.state)) continue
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
        if (page === 'Analytics') {
          const current = await api<AnalyticsSummary>('analytics')
          if (alive) setSummary(current)
        }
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
  }, [page, refresh, selected])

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
      setProfile(saved ?? blank)
      setFacts(saved?.facts.join('\n') ?? '')
    })
  }

  const inspect = (id: number) => { setSelected(id); setDetail(null); setPage('Live Agent') }
  const act = (action: string, id: number) => void run(async () => {
    await api(action, { id })
    if (selected === id) setDetail(await api<Detail>('job', { id }))
  })
  const recordOutcome = (id: number, stage: string) => void run(async () => {
    setDetail(await api<Detail>('outcome', { id, stage: stage || null }))
    setNotice('Application outcome saved.')
  })
  const prepareInterview = (id: number) => void run(async () => {
    const plan = await api<InterviewPlan>('interview', { id })
    setInterviewPlan(plan)
    setPage('Interview Prep')
  })
  const answerScreening = (event: FormEvent<HTMLFormElement>, id: number) => {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    void run(async () => {
      await api('answer', { id, question: detail?.screening?.question, prompt_id: detail?.screening?.prompt_id, answer: data.get('answer'), reusable: data.has('reusable') })
      setDetail(await api<Detail>('job', { id }))
    })
  }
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
      const started = await api<{ id: number }>('enqueue', { urls: urls.split('\n').filter(line => line.trim()), task_mode: taskMode, analysis_mode: analysisMode })
      setUrls('')
      setTaskMode('review')
      inspect(started.id)
    })
  }

  const importResume = () => void run(async () => {
    const result = await api<{ cancelled?: boolean; facts: string[] }>('importResume')
    if (!result.cancelled) {
      if (page !== 'Candidate Profile') {
        const saved = await api<Candidate | null>('profile')
        setProfile({ ...(saved ?? blank), verified: false })
      } else {
        edit({})
      }
      setFacts(result.facts.join('\n'))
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

  const closeDialog = () => { setError(''); setApproval(false); setAssist(false); setProfileTransfer(null) }
  const transferProfile = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const passphrase = form.get('passphrase')
    const exporting = profileTransfer === 'export'
    if (exporting && passphrase !== form.get('confirm')) {
      const confirmation = event.currentTarget.elements.namedItem('confirm') as HTMLInputElement
      confirmation.setCustomValidity('Enter the same passphrase in both fields.')
      confirmation.reportValidity()
      return
    }
    event.currentTarget.reset()
    closeDialog()
    void run(async () => {
      if (exporting) {
        const result = await api<{ saved?: boolean }>('exportProfile', { passphrase })
        if (result.saved) setNotice('Encrypted profile exported.')
      } else {
        const result = await api<Omit<Candidate, 'id' | 'verified'> & { cancelled?: boolean }>('importProfile', { passphrase })
        if (result.cancelled) return
        setProfile({ ...result,
          id: profile.id, verified: false })
        setFacts(result.facts.join('\n'))
        setNotice('Profile loaded into the editor. Review and verify it before saving.')
      }
    })
  }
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
  const attention = jobs.filter(job => ['failed', 'uncertain', 'needs_answer', 'review'].includes(job.state) ||
    (job.state === 'manual' && !job.outcome)).length

  function jobRows(rows: Job[], empty: string, openInterview = false) {
    return rows.length ? <ul className="job-list">{rows.map(job =>
      <li key={job.id}>
        <button className="job-link" onClick={() => openInterview ? prepareInterview(job.id) : inspect(job.id)}><span>{job.url}</span><small>{job.confirmation || job.created}</small></button>
        <span className={job.state === 'applied' ? 'pill success' : 'pill'}>{job.outcome ? outcomeLabels[job.outcome] : status(job)}</span>
      </li>)}</ul> : <p className="muted">{empty}</p>
  }

  return <div className={'app theme-' + theme + (collapsed ? ' collapsed' : '')}>
    <aside className="sidebar">
      <button className="brand" onClick={() => setCollapsed(!collapsed)} title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'} aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}>
        <img src="./assets/nexaplyx-mark.png" width="38" height="38" alt="" /><strong>NEXAPLYX <em>AI</em></strong>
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
            <div className="section-heading"><div><span className="kicker">Application preparation</span><h2>You Paste. AI Applies.</h2></div><Globe2 size={29} /></div>
            <label htmlFor="urls">Job URLs</label>
            <div className="start-row"><textarea id="urls" rows={2} required value={urls} onChange={event => { setUrls(event.target.value); if (taskMode === 'autonomous') setTaskMode('review') }} placeholder="https://careers.example.com/jobs/123" />
              <button className="primary" disabled={busy || !health}>Start Agent</button></div>
            <p className="muted">{health?.test_portal ? 'Local recruitment test mode is enabled.' : 'Paste one public HTTPS job link per line.'}</p>
            <label>Analysis method<select value={analysisMode} onChange={event => { setAnalysisMode(event.target.value); if (taskMode === 'autonomous') setTaskMode('review') }}>
              <option value="gemini">Gemini job analysis</option><option value="local">On-device · use posting text and verified facts</option>
            </select></label>
            <label>Application mode<select value={taskMode} onChange={event => setTaskMode(event.target.value)}>
              <option value="research">Research · read posting only</option><option value="resume">Resume · prepare documents</option>
              <option value="review">Review · approve before sending</option><option value="autonomous">Autonomous · send supported forms</option>
            </select></label>
            {taskMode === 'autonomous' && <p>Starting this run authorizes sending your verified fields and requested PDFs to the listed employers.</p>}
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
        {page === 'Analytics' && <Analytics summary={summary} />}
        {page === 'Interview Prep' && (interviewPlan ? <InterviewPrep plan={interviewPlan} chooseAnother={() => setInterviewPlan(null)} /> :
          <section className="panel"><h2>Choose a submitted application</h2>
            {jobRows(jobs.filter(canPrepareInterview), 'Record an outcome or obtain a verified submission to prepare for an interview.', true)}
          </section>)}
        {page === 'Candidate Profile' && <form className="panel form" onSubmit={save}>
          <div className="section-heading"><h2>Verified candidate information</h2><button type="button" onClick={importResume} disabled={busy}>Import resume</button></div>
          <div className="fields"><label>Full name<input required maxLength={160} value={profile.name} onChange={e => edit({ name: e.target.value })} /></label>
            <label>Email address<input required type="email" value={profile.email} onChange={e => edit({ email: e.target.value })} /></label>
            <label>Given name<input maxLength={160} value={profile.first_name ?? ''} onChange={e => edit({ first_name: e.target.value })} /></label>
            <label>Family name<input maxLength={160} value={profile.last_name ?? ''} onChange={e => edit({ last_name: e.target.value })} /></label>
            <label>Phone number<input type="tel" maxLength={48} value={profile.phone ?? ''} onChange={e => edit({ phone: e.target.value })} /></label></div>
          <label>Experience, education, skills and projects <small>One verified fact per line</small>
            <textarea required rows={10} value={facts} onChange={e => { setFacts(e.target.value); edit({}) }} /></label>
          <details><summary>Location, experience, education and links</summary>
            <div className="fields">{(Object.keys(applicationFields) as (keyof typeof applicationFields)[]).map(key =>
              <label key={key}>{applicationFields[key]}<input value={profile.application_fields?.[key] ?? ''}
                type={['linkedin', 'github', 'portfolio'].includes(key) ? 'url' : 'text'}
                onChange={e => edit({ application_fields: { ...profile.application_fields, [key]: e.target.value } })} /></label>)}</div>
          </details>
          <label>Job preferences<textarea rows={3} value={profile.preferences} onChange={e => edit({ preferences: e.target.value })} /></label>
          <label className="check"><input type="checkbox" checked={profile.verified} onChange={e => edit({ verified: e.target.checked })} /> I verified the information above.</label>
          <div className="actions">
            <button className="primary" disabled={busy}>Save profile</button>
            <button type="button" disabled={busy || profile.id === null} onClick={() => setProfileTransfer('export')}>Export encrypted profile</button>
            <button type="button" disabled={busy || !health} onClick={() => setProfileTransfer('import')}>Import encrypted profile</button>
          </div>
        </form>}
        {page === 'Live Agent' && (detail ? <div className="workspace">
          <section className="panel"><span className="pill">{status(detail)}</span><h2>{detail.analysis?.title || 'Application'}</h2>
            {detail.analysis && <><p>{[detail.analysis.company, detail.analysis.location].filter(Boolean).join(' · ')}</p>{detail.analysis_mode === 'local' && <p>Prepared on this device from the posting and verified facts.</p>}<p className="muted">{detail.analysis.summary}</p>
            <h3>Required skills</h3>
            {detail.analysis.skill_coverage ? <>
              <p><strong>{detail.analysis.skill_coverage.percent}% estimated skill coverage</strong> · {detail.analysis.skill_coverage.covered} of {detail.analysis.skill_coverage.total} skills mentioned in your verified profile</p>
              <ul>{detail.analysis.skill_coverage.skills.map(({ skill, evidence }) => <li key={skill}>
                <strong>{skill}</strong><div className="muted">{evidence ?? 'No matching mention in this profile'}</div>
              </li>)}</ul>
            </> : detail.analysis.required_skills.length ?
              <ul>{detail.analysis.required_skills.map((skill, index) => <li key={index}>{skill}</li>)}</ul> :
              <p className="muted">No required technical skills extracted.</p>}
            {!!detail.analysis.required_qualifications?.length && <><h3>Required qualifications to review</h3>
              <ul>{detail.analysis.required_qualifications.map((item, index) => <li key={index}>{item}</li>)}</ul></>}
            {!!detail.analysis.preferred_qualifications?.length && <><h3>Preferred qualifications</h3>
              <ul>{detail.analysis.preferred_qualifications.map((item, index) => <li key={index}>{item}</li>)}</ul></>}
            </>}
            {detail.confirmation && <p>Portal reference <strong>{detail.confirmation}</strong></p>}
            {['manual', 'applied', 'uncertain'].includes(detail.state) && <label className="outcome-field">
              Recorded outcome
              <select disabled={busy} value={detail.outcome ?? ''} onChange={event => recordOutcome(detail.id, event.target.value)}>
                <option value="">{detail.confirmation ? 'Use verified submission' : 'No outcome recorded'}</option>
                {Object.entries(outcomeLabels).map(([stage, label]) => <option key={stage} value={stage}>{label}</option>)}
              </select>
            </label>}
            {detail.screening && detail.state === 'needs_answer' && <form key={detail.screening.prompt_id || detail.id} onSubmit={event => answerScreening(event, detail.id)}>
              <label>{detail.screening.question}{detail.screening.choices?.length ?
                <select name="answer" required defaultValue=""><option value="" disabled>Choose an answer</option>
                  {detail.screening.choices.map(choice => <option key={choice} value={choice}>{choice}</option>)}</select> :
                detail.screening.kind === 'textarea' ? <textarea name="answer" required maxLength={2000} rows={4} /> :
                <input name="answer" type={detail.screening.kind === 'date' ? 'date' : 'text'} required maxLength={200} />}</label>
              <label className="check"><input type="checkbox" name="reusable" /> Reuse this answer for the same question and employer path with this verified profile</label>
              <button className="primary" disabled={busy}>Save answer</button>
            </form>}
            {detail.screening?.answer && <p>{detail.screening.question} <strong>{detail.screening.answer}</strong></p>}
            <div className="actions">
              {canPrepareInterview(detail) && <button disabled={busy} onClick={() => prepareInterview(detail.id)}>Prepare for interview</button>}
              {detail.document && <button onClick={() => act('openDocument', detail.id)}>Open resume PDF</button>}
              {detail.cover_letter && <button onClick={() => act('openCoverLetter', detail.id)}>Open cover letter PDF</button>}
              {detail.evidence && <button onClick={() => act('openEvidence', detail.id)}>Open evidence</button>}
              {detail.state === 'manual' && detail.greenhouse && <button className="primary" disabled={busy} onClick={() => { setAttachResume(false); setAssist(true) }}>Fill contact details in Edge</button>}
              {detail.url.startsWith('https://') && <button onClick={() => act('openPosting', detail.id)}>Open employer posting</button>}
              {detail.state === 'review' && <button className="primary" onClick={() => setApproval(true)}>Review approval</button>}
              {(['running', 'submitting'].includes(detail.state) || (detail.state === 'needs_answer' && !detail.test_portal)) && <button disabled={busy} onClick={() => act('pause', detail.id)}>Stop run</button>}
              {['queued', 'paused', 'failed'].includes(detail.state) && <button disabled={busy} onClick={() => act('start', detail.id)}>{detail.state === 'queued' ? 'Start' : 'Resume preparation'}</button>}
              {detail.state === 'failed' && detail.analysis_mode === 'gemini' && <button disabled={busy} onClick={() => act('prepare-local', detail.id)}>Retry with on-device preparation</button>}
              {['researched', 'prepared'].includes(detail.state) && <button disabled={busy} onClick={() => act('prepare-review', detail.id)}>Prepare for review</button>}
              {(['queued', 'paused', 'failed', 'review', 'manual'].includes(detail.state) || (detail.test_portal && detail.state === 'needs_answer')) && <button disabled={busy} onClick={() => act('skip', detail.id)}>Skip</button>}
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
        {page === 'Job Queue' && <section className="panel"><h2>Queued and interrupted jobs</h2>{jobRows(jobs.filter(job => ['queued', 'paused', 'running', 'failed', 'needs_answer', 'review', 'manual', 'submitting'].includes(job.state)), 'No jobs awaiting action.')}</section>}
        {page === 'Resume Studio' && <section className="panel"><div className="section-heading"><h2>Generated resumes</h2><button onClick={importResume} disabled={busy}>Import resume</button></div>
          {jobRows(jobs.filter(job => job.document), 'Tailored resumes appear here after a job is analyzed.')}</section>}
        {page === 'Settings' && <div className="columns settings">
          {window.nexaplyx && <section className="panel"><h2>Web worker</h2>
            <p>Jobs sent from your account use the verified profile on this computer and stop for review. Keep the desktop app open to receive requests.</p>
            <p role="status">{health?.remote_status || 'Unpaired'}</p>
            <form onSubmit={event => {
              event.preventDefault()
              const form = event.currentTarget
              const code = String(new FormData(form).get('code') || '').trim()
              void run(async () => { await api('pairWorker', { code }); form.reset(); setNotice('Web worker paired.') })
            }}><label>Pairing code from your web workspace<input type="password" name="code" autoComplete="off" required maxLength={3000}/></label>
            <button disabled={busy || !health?.profile_verified}>Pair this computer</button></form>
            {['Paired','Connected','Waiting to reconnect'].includes(health?.remote_status || '') && <button disabled={busy} onClick={() => void run(async () => {
              await api('disconnectWorker'); setNotice('Worker disconnected.')
            })}>Disconnect worker</button>}
          </section>}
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
          {window.nexaplyx && <section className="panel"><h2>Chrome extension</h2>
            <p>Pair the extension to start and track jobs using this local agent.</p>
            <div className="actions"><button disabled={busy} onClick={() => void run(async () => {
              await api('pairChrome')
              setNotice('Pairing code copied. Paste it in the Chrome extension within two minutes.')
            })}>Copy Chrome pairing code</button>
            <button disabled={busy} onClick={() => void run(async () => {
              await api('revokeChrome')
              setNotice('Chrome sessions and unused pairing codes revoked.')
            })}>Revoke Chrome sessions</button></div>
          </section>}
          <section className="panel"><h2>Appearance and privacy</h2><label>Theme<select value={theme} onChange={e => setTheme(e.target.value as Theme)}><option value="system">System</option><option value="dark">Dark</option><option value="light">Light</option></select></label>
            <p>Gemini receives the public posting text. Your computer matches verified profile facts locally. Gemini uses your Google API project and billing settings.</p>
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
      <h2 id="dialog-title">{error ? 'Action needs attention' : profileTransfer === 'export' ? 'Export encrypted profile' :
        profileTransfer === 'import' ? 'Import encrypted profile' : assist ? 'Confirm contact details' : 'Approve application submission'}</h2>
      {!error && profileTransfer ? <form key={profileTransfer} onSubmit={transferProfile}>
        <p>{profileTransfer === 'export' ? 'Export the saved profile. Keep the passphrase to open the file on another computer.' :
          'Open an encrypted profile in the editor. Review the fields and save to apply it.'}</p>
        <label>Passphrase<input autoFocus name="passphrase" type="password" required minLength={12} maxLength={256}
          autoComplete={profileTransfer === 'export' ? 'new-password' : 'off'}
          onChange={event => (event.currentTarget.form?.elements.namedItem('confirm') as HTMLInputElement | null)?.setCustomValidity('')} /></label>
        {profileTransfer === 'export' && <label>Confirm passphrase<input name="confirm" type="password" required minLength={12} maxLength={256}
          autoComplete="new-password" onChange={event => event.target.setCustomValidity('')} /></label>}
        <div className="actions"><button type="button" onClick={closeDialog}>Cancel</button>
          <button className="primary">{profileTransfer === 'export' ? 'Save encrypted file' : 'Choose profile file'}</button></div>
      </form> : !error && assist ? <form onSubmit={prepareInEdge}>
        <p>Edge will fill these names and the verified email used to prepare this application. Review the application and submit it in Edge.</p>
        <label>First name<input autoFocus required maxLength={160} value={firstName} onChange={event => setFirstName(event.target.value)} /></label>
        <label>Last name<input required maxLength={160} value={lastName} onChange={event => setLastName(event.target.value)} /></label>
        <label className="check"><input type="checkbox" checked={attachResume} onChange={event => setAttachResume(event.target.checked)} /> Attach the generated resume PDF to this application</label>
        <div className="actions"><button type="button" onClick={closeDialog}>Cancel</button><button className="primary" disabled={!firstName.trim() || !lastName.trim()}>Open and fill</button></div>
      </form> : <>
        <p>{error || `Send verified application fields and requested PDFs through the employer’s application steps at ${detail?.url} and submit the completed form?`}</p>
        <div className="actions"><button autoFocus onClick={closeDialog}>{error ? 'Dismiss' : 'Cancel'}</button>
          {!error && approval && detail && <button className="primary" onClick={() => { setApproval(false); act('submit', detail.id) }}>Approve and submit</button>}</div>
      </>}
    </dialog>
  </div>
}

export default App
