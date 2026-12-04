import { Account, Client, ID, OAuthProvider } from 'appwrite'

const endpoint = process.env.NEXT_PUBLIC_APPWRITE_ENDPOINT
const project = process.env.NEXT_PUBLIC_APPWRITE_PROJECT_ID
export const configured = Boolean(endpoint && project)
export const client = configured ? new Client().setEndpoint(endpoint!).setProject(project!) : null
export const account = client ? new Account(client) : null
export { ID, OAuthProvider }

export async function gateway(path:string, init:RequestInit={}) {
  if (!account) throw Error('This deployment needs an Appwrite project.')
  const {jwt} = await account.createJWT()
  const response=await fetch('/api/cloud/'+path,{...init,cache:'no-store',headers:{
    ...(init.body && !(init.body instanceof FormData)?{'Content-Type':'application/json'}:{}),
    Authorization:'Bearer '+jwt,
  }})
  if (!response.ok) {
    const data=await response.json().catch(()=>({}))
    throw Error(typeof data.detail==='string'?data.detail:'Could not complete this request ('+response.status+').')
  }
  return response
}
