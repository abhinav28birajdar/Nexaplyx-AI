import { load } from 'cheerio'
import type { Posting } from './posting'

function record(value: unknown): Record<string, unknown> {
  return value !== null && typeof value === 'object' ? value as Record<string, unknown> : {}
}

function text(value: unknown, limit = 240) {
  return typeof value === 'string' ? value.trim().slice(0, limit) : ''
}

function jobRecords(value: unknown, depth = 0): Record<string, unknown>[] {
  if (depth > 8) return []
  if (Array.isArray(value)) return value.slice(0, 100).flatMap(item => jobRecords(item, depth + 1))
  const item = record(value)
  const type = item['@type']
  if ([type].flat().some(entry => typeof entry === 'string' && /(?:^|[/#:])JobPosting$/.test(entry))) return [item]
  return jobRecords(item['@graph'], depth + 1)
}

export function descriptionSections(html: string) {
  const $ = load(html)
  $('script,style,template,noscript,svg,iframe').remove()
  $('p,li,br,h1,h2,h3,h4,div,section').each((_, element) => {
    $(element).after('\n')
  })
  return $('body').text().split(/\n+/).map(line => line.replace(/\s+/g, ' ').trim().slice(0, 1800))
    .filter(Boolean).slice(0, 100)
}

export function extractPosting(html: string, url: URL): Posting | null {
  const $ = load(html)
  const candidates = $('script[type="application/ld+json"]').toArray().slice(0, 25).flatMap(element => {
    try {
      return jobRecords(JSON.parse($(element).text()))
    } catch {
      return []
    }
  })
  const job = candidates.length === 1 ? candidates[0] : {}
  const location = [job.jobLocation].flat().map(item => {
    const address = record(record(item).address)
    return [address.addressLocality, address.addressRegion, address.addressCountry].map(value => text(value)).filter(Boolean).join(', ')
  }).filter(Boolean).slice(0, 4).join(' · ')
  const meta = (property: string) => text($('meta[property="' + property + '"]').first().attr('content'), 800)
  $('nav,header,footer,aside,form,script,style,template,noscript,svg,iframe').remove()
  const title = text(job.title) || text($('main h1,article h1,h1').first().text()) || meta('og:title') || text($('title').first().text())
  const visible = $('main,article,[role="main"],.posting-page').first().html()
  const description = text(job.description, 80_000)
  const sections = descriptionSections(description || visible || meta('og:description'))
  if (!title || !sections.length) return null
  return {
    url: url.href, title, company: text(record(job.hiringOrganization).name) || meta('og:site_name') || url.hostname,
    location: location || (job.jobLocationType === 'TELECOMMUTE' ? 'Remote' : ''),
    sections,
  }
}
