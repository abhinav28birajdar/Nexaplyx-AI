'use client'

import { useEffect, useRef, useState, type FormEvent } from 'react'
import { createClient } from '@supabase/supabase-js'
import { WorkerQueue } from './worker-queue'
import { emptyWorkspace, seal, unseal, type Outbox, type Snapshot, type Vault } from '../secure-workspace'

const project = process.env.NEXT_PUBLIC_SUPABASE_URL
const publicKey = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY
const publicSignupEmail = process.env.NEXT_PUBLIC_PUBLIC_SIGNUP_EMAIL === 'true'
const client = project && publicKey ? createClient(project, publicKey, {
  auth: { persistSession: false, detectSessionInUrl: false, autoRefreshToken: true },
}) : null

type Connection = {
  owner: string; passphrase: string; storageKey: string; revision: number; pending: Outbox | null
  chain: Promise<void>
}

async function remote(owner: string) {
  const { data, error } = await client!.from('nexaplyx_workspaces')
    .select('revision,change_id,envelope').eq('owner_id', owner).maybeSingle()
  if (error) throw new Error('Could not read this account. Check connectivity and the workspace migration.')
  return data ? { base: Number(data.revision) - 1, mutation: data.change_id, envelope: data.envelope } as Outbox : null
}

function pendingCopy(s: Connection): Outbox | null {
  const raw = localStorage.getItem(s.storageKey)
  return raw ? JSON.parse(raw) as Outbox : null
}

export function CloudWorkspace({ onOpen }: { onOpen: (vault: Vault | null) => void }) {
  const active = useRef<Connection | null>(null)
  const [connected, setConnected] = useState<Connection | null>(null)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [conflict, setConflict] = useState(false)
  const [register, setRegister] = useState(false)
  const [ready, setReady] = useState(false)
  const [recovery, setRecovery] = useState<'request' | 'change' | null>(null)

  useEffect(() => {
    const fragment = new URLSearchParams(window.location.hash.slice(1))
    const access = fragment.get('access_token'), refresh = fragment.get('refresh_token')
    if (client && (access || fragment.has('error_description'))) {
      history.replaceState(null, '', location.pathname + location.search)
      if (fragment.get('type') === 'recovery' && access && refresh) {
        void client.auth.setSession({ access_token: access, refresh_token: refresh }).then(({ error }) => {
          if (error) setMessage('The password reset link expired. Request a new one.')
          else setRecovery('change')
        })
      } else setMessage(fragment.has('error_description') ? 'This email link expired. Request another link.' :
        'Email confirmed. Sign in to unlock your workspace.')
    }
    setReady(true)
  }, [])

  async function recover(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!client || busy) return
    const fields = new FormData(event.currentTarget)
    setBusy(true)
    try {
      if (recovery === 'change') {
        const { error } = await client.auth.updateUser({ password: String(fields.get('password')) })
        if (error) throw error
        await client.auth.signOut({ scope: 'local' })
        setMessage('Password updated. Sign in using your new password and existing sync passphrase.')
      } else {
        const { error } = await client.auth.resetPasswordForEmail(String(fields.get('email')).trim(), { redirectTo: location.origin + '/' })
        if (error) throw error
        setMessage('Check your email for a password reset link.')
      }
      setRecovery(null)
    } catch (err) { setMessage(err instanceof Error ? err.message : 'Could not reset the password.') }
    finally { setBusy(false) }
  }

  async function transmit(s: Connection) {
    const p = s.pending
    if (!p) return
    const { data, error } = await client!.rpc('nexaplyx_save_workspace', {
      expected_revision: p.base, mutation: p.mutation, encrypted: p.envelope,
    })
    if (active.current !== s) return
    if (error) {
      if (error.code === '40001') {
        setConflict(true)
        setMessage('Another device saved a newer copy. Choose which workspace to keep.')
      } else setMessage('Changes are encrypted on this device and waiting to sync.')
      return
    }
    s.revision = Number(data)
    if (pendingCopy(s)?.mutation === p.mutation) localStorage.removeItem(s.storageKey)
    s.pending = null
    setConflict(false)
    setMessage('Synced to your account · revision ' + s.revision)
  }

  function serial(s: Connection, action: () => Promise<void>) {
    const run = s.chain.then(async () => { await navigator.locks.request(s.storageKey, async () => {
      if (active.current !== s) throw new Error('The account session changed.')
      await action()
    }) })
    s.chain = run.catch(() => {})
    return run
  }

  function openEditor(s: Connection, snapshot: Snapshot) {
    onOpen({ id: crypto.randomUUID(), initial: snapshot, save: next => serial(s, async () => {
      if (pendingCopy(s)?.mutation !== s.pending?.mutation) throw new Error('Another tab edited this workspace. Reopen it to load those changes.')
      // Resolve a lost acknowledgement before assigning a fresh mutation ID.
      if (s.pending && navigator.onLine) await transmit(s)
      const mutation = crypto.randomUUID()
      const base = s.pending?.base ?? s.revision
      const pending = { base, mutation, envelope: await seal(s.owner, s.passphrase, next, base, mutation) }
      localStorage.setItem(s.storageKey, JSON.stringify(pending))
      s.pending = pending
      setMessage('Saved an encrypted copy on this device.')
      await transmit(s)
    }) })
  }

  async function signIn(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!client || busy) return
    const form = event.currentTarget
    const fields = new FormData(form)
    const email = String(fields.get('email')).trim(), password = String(fields.get('password'))
    const passphrase = String(fields.get('passphrase'))
    setBusy(true)
    try {
      const result = register ? await client.auth.signUp({ email, password, options: { emailRedirectTo: window.location.origin } }) : await client.auth.signInWithPassword({ email, password })
      if (result.error) throw result.error
      if (!result.data.session) { setMessage('Confirm your email, then sign in to unlock sync.'); setRegister(false); return }
      const owner = result.data.user!.id
      const s: Connection = { owner, passphrase, storageKey: 'nexaplyx-outbox:' + project + ':' + owner, revision: 0, pending: null, chain: Promise.resolve() }
      const cloud = await remote(owner)
      const pending = pendingCopy(s)
      const verifiedCloud = cloud ? await unseal(owner, passphrase, cloud) : emptyWorkspace()
      const snapshot = pending ? await unseal(owner, passphrase, pending) : verifiedCloud
      s.revision = cloud ? cloud.base + 1 : 0
      s.pending = pending
      active.current = s
      setConnected(s)
      openEditor(s, snapshot)
      form.reset()
      setMessage('Account workspace unlocked.')
      if (pending) await serial(s, () => transmit(s))
    } catch (err) { setMessage(err instanceof Error ? err.message : 'Could not open this account.') }
    finally { setBusy(false) }
  }

  async function refresh(keepLocal?: boolean) {
    const s = active.current
    if (!s) return
    setBusy(true)
    try {
      await serial(s, async () => {
        const row = await remote(s.owner)
        const current = pendingCopy(s)
        const snapshot = row ? await unseal(s.owner, s.passphrase, row) : emptyWorkspace()
        if (current && keepLocal === undefined) {
          s.pending = current
          await transmit(s)
          return
        }
        const revision = row ? row.base + 1 : 0
        if (keepLocal && current) {
          const mine = await unseal(s.owner, s.passphrase, current)
          const mutation = crypto.randomUUID()
          const next = { base: revision, mutation, envelope: await seal(s.owner, s.passphrase, mine, revision, mutation) }
          localStorage.setItem(s.storageKey, JSON.stringify(next))
          s.pending = next
          await transmit(s)
        } else {
          s.revision = revision
          s.pending = null
          localStorage.removeItem(s.storageKey)
          openEditor(s, snapshot)
          setConflict(false)
          setMessage('Loaded cloud revision ' + revision + '.')
        }
      })
    } catch (err) { setMessage(err instanceof Error ? err.message : 'Sync unavailable.') }
    finally { setBusy(false) }
  }

  useEffect(() => {
    const online = () => {
      const s = active.current
      if (s?.pending) void serial(s, () => transmit(s)).catch(() => setMessage('Reconnect and select Sync now.'))
    }
    window.addEventListener('online', online)
    return () => window.removeEventListener('online', online)
  }, [])

  async function signOut() {
    const s = active.current
    if (!s) return
    setBusy(true)
    try {
      await s.chain
      active.current = null
      s.passphrase = ''
      onOpen(null)
      setConnected(null)
      setConflict(false)
      setMessage('Account workspace locked.')
      await client!.auth.signOut({ scope: 'local' })
    } finally { setBusy(false) }
  }

  if (!client) return null
  return <section className="panel" id="account" aria-label="Account synchronization"><details open={connected || recovery ? true : undefined}>
    <summary>Account and encrypted sync</summary>
    {connected ? <div className="actions">
      <button disabled={busy} onClick={() => void refresh()}>Sync now</button>
      {conflict && <><button disabled={busy} onClick={() => void refresh(false)}>Replace device edits with cloud copy</button>
        <button disabled={busy} onClick={() => void refresh(true)}>Replace cloud copy with device edits</button></>}
      <button disabled={busy} onClick={() => void signOut()}>Lock and sign out</button></div> :
      recovery ? <form method="post" onSubmit={recover}>
        {recovery === 'change' ? <label>New account password<input name="password" type="password" minLength={8} autoComplete="new-password" required /></label> :
          <label>Recovery email<input name="email" type="email" autoComplete="email" required /></label>}
        <div className="actions"><button disabled={!ready || busy}>{recovery === 'change' ? 'Save new password' : 'Send reset link'}</button>
          <button type="button" disabled={busy} onClick={() => setRecovery(null)}>Back to sign in</button></div>
      </form> : <form method="post" onSubmit={signIn}><p>Your account workspace holds an encrypted profile and job tracker. Keep the same sync passphrase on each device. Losing it prevents recovery.</p>
        {register && !publicSignupEmail && <p>Signup email is available to project team members. Anyone can use the tracker in this browser.</p>}
        <label>Account email<input type="email" name="email" autoComplete="username" required /></label>
        <label>Account password<input type="password" name="password" autoComplete={register ? 'new-password' : 'current-password'} required /></label>
        <label>Sync passphrase<input type="password" name="passphrase" autoComplete="off" minLength={12} maxLength={256} required /></label>
        <div className="actions"><button disabled={!ready || busy}>{register ? 'Create account' : 'Sign in and unlock'}</button>
        <button type="button" disabled={!ready || busy} onClick={() => setRegister(!register)}>{register ? 'Use existing account' : publicSignupEmail ? 'Register a new account' : 'Register a team account'}</button>
        {!register && <button type="button" disabled={!ready || busy} onClick={() => setRecovery('request')}>Forgot password?</button>}</div>
      </form>}
    {connected && <WorkerQueue client={client} project={project!} publicKey={publicKey!}
      owner={connected.owner} passphrase={connected.passphrase} />}
  </details>{message && <p role="status">{message}</p>}</section>
}
