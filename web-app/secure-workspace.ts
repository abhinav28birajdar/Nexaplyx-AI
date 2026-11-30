import type { Candidate, TrackedJob } from './posting'

export type Snapshot = { profile: Candidate; jobs: TrackedJob[] }
export type Outbox = { base: number; mutation: string; envelope: string }
export type Vault = { id: string; initial: Snapshot; save: (snapshot: Snapshot) => Promise<void> }
export const emptyWorkspace = (): Snapshot => ({ profile: { name: '', email: '', facts: '' }, jobs: [] })
const encoder = new TextEncoder()
const decoder = new TextDecoder('utf-8', { fatal: true })

function encode(bytes: Uint8Array) {
  let raw = ''
  for (let i = 0; i < bytes.length; i += 8192) raw += String.fromCharCode(...bytes.subarray(i, i + 8192))
  return btoa(raw)
}

function decode(value: string) {
  return Uint8Array.from(atob(value), c => c.charCodeAt(0))
}

export function normalizeSnapshot(data: Snapshot): Snapshot {
  const str = (v: unknown, max: number) => {
    if (typeof v !== 'string' || v.length > max) throw new Error('Invalid saved workspace.')
    return v
  }
  const profile = { name: str(data.profile.name, 160), email: str(data.profile.email, 254), facts: str(data.profile.facts, 8000) }
  if (!Array.isArray(data.jobs) || data.jobs.length > 1000) throw new Error('Invalid job list.')
  const jobs = data.jobs.map(job => {
    const url = new URL(str(job.url, 3000))
    if (!['https:', 'http:'].includes(url.protocol) || url.username || url.password || url.port ||
        !['Preparing', 'Applied', 'Interview', 'Closed'].includes(job.status) ||
        !Array.isArray(job.sections) || job.sections.length > 100) throw new Error('Invalid tracked job.')
    return { url: url.href, title: str(job.title, 1000), company: str(job.company, 1000), location: str(job.location, 1000),
      status: job.status, sections: job.sections.map(line => str(line, 2000)), ...(job.importNotice ? { importNotice: str(job.importNotice, 1000) } : {}) }
  })
  return { profile, jobs }
}

async function key(passphrase: string, salt: Uint8Array<ArrayBuffer>) {
  if (passphrase.length < 12 || passphrase.length > 256) throw new Error('Use a sync passphrase between 12 and 256 characters.')
  const material = await crypto.subtle.importKey('raw', encoder.encode(passphrase), 'PBKDF2', false, ['deriveKey'])
  return crypto.subtle.deriveKey({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: 600000 }, material,
    { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt'])
}

export async function seal(owner: string, passphrase: string, data: Snapshot, base: number, mutation: string) {
  const bytes = encoder.encode(JSON.stringify(normalizeSnapshot(data)))
  if (bytes.length > 1000000) throw new Error('The workspace exceeds the 1 MB sync limit.')
  const salt = crypto.getRandomValues(new Uint8Array(16))
  const iv = crypto.getRandomValues(new Uint8Array(12))
  const additionalData = encoder.encode([owner, base + 1, mutation].join('/'))
  const cipher = await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData }, await key(passphrase, salt), bytes)
  return ['NX1', encode(salt), encode(iv), encode(new Uint8Array(cipher))].join('.')
}

export async function unseal(owner: string, passphrase: string, record: Outbox): Promise<Snapshot> {
  try {
    const parts = record.envelope.split('.')
    if (parts.length !== 4 || parts[0] !== 'NX1' || record.envelope.length > 1400000) throw new Error()
    const salt = decode(parts[1]), iv = decode(parts[2])
    if (salt.length !== 16 || iv.length !== 12) throw new Error()
    const additionalData = encoder.encode([owner, record.base + 1, record.mutation].join('/'))
    const data = await crypto.subtle.decrypt({ name: 'AES-GCM', iv, additionalData }, await key(passphrase, salt), decode(parts[3]))
    return normalizeSnapshot(JSON.parse(decoder.decode(data)))
  } catch {
    throw new Error('Could not unlock this workspace. Check the sync passphrase.')
  }
}
