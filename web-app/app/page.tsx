import { Header, Introduction, Footer } from './site-ui'
import Link from 'next/link'

export default function Home(){
  return <div className="shell" id="top"><Header/><main><Introduction/>
    <section className="platforms" id="how"><h2>One profile, every application.</h2><div className="platform-grid">
      <article className="platform"><h3>Prepare</h3><p>Verify your experience once. Generate a résumé and cover letter using those facts.</p><Link className="inline-link" href="/workspace/profile">Candidate profile</Link></article>
      <article className="platform"><h3>Apply</h3><p>Paste a job link and choose whether to review the documents or authorize a supported form submission.</p><Link className="inline-link" href="/workspace/new">New application</Link></article>
      <article className="platform"><h3>Track</h3><p>Follow each step, answer employer questions and see the reference when the employer confirms receipt.</p><Link className="inline-link" href="/workspace/tracker">Application tracker</Link></article>
    </div></section></main><Footer/></div>
}
