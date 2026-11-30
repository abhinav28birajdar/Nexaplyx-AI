'use client'

import { useLayoutEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { AnimatePresence, motion, MotionConfig, useReducedMotion } from 'framer-motion'

const repository = 'https://github.com/abhinav28birajdar/Nexaplyx.ai'
const socials = [
  ['GitHub profile', 'https://github.com/abhinav28birajdar'],
  ['LinkedIn', 'https://www.linkedin.com/in/abhinav28birajdar/'],
  ['X', 'https://x.com/abhi28birajdar'],
  ['Instagram', 'https://www.instagram.com/abhinav28birajdar/'],
  ['Bluesky', 'https://bsky.app/profile/abhinav28birajdar.bsky.social'],
]

const steps = [
  { name: 'Import a posting', title: 'Product Designer', detail: 'Bring the employer’s public posting into your workspace and review the role in one place.', label: 'Posting details' },
  { name: 'Prepare your profile', title: 'Candidate profile', detail: 'Save your experience and skills in this browser, then print a resume from your profile.', label: 'Resume preparation' },
  { name: 'Track your progress', title: 'Application tracker', detail: 'Keep roles together and update each application as it moves from preparation to interview or closure.', label: 'Application history' },
]

type Theme = 'system' | 'light' | 'dark'

export function Header() {
  const product = useRef<HTMLDetailsElement>(null)

  return <header className="site-header">
    <a href="#top" className="brand"><img src="/icons/nexaplyx-mark.png" width="34" height="34" alt="" /> NEXAPLYX AI</a>
    <nav aria-label="Main navigation">
      <details className="product-menu" ref={product} onBlur={event => {
        if (!event.currentTarget.contains(event.relatedTarget)) event.currentTarget.open = false
      }} onKeyDown={event => {
        if (event.key === 'Escape' && product.current?.open) {
          product.current.open = false
          product.current.querySelector('summary')?.focus()
        }
      }}>
        <summary>Product</summary>
        <div className="product-links" onClick={() => { if (product.current) product.current.open = false }}>
          <a href="#workspace">Job tracker</a>
          {process.env.NEXT_PUBLIC_SUPABASE_URL && <a href="#account">Account and workers</a>}
          <a href="#candidate-profile">Candidate profile</a>
          <a href="#platforms">Desktop and Chrome</a>
        </div>
      </details>
      <a href="#workflow">How it works</a>
      <a href={repository}>GitHub</a>
    </nav>
    <div className="header-actions">
      <ThemePicker />
      <a className="button" href="#workspace">Open workspace</a>
    </div>
  </header>
}

function ThemePicker() {
  const [theme, setTheme] = useState<Theme>('system')
  useLayoutEffect(() => {
    const saved = document.documentElement.dataset.theme
    if (saved === 'light' || saved === 'dark') setTheme(saved)
  }, [])

  function applyTheme(value: Theme) {
    setTheme(value)
    document.documentElement.dataset.theme = value
    try {
      localStorage.setItem('nexaplyx-theme', value)
    } catch {
      // The theme still applies for this page when browser storage is unavailable.
    }
  }

  return <select className="theme-picker" aria-label="Color theme" value={theme} onChange={event => applyTheme(event.target.value as Theme)}>
    <option value="system">System</option>
    <option value="light">Light</option>
    <option value="dark">Dark</option>
  </select>
}

export function Introduction() {
  const hero = useRef<HTMLElement>(null)
  const [active, setActive] = useState(0)
  const reduceMotion = useReducedMotion()
  const step = steps[active]

  useLayoutEffect(() => {
    const media = gsap.matchMedia(hero.current)
    media.add('(prefers-reduced-motion: no-preference)', () => {
      gsap.from('[data-reveal]', { yPercent: 32, opacity: 0, duration: .75, stagger: .11, ease: 'power3.out', clearProps: 'transform,opacity' })
    })
    return () => media.revert()
  }, [])

  return <MotionConfig reducedMotion="user">
    <section className="intro" ref={hero} aria-labelledby="intro-title">
      <div className="intro-copy">
        <p className="eyebrow" data-reveal>Career workspace</p>
        <h1 id="intro-title"><span data-reveal>You Paste.</span><span data-reveal>AI Applies.</span></h1>
        <p data-reveal>Paste a job link to track the role. Connect the Windows agent to prepare documents, fill contact fields, and submit supported applications with your permission.</p>
        <div className="intro-actions" data-reveal>
          <a className="button" href="#workspace">Add a job posting</a>
          <a className="inline-link" href="#workflow">See how it works</a>
        </div>
      </div>
      <div className="showcase" id="workflow">
        <div className="preview">
          <div className="preview-bar"><span>Workspace preview</span><span>Demo</span></div>
          <div className="preview-body">
            <div className="preview-options" role="group" aria-label="Preview a workflow step">
              {steps.map((item, index) => <motion.button key={item.name} type="button" aria-pressed={active === index} onClick={() => setActive(index)} whileTap={reduceMotion ? undefined : { scale: .97 }}>{item.name}</motion.button>)}
            </div>
            <div className="preview-stage" aria-live="polite">
              <AnimatePresence initial={false} mode="wait">
                <motion.div key={step.name} initial={reduceMotion ? false : { opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={reduceMotion ? undefined : { opacity: 0 }} transition={{ duration: reduceMotion ? 0 : .15 }}>
                  <p className="preview-label">{step.label}</p>
                  <h2>{step.title}</h2>
                  <p>{step.detail}</p>
                </motion.div>
              </AnimatePresence>
            </div>
          </div>
        </div>
      </div>
    </section>
  </MotionConfig>
}

const platforms = [
  { title: 'Web workspace', description: 'Import postings, track applications and print a resume. Sign in to sync an encrypted workspace or send a posting to your paired computer.', href: '#workspace', action: 'Open workspace' },
  { title: 'Windows desktop', description: 'Research a role and prepare PDFs from verified facts. Review each application or authorize submission on supported forms.', setup: 'Install the Windows app and verify your profile. Choose on-device preparation or configure Gemini in Settings.' },
  { title: 'Chrome extension', description: 'Open a tracked job in the Windows agent, fill verified contact fields on matching application forms, and follow the result.', setup: 'Load the unpacked extension in Chrome, then pair it with a code from desktop Settings.' },
]

export function Platforms() {
  const heading = useRef<HTMLHeadingElement>(null)

  useLayoutEffect(() => {
    const title = heading.current
    if (!title) return
    gsap.registerPlugin(ScrollTrigger)
    const media = gsap.matchMedia()
    media.add('(prefers-reduced-motion: no-preference)', () => {
      gsap.from(title, {
        y: 16,
        duration: .55,
        ease: 'power2.out',
        scrollTrigger: { trigger: title, start: 'top 90%', once: true },
        clearProps: 'transform',
      })
    })
    return () => media.revert()
  }, [])

  return <section className="platforms" id="platforms" aria-labelledby="platforms-title">
    <h2 id="platforms-title" ref={heading}>Choose your workspace.</h2>
    <div className="platform-grid">
      {platforms.map(platform => <article className="platform" key={platform.title}>
        <h3>{platform.title}</h3>
        <p>{platform.description}</p>
        {platform.href ? <a className="inline-link" href={platform.href}>{platform.action}</a> :
          <details className="platform-setup"><summary>Setup</summary><p>{platform.setup}</p>
            <a className="inline-link" href={repository + '/releases/latest/download/' + (platform.title === 'Windows desktop' ? 'NexaplyxAI-Setup.exe' : 'NexaplyxAI-Chrome.zip')}>
              {platform.title === 'Windows desktop' ? 'Download Windows installer' : 'Download Chrome extension'}</a></details>}
      </article>)}
    </div>
  </section>
}

export function Footer() {
  return <footer className="site-footer">
    <div><strong>NEXAPLYX AI</strong><a href="https://abhinav28birajdar.vercel.app/">Built by Abhinav</a></div>
    <nav aria-label="Project and social links">
      <a href={repository}>GitHub repository</a>
      {socials.map(([label, href]) => <a key={label} href={href}>{label}</a>)}
    </nav>
  </footer>
}
