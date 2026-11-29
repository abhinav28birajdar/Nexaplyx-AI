import type { MetadataRoute } from 'next'

export default function manifest(): MetadataRoute.Manifest {
  return {
    id: '/',
    name: 'NEXAPLYX AI',
    short_name: 'NEXAPLYX',
    description: 'Prepare and track job applications.',
    start_url: '/',
    scope: '/',
    display: 'standalone',
    background_color: '#f8f7f8',
    theme_color: '#e11d48',
    icons: [
      { src: '/icons/nexaplyx-192.png', sizes: '192x192', type: 'image/png' },
      { src: '/icons/nexaplyx-512.png', sizes: '512x512', type: 'image/png' },
    ],
  }
}
