import { lookup } from 'node:dns/promises'
import { request as httpRequest } from 'node:http'
import { request as httpsRequest } from 'node:https'
import { isIP } from 'node:net'
import ipaddr from 'ipaddr.js'

export class UnsafePostingUrl extends Error {}

export function publicUrl(raw: string): URL {
  let url: URL
  try {
    url = new URL(raw.trim())
  } catch {
    throw new UnsafePostingUrl('Paste a complete public job posting URL, starting with https:// or http://.')
  }
  const host = url.hostname.replace(/\.$/, '')
  if (!['https:', 'http:'].includes(url.protocol) || url.username || url.password || url.port
    || raw.length > 3000 || !host.includes('.') || isIP(host.replace(/^\[|\]$/g, ''))
    || /(?:^|\.)(?:localhost|local|internal|home|lan|test|invalid)$/i.test(host)) {
    throw new UnsafePostingUrl('Use a public job website address. Private addresses and custom ports are unavailable.')
  }
  url.hash = ''
  return url
}

function globalAddress(address: string) {
  const ip = ipaddr.parse(address)
  if (ip.range() !== 'unicast') return false
  if (ip.kind() === 'ipv4') return !ipaddr.IPv4.parse(address).match(ipaddr.IPv4.parse('192.0.0.0'), 24)
  return ipaddr.IPv6.parse(address).match(ipaddr.IPv6.parse('2000::'), 3)
}

async function readOnce(url: URL, signal: AbortSignal) {
  signal.throwIfAborted()
  const resolved = await lookup(url.hostname, { all: true })
  if (!resolved.length || resolved.some(record => !globalAddress(record.address))) {
    throw new UnsafePostingUrl('This job website resolves to a private or reserved network address.')
  }
  const pinned = resolved.find(record => record.family === 4) ?? resolved[0]
  const request = url.protocol === 'https:' ? httpsRequest : httpRequest
  return new Promise<{ status: number; location?: string; body: string }>((resolve, reject) => {
    // Use the inspected address directly while preserving the hostname for TLS and HTTP.
    const options: import('node:https').RequestOptions = {
      protocol: url.protocol, hostname: pinned.address, servername: url.hostname,
      path: url.pathname + url.search, agent: false, signal,
      headers: { Host: url.host, Accept: 'text/html, application/json;q=0.9', 'Accept-Encoding': 'identity', 'User-Agent': 'Nexaplyx Job Import' },
    }
    const req = request(options, response => {
      response.on('error', reject)
      const status = response.statusCode ?? 0
      const location = response.headers.location
      if (status < 200 || status >= 300) {
        resolve({ status, location, body: '' })
        response.destroy()
        return
      }
      const type = response.headers['content-type'] ?? ''
      if (!/^\s*(?:text\/html|application\/(?:json|xhtml\+xml))(?:\s*;|\s*$)/i.test(type)
        || !['identity', undefined].includes(response.headers['content-encoding'])) {
        reject(new Error('Unsupported posting format'))
        response.destroy()
        return
      }
      const chunks: Buffer[] = []
      const limit = url.origin === 'https://api.ashbyhq.com' && url.pathname.startsWith('/posting-api/job-board/') ? 12_000_000 : 1_500_000
      let size = 0
      response.on('data', (chunk: Buffer) => {
        size += chunk.length
        if (size > limit) {
          reject(new Error('Posting exceeds size limit'))
          response.destroy()
          return
        }
        chunks.push(chunk)
      })
      response.on('end', () => resolve({ status, body: Buffer.concat(chunks).toString('utf8') }))
    })
    req.on('error', reject)
    req.end()
  })
}

export async function readPublicPosting(input: URL) {
  const signal = AbortSignal.timeout(9000)
  let url = input
  for (let attempt = 0; attempt < 4; attempt++) {
    const response = await readOnce(url, signal)
    if ([301, 302, 303, 307, 308].includes(response.status) && response.location) {
      url = publicUrl(new URL(response.location, url).href)
      continue
    }
    if (response.status >= 200 && response.status < 300 && response.body) return response.body
    throw new Error('Posting could not be read')
  }
  throw new Error('Too many redirects')
}
