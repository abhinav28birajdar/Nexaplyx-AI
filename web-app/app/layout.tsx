import type { Metadata } from 'next'
import { ServiceWorker } from './service-worker'
import '../styles.css'

export const metadata: Metadata = {
  title: 'Nexaplyx AI',
  description: 'Import public job postings, prepare your candidate profile, and track your applications in one workspace.',
}

export default function Layout({ children }: Readonly<{ children: React.ReactNode }>) {
  const themeBootstrap = "try { const theme = localStorage.getItem('nexaplyx-theme'); if (theme === 'light' || theme === 'dark') document.documentElement.dataset.theme = theme } catch {}"
  return <html lang="en" suppressHydrationWarning>
    <head><script dangerouslySetInnerHTML={{ __html: themeBootstrap }} /></head>
    <body>{children}<ServiceWorker /></body>
  </html>
}
