import { outcomeLabels, type ApplicationOutcome } from './applicationOutcomes'

export type AnalyticsSummary = {
  tracked: number
  recorded: number
  verified: number
  pending: number
  preparation_failures: number
  uncertain: number
  resumes: number
  cover_letters: number
  responses: number
  response_rate: number | null
  stages: Record<ApplicationOutcome, number>
  groups: Record<'company' | 'title' | 'location' | 'skills' | 'errors', { label: string; count: number }[]>
  usage: { model: string; requests: number; tokens: number }[]
}

const groups = [
  ['company', 'Applications by company'], ['title', 'Applications by role'],
  ['location', 'Applications by location'], ['skills', 'Frequently requested skills'],
  ['errors', 'Current application errors'],
] as const

export function Analytics({ summary }: { summary: AnalyticsSummary | null }) {
  if (!summary) return <p className="muted">Waiting for analytics from the local agent.</p>
  return <>
    <section className="metrics" aria-label="Application metrics">
      {[
        [summary.tracked, 'Tracked jobs'], [summary.recorded, 'Recorded applications'],
        [summary.verified, 'Verified submissions'], [summary.pending, 'Pending applications'],
        [summary.preparation_failures, 'Preparation failures'], [summary.uncertain, 'Uncertain submissions'],
        [summary.resumes, 'Generated resumes'], [summary.cover_letters, 'Generated cover letters'],
      ].map(([value, label]) => <article className="panel metric" key={label}><strong>{value}</strong><span>{label}</span></article>)}
    </section>
    <div className="columns">
      <section className="panel">
        <h2>Application outcomes</h2>
        <p>{summary.response_rate === null ? 'Response rate unavailable until an application is recorded.' :
          <><strong>{summary.response_rate}% recorded response rate</strong> · {summary.responses} of {summary.recorded} applications</>}</p>
        <dl className="analytics-list">{(Object.keys(outcomeLabels) as ApplicationOutcome[]).map(stage =>
          <div key={stage}><dt>{outcomeLabels[stage]}</dt><dd>{summary.stages[stage]}</dd></div>)}</dl>
      </section>
      <section className="panel">
        <h2>Gemini usage</h2>
        {summary.usage.length ? <dl className="analytics-list">{summary.usage.map(({ model, requests, tokens }) =>
          <div key={model}><dt>{model}</dt><dd>{requests.toLocaleString()} requests · {tokens.toLocaleString()} tokens</dd></div>)}</dl> :
          <p className="muted">No model usage recorded.</p>}
      </section>
    </div>
    <div className="columns">
      {groups.map(([key, title]) => <section className="panel" key={key}>
        <h2>{title}</h2>
        {summary.groups[key].length ? <dl className="analytics-list">{summary.groups[key].map(({ label, count }) =>
          <div key={label}><dt>{label}</dt><dd>{count}</dd></div>)}</dl> :
          <p className="muted">No records to display.</p>}
      </section>)}
    </div>
  </>
}
