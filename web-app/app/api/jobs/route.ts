import { canonicalPosting } from '../../../posting'
import { descriptionSections, extractPosting } from '../../../extract-posting'
import { publicUrl, readPublicPosting, UnsafePostingUrl } from '../../../public-posting'
import { providerPosting } from '../../../provider-posting'

export const runtime = 'nodejs'

export async function GET(request: Request) {
  try {
    const url = publicUrl(new URL(request.url).searchParams.get('url') ?? '')
    const target = canonicalPosting(url.href)
    if (target) {
      try {
        const source = new URL('https://boards-api.greenhouse.io/v1/boards/' + target.board + '/jobs/' + target.id)
        const job = JSON.parse(await readPublicPosting(source))
        if (typeof job.title === 'string' && typeof job.content === 'string') {
          const decoded = job.content.replace(/&(amp|lt|gt|quot|nbsp|#39);/g, (match: string) => {
            const chars: Record<string, string> = { '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&nbsp;': ' ', '&#39;': "'" }
            return chars[match]
          })
          return Response.json({
            url: target.url, title: job.title,
            company: typeof job.company_name === 'string' ? job.company_name : target.board,
            location: typeof job.location?.name === 'string' ? job.location.name : '',
            sections: descriptionSections(decoded),
          })
        }
      } catch (error) {
        if (error instanceof UnsafePostingUrl) throw error
        // A board API may be unavailable even when its public posting is readable.
      }
    }
    try {
      const posting = await providerPosting(url)
      if (posting) return Response.json(posting)
    } catch (error) {
      if (error instanceof UnsafePostingUrl) throw error
    }
    try {
      const imported = extractPosting(await readPublicPosting(url), url)
      if (imported) return Response.json(imported)
    } catch (error) {
      if (error instanceof UnsafePostingUrl) throw error
    }
    return Response.json({
      url: url.href, title: 'Saved job link', company: url.hostname, location: '', sections: [],
      importNotice: 'The posting details could not be imported. Open the original page to read them.',
    })
  } catch (error) {
    if (error instanceof UnsafePostingUrl) return Response.json({ error: error.message }, { status: 400 })
    return Response.json({ error: 'The job link could not be processed.' }, { status: 502 })
  }
}
