export type InterviewPlan = {
  company: string
  title: string
  posting_summary: string
  sections: { title: string; prompts: string[] }[]
  skills_to_review: string[]
  qualifications_to_review: string[]
  checklist: string[]
}

export function InterviewPrep({ plan, chooseAnother }: { plan: InterviewPlan; chooseAnother: () => void }) {
  return <>
    <section className="panel">
      <div className="section-heading">
        <div><h2>{plan.title}</h2><p className="muted">{plan.company}</p></div>
        <button onClick={chooseAnother}>Choose another application</button>
      </div>
      <p>{plan.posting_summary}</p>
    </section>
    <div className="columns">
      {plan.sections.filter(section => section.prompts.length > 0).map(section =>
        <section className="panel" key={section.title}>
          <h2>{section.title}</h2>
          <ol>{section.prompts.map(prompt => <li key={prompt}>{prompt}</li>)}</ol>
        </section>)}
      <section className="panel">
        <h2>Study topics</h2>
        {plan.skills_to_review.length > 0 ? <>
          <p className="muted">Required skills without a matching mention in the application profile.</p>
          <ul>{plan.skills_to_review.map(skill => <li key={skill}>{skill}</li>)}</ul>
        </> : <p className="muted">No missing skill mentions were identified.</p>}
        {plan.qualifications_to_review.length > 0 && <>
          <h3>Qualifications to review</h3>
          <ul>{plan.qualifications_to_review.map((item, index) => <li key={index}>{item}</li>)}</ul>
        </>}
      </section>
      <section className="panel">
        <h2>Interview checklist</h2>
        {plan.checklist.map(item => <label className="check" key={item}><input type="checkbox" /> {item}</label>)}
      </section>
    </div>
  </>
}
