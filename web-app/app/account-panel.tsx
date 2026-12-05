'use client'
import { useEffect, useState, type FormEvent } from 'react'
import { account, configured, ID, OAuthProvider } from '../cloud-client'
import type { Models } from 'appwrite'
import Link from 'next/link'

export type User=Models.User<Models.Preferences>

export function AccountPanel({section,user,refresh}:{section:string;user:User|null;refresh:()=>Promise<void>}){
  const [notice,setNotice]=useState('')
  const [busy,setBusy]=useState(false)
  const [sessions,setSessions]=useState<{id:string;device:string;current:boolean}[]>([])
  const [params,setParams]=useState<{userId:string;secret:string}|null>(null)
  useEffect(()=>{
    if (!['reset','verify'].includes(section)) return
    const q=new URLSearchParams(location.search)
    const userId=q.get('userId'),secret=q.get('secret')
    if(userId && secret){setParams({userId,secret});history.replaceState(null,'',location.pathname)}
  },[section])
  async function run(fn:()=>Promise<void>){
    setBusy(true);setNotice('')
    try {await fn()}catch(e){setNotice(e instanceof Error?e.message:'Could not reach Appwrite.')}
    finally{setBusy(false)}
  }
  async function submit(e:FormEvent<HTMLFormElement>){
    e.preventDefault()
    const data=new FormData(e.currentTarget)
    const value=(key:string)=>String(data.get(key)||'')
    await run(async()=>{
      if(!account) return
      if(section==='recover'){
        await account.createRecovery({email:value('email').trim(),url:location.origin+'/workspace/reset'})
        setNotice('Check your inbox for the recovery link.');return
      }
      if(section==='reset' || section==='verify'){
        if(!params) throw Error('Open the complete link from your email.')
        if(section==='reset') await account.updateRecovery({...params,password:value('password')})
        else await account.updateEmailVerification(params)
        setParams(null);await refresh();setNotice(section==='reset'?'Password changed. You can sign in.':'Email verified.');return
      }
      const email=value('email').trim()
      if(section==='signup') await account.create({userId:ID.unique(),email,password:value('password'),name:value('name').trim()})
      await account.createEmailPasswordSession({email,password:value('password')})
      if(section==='signup'){
        try {
          await account.createEmailVerification({url:location.origin+'/workspace/verify'})
          setNotice('Open the verification link in your inbox to unlock your workspace.')
        } catch {
          setNotice('Your account was created. Use Send verification email to request another link.')
        }
        await refresh()
        return
      }
      location.assign('/workspace/dashboard')
    })
  }
  if(!configured) return <div className="panel"><h2>Connect Appwrite to enable accounts</h2><p>Set the public Appwrite endpoint and project ID for this deployment. Account and queue actions become available once the project is connected.</p><Link href="/workspace/help">Deployment diagnostics</Link></div>
  if(user && !['reset','verify'].includes(section)) return <section className="panel"><h2>Account</h2><p>{user.email} · {user.emailVerification?'Email verified':'Email verification pending'}</p>
    <div className="actions">{!user.emailVerification && <button disabled={busy} onClick={()=>run(async()=>{await account!.createEmailVerification({url:location.origin+'/workspace/verify'});setNotice('Verification email requested.')})}>Send verification email</button>}
    <button disabled={busy} onClick={()=>run(async()=>{const s=await account!.listSessions();setSessions(s.sessions.map(x=>({id:x.$id,device:x.clientName+' / '+x.osName,current:x.current})))})}>View sessions</button>
    <button disabled={busy} onClick={()=>run(async()=>{await account!.deleteSession({sessionId:'current'});location.assign('/workspace/signin')})}>Sign out</button></div>
    {user.emailVerification&&section!=='settings'&&<Link href="/workspace/dashboard">Open your workspace</Link>}
    {sessions.map(s=><p key={s.id}>{s.device} {s.current?'(this session)':<button onClick={()=>run(async()=>{await account!.deleteSession({sessionId:s.id});setSessions(sessions.filter(x=>x.id!==s.id))})}>End session</button>}</p>)}<p role="status">{notice}</p></section>
  const email=!['verify','reset'].includes(section), password=!['verify','recover'].includes(section)
  const title=({signup:'Create an account',recover:'Recover your account',reset:'Choose a new password',verify:'Verify your email'} as Record<string,string>)[section]||'Sign in'
  return <section className="panel auth-panel"><h2>{title}</h2><form onSubmit={submit}>
    {section==='signup'&&<label>Full name<input name="name" autoComplete="name" required maxLength={128}/></label>}
    {email&&<label>Email<input name="email" type="email" autoComplete="email" required/></label>}
    {password&&<label>Password<input name="password" type="password" autoComplete={['signup','reset'].includes(section)?'new-password':'current-password'} required minLength={8}/></label>}
    <button disabled={busy||(['reset','verify'].includes(section)&&!params)}>{busy?'Please wait…':section==='recover'?'Send recovery email':title}</button></form>
    {['reset','verify'].includes(section)&&!params&&!notice&&<p>Open the link from your email to continue.</p>}
    {section==='verify'&&user?.emailVerification&&<Link href="/workspace/dashboard">Open your workspace</Link>}
    {process.env.NEXT_PUBLIC_GOOGLE_LOGIN_ENABLED==='true'&&['signin','signup','dashboard','new'].includes(section)&&<button className="secondary" disabled={busy} onClick={()=>run(async()=>{await account!.createOAuth2Session({provider:OAuthProvider.Google,success:location.origin+'/workspace',failure:location.origin+'/workspace/signin'})})}>Continue with Google</button>}
    <div className="actions"><Link href="/workspace/signin">Sign in</Link><Link href="/workspace/signup">Create account</Link><Link href="/workspace/recover">Forgot password?</Link></div>
    <p role="status">{notice}</p></section>
}
