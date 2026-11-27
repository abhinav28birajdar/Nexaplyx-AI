import type { Metadata } from 'next'
import '../styles.css'

export const metadata: Metadata = {
  title: 'Nexaplyx AI',
  description: 'Prepare and track Greenhouse applications.',
}

export default function Layout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>
}
