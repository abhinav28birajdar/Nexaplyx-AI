const utf8 = new TextEncoder()
const hex = (bytes: Uint8Array) => Array.from(bytes, byte => byte.toString(16).padStart(2, '0')).join('')
const pack = (bytes: Uint8Array) => btoa(String.fromCharCode(...bytes))

async function deviceKey(owner: string, device: string, passphrase: string) {
  const material = await crypto.subtle.importKey('raw', utf8.encode(passphrase), 'PBKDF2', false, ['deriveBits'])
  const salt = utf8.encode('NEXAPLYX device queue v1/' + owner + '/' + device)
  return crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations: 600000 }, material, 256)
}

export async function pairing(owner: string, device: string, passphrase: string, url: string, key: string) {
  const secret = hex(crypto.getRandomValues(new Uint8Array(32)))
  const hash = hex(new Uint8Array(await crypto.subtle.digest('SHA-256', utf8.encode(secret))))
  const aes = pack(new Uint8Array(await deviceKey(owner, device, passphrase)))
  return { hash, code: btoa(JSON.stringify({ v: 1, device, secret, aes, url, key })) }
}

export async function encryptJob(owner: string, device: string, passphrase: string, task: string, url: string, mode: string) {
  const iv = crypto.getRandomValues(new Uint8Array(12))
  const raw = await deviceKey(owner, device, passphrase)
  const key = await crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['encrypt'])
  const additionalData = utf8.encode(['NXR1', device, task].join('/'))
  const cipher = await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData }, key,
    utf8.encode(JSON.stringify({ url, analysis_mode: mode })))
  return pack(new Uint8Array([...iv, ...new Uint8Array(cipher)]))
}
