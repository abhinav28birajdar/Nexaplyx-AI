'use client'
import {useEffect, useState} from 'react'
import {account} from '../cloud-client'

export function RunPreview({job}:{job:string}) {
  const [src,setSrc]=useState(''), [message,setMessage]=useState('Waiting for the browser to open…')
  useEffect(()=>{
    const endpoint=process.env.NEXT_PUBLIC_LIVE_URL
    if (!endpoint || !account) {setMessage('Live browser streaming is unavailable on this deployment.');return}
    let stopped=false, url='', socket:WebSocket|undefined, timer:ReturnType<typeof setTimeout>
    async function open(){
      try {
        const {jwt}=await account!.createJWT()
        if(stopped)return
        socket=new WebSocket(endpoint!.replace(/\/$/,'')+'/live/'+encodeURIComponent(job))
        socket.onopen=()=>socket?.send(jwt)
        socket.onmessage=e=>{
          if(stopped||!(e.data instanceof Blob))return
          if(url)URL.revokeObjectURL(url)
          url=URL.createObjectURL(new Blob([e.data],{type:'image/jpeg'}))
          setSrc(url);setMessage('Live · private fields are masked')
        }
        socket.onclose=()=>{if(!stopped){setSrc('');setMessage('Waiting for a browser frame…');timer=setTimeout(open,5000)}}
      }catch{if(!stopped)setMessage('Could not authorize the live view.')}
    }
    void open()
    return ()=>{stopped=true;clearTimeout(timer);if(socket)socket.close();if(url)URL.revokeObjectURL(url)}
  },[job])
  return <figure className="live-browser">{src&&<img src={src} alt="Current application form in the remote browser"/>}<figcaption>{message}</figcaption></figure>
}
