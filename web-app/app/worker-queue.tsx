'use client'

import { useCallback, useEffect, useState, type FormEvent } from 'react'
import type { SupabaseClient } from '@supabase/supabase-js'
import { encryptJob, pairing } from '../worker-crypto'

type Device = { id: string; label: string; last_seen: string | null }
type Task = { id: string; device_id: string; state: string; created_at: string }
type Props = { client: SupabaseClient; project: string; publicKey: string; owner: string; passphrase: string }

export function WorkerQueue({ client, project, publicKey, owner, passphrase }: Props) {
  const [devices, setDevices] = useState<Device[]>([])
  const [tasks, setTasks] = useState<Task[]>([])
  const [code, setCode] = useState('')
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [loadError, setLoadError] = useState(false)
  const refresh = useCallback(async () => {
    const [d, t] = await Promise.all([
      client.from('nexaplyx_devices').select('id,label,last_seen').eq('owner_id', owner).order('created_at'),
      client.from('nexaplyx_tasks').select('id,device_id,state,created_at').eq('owner_id', owner).order('created_at', { ascending: false }).limit(30),
    ])
    setLoadError(Boolean(d.error || t.error))
    if (d.data) setDevices(d.data)
    if (t.data) setTasks(t.data)
  }, [client, owner])
  useEffect(() => { void refresh(); const timer = window.setInterval(() => void refresh(), 15000)
    return () => clearInterval(timer) }, [refresh])
  useEffect(() => { if (code) { const expiry = window.setTimeout(() => setCode(''), 600000)
    return () => clearTimeout(expiry) } }, [code])

  async function run(action: () => Promise<void>) {
    setBusy(true)
    try { await action(); await refresh() }
    catch (err) { setNotice(err instanceof Error ? err.message : 'Could not reach the queue. Refresh to check its status.') }
    finally { setBusy(false) }
  }
  function register(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const label = String(new FormData(event.currentTarget).get('label')).trim()
    if (!label) return
    void run(async () => {
      const id = crypto.randomUUID()
      const result = await pairing(owner, id, passphrase, project, publicKey)
      const { error } = await client.from('nexaplyx_devices').insert({ id, label, token_hash: result.hash })
      if (error) throw new Error('Could not register this computer.')
      setCode(result.code); setNotice('Paste this code into Desktop Settings within ten minutes.')
    })
  }
  function enqueue(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget, fields = new FormData(form)
    void run(async () => {
      const url = new URL(String(fields.get('url')).trim())
      if (url.protocol !== 'https:' || url.username || url.password || url.port) throw new Error('Enter a public HTTPS job posting URL.')
      const id = crypto.randomUUID(), device = String(fields.get('device'))
      const encrypted = await encryptJob(owner, device, passphrase, id, url.href, String(fields.get('mode')))
      const { error } = await client.from('nexaplyx_tasks').insert({ id, device_id: device, encrypted })
      if (error) throw new Error('Could not confirm delivery. Check recent requests before retrying.')
      form.reset(); setNotice('Queued. The paired desktop will prepare this posting for review.')
    })
  }
  return <section aria-label="Desktop queue"><h3>Desktop workers</h3>
    <p>Send a posting to a computer with a verified candidate profile. Requests wait here while the desktop is offline.</p>
    <form onSubmit={register}><label>Computer name<input name="label" required maxLength={80} placeholder="My Windows laptop"/></label>
      <button disabled={busy}>Generate pairing code</button></form>
    {code && <label>Pairing code<input aria-label="Pairing code" type="password" autoComplete="off" value={code} readOnly onFocus={e => e.target.select()}/>
      <button onClick={() => void navigator.clipboard.writeText(code).then(() => setNotice('Pairing code copied.'), () => setNotice('Select the pairing code and copy it.'))}>Copy code</button></label>}
    {loadError && <p role="alert">Could not refresh the worker queue. Check your connection.</p>}
    {devices.map(d => <div className="actions" key={d.id}><span>{d.label} · {d.last_seen ? 'Last seen ' + new Date(d.last_seen).toLocaleString() : 'Awaiting pairing'}</span>
      <button disabled={busy} onClick={() => {
        if (window.confirm('Revoke ' + d.label + ' and remove its cloud queue and history? Jobs already received remain on the computer.')) void run(async () => {
          const { error } = await client.from('nexaplyx_devices').delete().eq('id', d.id)
          if (error) throw new Error('Could not revoke this worker.')
          setCode(''); setNotice('Worker revoked.')
        })
      }}>Revoke</button></div>)}
    {devices.some(d => d.last_seen) && <form onSubmit={enqueue}><label>Job posting URL<input name="url" type="url" required maxLength={3000}/></label>
      <label>Send to<select name="device">{devices.filter(d => d.last_seen).map(d => <option key={d.id} value={d.id}>{d.label}</option>)}</select></label>
      <label>Document preparation<select name="mode"><option value="local">On-device</option><option value="gemini">Gemini on desktop</option></select></label>
      <button disabled={busy}>Queue for review</button></form>}
    {tasks.length > 0 && <><h4>Recent requests</h4><ul>{tasks.map(t => <li key={t.id}>
      {devices.find(d => d.id === t.device_id)?.label} · {new Date(t.created_at).toLocaleString()} · {t.state.replaceAll('_', ' ')}
    </li>)}</ul></>}
    {notice && <p role="status">{notice}</p>}
  </section>
}
