import { descriptionSections } from './extract-posting'
import { readPublicPosting } from './public-posting'
import type { Posting } from './posting'

const hostedJob = /^\/([a-z0-9_-]{1,120})\/([\da-f]{8}(?:-[\da-f]{4}){3}-[\da-f]{12})(?:\/(?:apply|application))?\/?$/i
const smartJob = /^\/([a-z0-9_-]{1,120})\/(\d{6,24})(?:-[^/]*)?\/?$/i

export async function providerPosting(url: URL): Promise<Posting | null> {
  const smart = url.hostname === 'jobs.smartrecruiters.com'
  const ashby = url.hostname === 'jobs.ashbyhq.com'
  const lever = ['jobs.lever.co', 'jobs.eu.lever.co'].includes(url.hostname)
  if (url.protocol !== 'https:' || !(smart || ashby || lever)) return null
  const match = (smart ? smartJob : hostedJob).exec(url.pathname)
  if (!match) return null
  const [, board, id] = match
  const canonical = url.origin + (smart ? url.pathname.replace(/\/$/, '') : '/' + board + '/' + id)
  let title: unknown, company: unknown = board, location: unknown, sections: string[]
  if (ashby) {
    const json = JSON.parse(await readPublicPosting(new URL('https://api.ashbyhq.com/posting-api/job-board/' + board)))
    const listed = Array.isArray(json.jobs) && json.jobs.filter((job: { isListed?: boolean; jobUrl?: string }) => job?.isListed === true && job.jobUrl === canonical)
    if (!listed || listed.length !== 1) return null
    const job = listed[0]
    title = job.title
    location = job.location
    sections = descriptionSections(job.descriptionHtml || job.descriptionPlain || '')
  } else if (lever) {
    const api = url.hostname === 'jobs.lever.co' ? 'api.lever.co' : 'api.eu.lever.co'
    const job = JSON.parse(await readPublicPosting(new URL('https://' + api + '/v0/postings/' + board + '/' + id + '?mode=json')))
    if (job.id !== id || job.hostedUrl !== canonical) return null
    title = job.text
    location = job.categories?.location
    const lists = Array.isArray(job.lists) ? job.lists.map((item: { content?: string }) => item.content) : []
    sections = descriptionSections([job.description, ...lists, job.additional].filter(Boolean).join('\n'))
  } else {
    const job = JSON.parse(await readPublicPosting(new URL('https://api.smartrecruiters.com/v1/companies/' + board + '/postings/' + id)))
    if (String(job.id) !== id || job.internal === true) return null
    title = job.name
    company = job.company?.name || board
    location = job.location?.city
    sections = descriptionSections(['companyDescription', 'jobDescription', 'qualifications', 'additionalInformation']
      .map(key => job.jobAd?.sections?.[key]?.text).filter(Boolean).join('\n'))
  }
  if (typeof title !== 'string' || !title.trim() || !sections.length) return null
  return { url: canonical, title: title.slice(0, 240), company: typeof company === 'string' ? company.slice(0, 240) : board,
    location: typeof location === 'string' ? location.slice(0, 240) : '', sections }
}
