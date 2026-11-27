import { canonicalPosting, postingSections } from '../../../posting'

type GreenhouseJob = { title?: unknown; company_name?: unknown; location?: { name?: unknown }; content?: unknown }

export async function GET(request: Request) {
  const target = canonicalPosting(new URL(request.url).searchParams.get('url') ?? '')
  if (!target) {
    return Response.json({ error: 'Paste a hosted Greenhouse job URL.' }, { status: 400 })
  }
  const upstream = 'https://boards-api.greenhouse.io/v1/boards/' + target.board + '/jobs/' + target.id
  try {
    const response = await fetch(upstream, { cache: 'no-store', redirect: 'error', signal: AbortSignal.timeout(10000) })
    if (response.status === 404) return Response.json({ error: 'This posting could not be found.' }, { status: 404 })
    if (!response.ok) throw new Error('Greenhouse unavailable')
    const stream = response.body?.getReader()
    if (!stream) throw new Error('Empty Greenhouse response')
    const decoder = new TextDecoder()
    let body = ''
    let bytes = 0
    try {
      while (true) {
        const { done, value } = await stream.read()
        if (done) break
        bytes += value.length
        if (bytes > 1_000_000) throw new Error('Posting exceeds size limit')
        body += decoder.decode(value, { stream: true })
      }
      body += decoder.decode()
    } finally {
      await stream.cancel()
    }
    const job: GreenhouseJob = JSON.parse(body)
    if (typeof job.title !== 'string' || typeof job.content !== 'string') throw new Error('Invalid job data')
    return Response.json({
      url: target.url,
      title: job.title,
      company: typeof job.company_name === 'string' ? job.company_name : target.board,
      location: typeof job.location?.name === 'string' ? job.location.name : '',
      sections: postingSections(job.content),
    }, { headers: { 'Cache-Control': 'no-store' } })
  } catch {
    return Response.json({ error: 'Greenhouse is unavailable. Try again in a moment.' }, { status: 502 })
  }
}
