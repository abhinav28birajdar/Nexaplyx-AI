'use client'
import {useEffect,useState} from 'react'
import {gateway} from '../cloud-client'

export function GmailSettings(){
  const [connected,setConnected]=useState<boolean|null>(null),[busy,setBusy]=useState(false),[notice,setNotice]=useState('')
  const [messages,setMessages]=useState<{subject:string;date:string}[]>([])
  useEffect(()=>{
    let active=true
    const query=new URLSearchParams(location.search)
    const code=query.get('code'),state=query.get('state'),error=query.get('error')
    if(code||error) history.replaceState(null,'',location.pathname)
    async function initialize(){
      try{
        if(code&&state) await gateway('gmail/callback',{method:'POST',body:JSON.stringify({code,state})})
        const data=await (await gateway('gmail')).json()
        if(active){setConnected(data.connected);if(error)setNotice('Google authorization was cancelled.')}
      }catch(e){if(active)setNotice(e instanceof Error?e.message:'Could not load Gmail connection.')}
    }
    void initialize()
    return ()=>{active=false}
  },[])
  async function run(action:string){
    setBusy(true);setNotice('')
    try{
      if(action==='connect'){const data=await(await gateway('gmail/connect',{method:'POST'})).json();location.assign(data.url)}
      if(action==='disconnect'){await gateway('gmail',{method:'DELETE'});setConnected(false);setMessages([])}
      if(action==='updates'){const data=await(await gateway('gmail/updates',{method:'POST'})).json();setMessages(data.messages);if(!data.messages.length)setNotice('No matching messages in the past 30 days.')}
    }catch(e){setNotice(e instanceof Error?e.message:'Gmail request failed.')}finally{setBusy(false)}
  }
  return <section className="panel"><h2>Recruitment email</h2><p>Connect Gmail to read recent application and interview subject lines. You can revoke access here.</p>
    {connected?<div className="actions"><button disabled={busy} onClick={()=>run('updates')}>Check recent email</button><button className="secondary" disabled={busy} onClick={()=>run('disconnect')}>Disconnect Gmail</button></div>:<button disabled={busy||connected===null} onClick={()=>run('connect')}>Connect Gmail</button>}
    <ol>{messages.map((m,i)=><li key={i}>{m.subject} <time>{m.date}</time></li>)}</ol><p role="status">{notice}</p></section>
}
