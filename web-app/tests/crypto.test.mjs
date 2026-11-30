import assert from 'node:assert/strict'
import test from 'node:test'
import { emptyWorkspace, seal, unseal } from '../secure-workspace.ts'
import { pairing, encryptJob } from '../worker-crypto.ts'

test('an account revision decrypts only with its owner, mutation and passphrase', async () => {
  const owner = crypto.randomUUID(), mutation = crypto.randomUUID(), pass = 'test passphrase for QA'
  const snapshot = emptyWorkspace()
  snapshot.profile.facts = 'Private test candidate fact'
  const envelope = await seal(owner, pass, snapshot, 0, mutation)
  assert.ok(!envelope.includes(snapshot.profile.facts))
  const record = { base: 0, mutation, envelope }
  assert.deepEqual(await unseal(owner, pass, record), snapshot)
  for (const [user, password, row] of [[crypto.randomUUID(), pass, record], [owner, pass + 'x', record],
    [owner, pass, { ...record, base: 1 }], [owner, pass, { ...record, mutation: crypto.randomUUID() }]]) {
    await assert.rejects(unseal(user, password, row))
  }
})

test('a paired device decrypts a request for its own task', async () => {
  const owner = crypto.randomUUID(), device = crypto.randomUUID(), task = crypto.randomUUID()
  const pass = 'test passphrase for QA', url = 'https://careers.example.org/jobs/2'
  const { hash, code } = await pairing(owner, device, pass, 'https://example.supabase.co', 'example')
  const pairingData = JSON.parse(atob(code))
  const actual = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(pairingData.secret))
  assert.equal(Buffer.from(actual).toString('hex'), hash)
  const encrypted = Buffer.from(await encryptJob(owner, device, pass, task, url, 'local'), 'base64')
  const key = await crypto.subtle.importKey('raw', Buffer.from(pairingData.aes, 'base64'), 'AES-GCM', false, ['decrypt'])
  const decrypt = id => crypto.subtle.decrypt({ name: 'AES-GCM', iv: encrypted.subarray(0, 12),
    additionalData: new TextEncoder().encode(['NXR1', device, id].join('/')) }, key, encrypted.subarray(12))
  assert.deepEqual(JSON.parse(new TextDecoder().decode(await decrypt(task))), { url, analysis_mode: 'local' })
  await assert.rejects(decrypt(crypto.randomUUID()))
})
