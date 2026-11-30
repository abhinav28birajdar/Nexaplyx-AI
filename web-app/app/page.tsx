'use client'

import { useEffect, useState, type FormEvent } from 'react'
import { Footer, Header, Introduction, Platforms } from './site-ui'
import type { Candidate, Posting, TrackedJob } from '../posting'
import type { Vault } from '../secure-workspace'
import { CloudWorkspace } from './cloud-workspace'

const emptyProfile: Candidate = { name: '', email: '', facts: '' }
const statuses: TrackedJob['status'][] = ['Preparing', 'Applied', 'Interview', 'Closed']

function restore<T>(key: string, fallback: T): T {
  try {
    const item = localStorage.getItem(key)
    return item ? JSON.parse(item) as T : fallback
  } catch {
    return fallback
  }
}

export default function Home() {
  const [vault, setVault] = useState<Vault | null>(null)
  return <div className="shell" id="top"><Header /><main><Introduction /><Platforms />
    <CloudWorkspace onOpen={setVault} /><Workspace key={vault?.id || 'browser'} vault={vault} />
  </main><Footer /></div>
}

function Workspace({vault}: { vault: Vault | null }) {
  const [profile, setProfile] = useState(emptyProfile)
  const [draft, setDraft] = useState(emptyProfile)
  const [jobs, setJobs] = useState<TrackedJob[]>([])
  const [selected, setSelected] = useState<string | null>(null)
  const [url, setUrl] = useState('')
  const [working, setWorking] = useState(false)
  const [ready, setReady] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  useEffect(() => {
    const stored = vault?.initial.profile ?? restore('nexaplyx-profile-v1', emptyProfile)
    setProfile(stored)
    setDraft(stored)
    const tracked = vault?.initial.jobs ?? restore<TrackedJob[]>('nexaplyx-jobs-v1', [])
    setJobs(tracked)
    setSelected(tracked[0]?.url ?? null)
    setReady(true)
  }, [vault])

  const current = jobs.find(job => job.url === selected)

  async function openAgent(jobUrl: string) {
    const runtime = (window as Window & { chrome?: { runtime?: {
      sendMessage: (id: string, message: { action: string; url: string }) => Promise<{ opened?: boolean }>
    } } }).chrome?.runtime
    try {
      const response = await runtime?.sendMessage('fmbbbllhhjkacplackngomebpbgdbphe', {
        action: 'open-job-draft', url: jobUrl,
      })
      if (!response?.opened) throw new Error()
      setError('')
      setMessage('Posting opened in Chrome. Select Apply with NEXAPLYX there to start the Windows agent.')
    } catch {
      setMessage('')
      setError('To start the agent, open this site in Chrome with the NEXAPLYX extension installed, or paste the job URL into the Windows app.')
    }
  }

  async function saveJobs(next: TrackedJob[]) {
    setWorking(true)
    try {
      if (vault) await vault.save({ profile, jobs: next })
      else localStorage.setItem('nexaplyx-jobs-v1', JSON.stringify(next))
      setJobs(next)
      setError('')
      return true
    } catch (reason) {
      setMessage('')
      setError(reason instanceof Error ? reason.message : 'The browser could not save the job list.')
      return false
    } finally { setWorking(false) }
  }

  async function saveProfile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setWorking(true)
    try {
      const next = { name: draft.name.trim(), email: draft.email.trim(), facts: draft.facts.trim() }
      if (vault) await vault.save({ profile: next, jobs })
      else localStorage.setItem('nexaplyx-profile-v1', JSON.stringify(next))
      setProfile(next)
      setError('')
      setMessage(vault ? 'Profile saved in the account workspace.' : 'Profile saved in this browser.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'The browser could not save your profile.')
    } finally { setWorking(false) }
  }

  async function addPosting(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setWorking(true)
    setError('')
    setMessage('')
    try {
      const response = await fetch('/api/jobs?' + new URLSearchParams({ url }), { cache: 'no-store' })
      const posting = await response.json() as Posting & { error?: string }
      if (!response.ok) throw new Error(posting.error ?? 'Could not load the posting.')
      const tracked = jobs.find(job => job.url === posting.url)
      const next: TrackedJob = { ...posting, status: tracked?.status ?? 'Preparing' }
      if (!await saveJobs([next, ...jobs.filter(job => job.url !== posting.url)])) return
      setSelected(next.url)
      setUrl('')
      setMessage('Posting saved to your tracker.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not load the posting.')
    } finally {
      setWorking(false)
    }
  }

  return <>
    <section className="hero" id="workspace" aria-labelledby="workspace-title">
      <h2 id="workspace-title">Job applications</h2>
      <p>Review a public job posting, prepare your profile, and track your application.</p>
      <form className="search" onSubmit={addPosting}>
        <label htmlFor="url">Job posting URL</label>
        <div><input id="url" type="url" disabled={!ready || working} placeholder="https://careers.example.com/jobs/123" value={url} onChange={event => setUrl(event.target.value)} required maxLength={3000} />
        <button disabled={!ready || working}>{working ? 'Loading…' : 'Add posting'}</button></div>
      </form>
    </section>
    {error && <p className="feedback error" role="alert">{error}</p>}
    {message && !error && <p className="feedback" role="status">{message}</p>}
    <div className="grid">
      <section className="panel">
        <h2>Tracked jobs <span className="job-count">{jobs.length}</span></h2>
        {jobs.length === 0 ? <p className="muted">Add a job to start tracking it.</p> : <ul className="jobs">
          {jobs.map(job => <li key={job.url}><button className="job" aria-pressed={job.url === selected} onClick={() => setSelected(job.url)}>
            <strong>{job.title}</strong><span>{job.company} · {job.status}</span>
          </button></li>)}
        </ul>}
      </section>
      <section className="panel detail">
        <h2>{current?.title ?? 'Posting details'}</h2>
        {current ? <>
          <p className="muted">{current.company}{current.location ? ' · ' + current.location : ''}</p>
          <div className="actions"><label>Application status
            <select disabled={working} value={current.status} onChange={event => void saveJobs(jobs.map(job => job.url === current.url ? { ...job, status: event.target.value as TrackedJob['status'] } : job))}>
              {statuses.map(status => <option key={status}>{status}</option>)}
            </select>
          </label><a className="button" href={current.url} target="_blank" rel="noopener noreferrer">Open application</a>
          {current.url.startsWith('https://') && <button type="button" onClick={() => void openAgent(current.url)}>Open in local agent</button>}</div>
          <div className="description">{current.importNotice && <p className="muted">{current.importNotice}</p>}{current.sections.map((paragraph, index) => <p key={index}>{paragraph}</p>)}</div>
        </> : <p className="muted">Select a tracked job to view the employer’s posting.</p>}
      </section>
      <section className="panel profile" id="candidate-profile">
        <h2>Candidate profile</h2>
        <p className="muted">{vault ? 'Your profile and tracker sync in your encrypted account workspace.' : 'Your profile and tracker are saved in this browser.'}</p>
        <form onSubmit={saveProfile}>
          <label>Full name<input value={draft.name} onChange={event => setDraft({ ...draft, name: event.target.value })} required maxLength={160} /></label>
          <label>Email<input type="email" value={draft.email} onChange={event => setDraft({ ...draft, email: event.target.value })} required maxLength={254} /></label>
          <label>Experience and skills<textarea rows={6} value={draft.facts} onChange={event => setDraft({ ...draft, facts: event.target.value })} maxLength={8000} required /></label>
          <div className="actions"><button disabled={!ready || working}>Save profile</button>
            <button type="button" className="secondary" disabled={!profile.name} onClick={() => window.print()}>Print resume</button></div>
        </form>
      </section>
    </div>
    {profile.name && <article className="resume"><h1>{profile.name}</h1><p>{profile.email}</p><h2>Experience and skills</h2><p>{profile.facts}</p></article>}
  </>
}
