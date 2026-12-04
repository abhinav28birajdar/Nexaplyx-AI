import {notFound} from 'next/navigation'
import {CloudWorkspace} from '../../workspace-ui'
import {sections} from '../../../workspace-sections'
import {Header, Footer} from '../../site-ui'

export default async function Page({params}:{params:Promise<{section?:string[]}>}){
  const {section=[]}=await params
  const selected=section[0]||'dashboard'
  if(section.length>1 || !sections.includes(selected)) notFound()
  return <div className="shell" id="top"><Header/><main><CloudWorkspace section={selected}/></main><Footer/></div>
}
