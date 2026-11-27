export type Posting = { url: string; title: string; company: string; location: string; sections: string[] }
export type Candidate = { name: string; email: string; facts: string }
export type TrackedJob = Posting & { status: 'Preparing' | 'Applied' | 'Interview' | 'Closed' }

export function canonicalPosting(raw: string) {
  try {
    const url = new URL(raw.trim())
    if (url.protocol !== 'https:' || url.username || url.password || url.port
      || !['boards.greenhouse.io', 'job-boards.greenhouse.io'].includes(url.hostname)) return null
    const match = /^\/([a-z0-9_-]{1,120})\/jobs\/(\d{1,18})\/?$/i.exec(url.pathname)
    if (!match) return null
    const [, board, id] = match
    return { board, id, url: 'https://job-boards.greenhouse.io/' + board + '/jobs/' + id }
  } catch {
    return null
  }
}

export function postingSections(html: string) {
  const decoded = html.replace(/&(amp|lt|gt|quot|nbsp|#39);/g, (match) => {
    const chars: Record<string, string> = { '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&nbsp;': ' ', '&#39;': "'" }
    return chars[match] ?? match
  })
  return decoded.replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1\s*>/gi, '')
    .replace(/<\/?(?:p|br|li|div|h[1-6])\b[^>]*>/gi, '\n')
    .replace(/<[^>]*>/g, '')
    .split('\n')
    .map(line => line.replace(/\s+/g, ' ').trim())
    .filter(Boolean)
    .slice(0, 160)
}
