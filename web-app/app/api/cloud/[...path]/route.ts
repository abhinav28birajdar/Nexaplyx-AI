import { NextRequest } from 'next/server'

export const runtime = 'nodejs'
export const dynamic = 'force-dynamic'

async function proxy(req: NextRequest, ctx: {params: Promise<{path: string[]}>}) {
  const target = process.env.CLOUD_API_URL
  if (!target) return Response.json({detail:'The cloud API has not been configured for this deployment.'},{status:503})
  const {path} = await ctx.params
  if (!path.length || path.some(v=>!/^[-\w.]+$/.test(v) || v==='.' || v==='..')) return new Response(null,{status:400})
  if (req.method!=='GET' && req.headers.get('origin')!==req.nextUrl.origin) return new Response(null,{status:403})
  const token = req.headers.get('authorization')
  if (!token?.startsWith('Bearer ')) return Response.json({detail:'Please sign in.'},{status:401})
  const max = 5_200_000
  if (Number(req.headers.get('content-length'))>max) return new Response(null,{status:413})
  const chunks: Uint8Array<ArrayBuffer>[] = []
  if (req.body) {
    const reader=req.body.getReader()
    let length=0
    for (;;) {
      const chunk=await reader.read()
      if (chunk.done) break
      length+=chunk.value.length
      if (length>max) {await reader.cancel(); return new Response(null,{status:413})}
      chunks.push(new Uint8Array(chunk.value))
    }
  }
  try {
    const upstream=await fetch(target.replace(/\/$/,'')+'/v1/'+path.map(encodeURIComponent).join('/'),{
      method:req.method,redirect:'error',cache:'no-store',signal:AbortSignal.timeout(40000),
      headers:{Authorization:token,'Content-Type':req.headers.get('content-type') || 'application/json'},
      body:chunks.length?new Blob(chunks):undefined,
    })
    const headers=new Headers({'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'})
    for (const header of ['content-type','content-disposition']) {
      const value=upstream.headers.get(header)
      if (value) headers.set(header,value)
    }
    return new Response(upstream.body,{status:upstream.status,headers})
  } catch {return Response.json({detail:'The cloud API is unavailable.'},{status:503})}
}
export { proxy as GET, proxy as PUT, proxy as POST, proxy as DELETE }
