import {test,expect,type Page} from '@playwright/test'
import {resolve} from 'node:path'
import {writeFile} from 'node:fs/promises'
import {signInCustomer} from './helpers/auth'

const api=process.env.NUXT_PUBLIC_API_BASE||'http://localhost:18021'
const pin=process.env.PLAYWRIGHT_LOCAL_CERT_PIN
test.skip(process.env.SALES_SANDBOX!=='1','Only isolated QA records and synthetic audio')
test.use({permissions:['microphone'],launchOptions:{args:[
  '--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream',
  '--use-file-for-fake-audio-capture='+resolve('../docs/qa/voice21-synthetic.wav'),
  ...(pin?['--ignore-certificate-errors-spki-list='+pin]:[]),
]}})

async function room(page:Page,prefix='/en'){
  const token=await page.evaluate(()=>localStorage.getItem('damghan-access'))
  const response=await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'Voice playback QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
  expect(response.status).toBe(200)
  const row=await response.json()
  return prefix+'/negotiations/wholesale/'+row.id
}
async function instrument(page:Page,relay:boolean){
  await page.addInitScript(forceRelay=>{
    const Peer=window.RTCPeerConnection,Socket=window.WebSocket
    ;(window as any).__qaPeers=[];(window as any).__qaVoiceSockets=[]
    window.RTCPeerConnection=new Proxy(Peer,{construct(target,args){
      if(forceRelay)args[0]={...args[0],iceTransportPolicy:'relay'}
      const peer=Reflect.construct(target,args)
      if(forceRelay){const configure=peer.setConfiguration.bind(peer);peer.setConfiguration=(config:RTCConfiguration)=>configure({...config,iceTransportPolicy:'relay'})}
      ;(window as any).__qaPeers.push(peer);return peer
    }})
    window.WebSocket=new Proxy(Socket,{construct(target,args){const socket=Reflect.construct(target,args);if(String(args[0]).includes('/livekit/rtc'))(window as any).__qaVoiceSockets.push(socket);return socket}})
  },relay)
}
async function playable(page:Page){
  const play=page.getByRole('button',{name:'Enable audio playback',exact:true})
  if(await play.isVisible())await play.click()
  await expect.poll(()=>page.getByTestId('remote-voice-audio').evaluateAll(nodes=>nodes.some(node=>{
    const audio=node as HTMLAudioElement
    return !audio.paused&&!audio.muted&&audio.volume>0&&audio.readyState>=2&&audio.currentTime>0
  })),{timeout:30000}).toBe(true)
  await page.evaluate(()=>{
    const audio=document.querySelector('[data-testid="remote-voice-audio"]') as HTMLAudioElement
    const context=new AudioContext(),analyser=context.createAnalyser()
    const source=context.createMediaStreamSource(audio.srcObject as MediaStream)
    const gain=context.createGain();gain.gain.value=0
    source.connect(analyser);analyser.connect(gain);gain.connect(context.destination)
    ;(window as any).__qaOutput={context,analyser};void context.resume()
  })
  await expect.poll(()=>page.evaluate(()=>{
    const {analyser}=(window as any).__qaOutput
    const samples=new Float32Array(analyser.fftSize);analyser.getFloatTimeDomainData(samples)
    return samples.reduce((sum,value)=>sum+value*value,0)/samples.length
  }),{timeout:30000}).toBeGreaterThan(0.000001)
}

for(const relay of [false,true])test(`duplex playback over ${relay?'forced TURN relay':'LAN ICE'} with two authenticated roles`,async({page,browser,baseURL},info)=>{
  test.setTimeout(150000)
  const adminContext=await browser.newContext({baseURL,permissions:['microphone']})
  const admin=await adminContext.newPage()
  try{
    await instrument(page,relay);await instrument(admin,relay)
    await signInCustomer(page)
    const path=await room(page)
    await signInCustomer(admin,'admin@damghan.com','AdminPass123!')
    await page.goto(path);await admin.goto(path)
    expect(await page.evaluate(()=>window.isSecureContext)).toBe(true)
    await page.getByRole('button',{name:'Join voice call',exact:true}).click()
    await admin.getByRole('button',{name:'Join voice call',exact:true}).click()
    for(const target of [page,admin]){
      await expect(target.getByText('Both parties connected',{exact:true})).toBeVisible({timeout:45000})
      await expect(target.getByTestId('voice-participant')).toHaveCount(2)
      await expect(target.getByTestId('voice-participant').filter({hasText:'You'})).toHaveAttribute('data-muted','false')
      await playable(target)
      if(relay){
        const diagnostic=await target.evaluate(async()=>Promise.all((window as any).__qaPeers.map(async(peer:RTCPeerConnection)=>({
          policy:peer.getConfiguration().iceTransportPolicy,state:peer.connectionState,
          servers:peer.getConfiguration().iceServers?.map(server=>server.urls),
          stats:[...(await peer.getStats()).values()].filter(stat=>['transport','candidate-pair','local-candidate','remote-candidate'].includes(stat.type)).map(stat=>({type:stat.type,id:stat.id,state:stat.state,nominated:stat.nominated,selected:stat.selectedCandidatePairId,local:stat.localCandidateId,remote:stat.remoteCandidateId,candidateType:stat.candidateType,address:stat.address,port:stat.port,protocol:stat.protocol,relayProtocol:stat.relayProtocol,url:stat.url,relatedAddress:stat.relatedAddress,relatedPort:stat.relatedPort})),
        }))))
        await info.attach(target===page?'buyer-ice.json':'seller-ice.json',{body:JSON.stringify(diagnostic,null,2),contentType:'application/json'})
        await writeFile(info.outputPath(target===page?'buyer-ice.json':'seller-ice.json'),JSON.stringify(diagnostic,null,2))
        await expect.poll(()=>target.evaluate(async()=>{
        for(const peer of (window as any).__qaPeers){
          const stats=await peer.getStats()
          const selected=new Set([...stats.values()].filter(stat=>stat.type==='transport').map(stat=>stat.selectedCandidatePairId))
          for(const stat of stats.values()){
            if(stat.type!=='candidate-pair'||stat.state!=='succeeded'||(!stat.nominated&&!selected.has(stat.id)))continue
            const local=stats.get(stat.localCandidateId)
            // Docker Desktop can expose a peer-reflexive alias of a TURN
            // allocation. Prove its relay transport and exact parent allocation.
            const mappedRelay=local?.candidateType==='prflx'&&local.relayProtocol==='udp'&&String(local.url).startsWith('turn:')&&[...stats.values()].some(candidate=>candidate.type==='local-candidate'&&candidate.candidateType==='relay'&&candidate.address===local.relatedAddress&&candidate.port===local.relatedPort&&candidate.url===local.url)
            if(peer.getConfiguration().iceTransportPolicy==='relay'&&(local?.candidateType==='relay'||mappedRelay))return true
          }
        }
        return false
        }),{timeout:15000}).toBe(true)
      }
    }
    await page.getByRole('button',{name:'Mute microphone',exact:true}).click()
    await expect(admin.getByTestId('voice-participant').filter({hasText:'Buyer'})).toHaveAttribute('data-muted','true')
    await page.getByRole('button',{name:'Unmute microphone',exact:true}).click()
    await expect(admin.getByTestId('voice-participant').filter({hasText:'Buyer'})).toHaveAttribute('data-muted','false')
    if(!relay){
      await page.evaluate(()=>{for(const socket of (window as any).__qaVoiceSockets)if(socket.readyState===WebSocket.OPEN)socket.close()})
      await expect(page.getByTestId('voice-room')).toHaveAttribute('data-voice-state','connected',{timeout:45000})
      await expect(page.getByText('Both parties connected',{exact:true})).toBeVisible()
      await expect(page.getByTestId('remote-voice-audio')).toHaveCount(1)
      await expect.poll(()=>page.getByTestId('remote-voice-audio').evaluate((node:HTMLAudioElement)=>!node.paused&&node.currentTime>0)).toBe(true)
    }
    await page.screenshot({path:info.outputPath(relay?'voice-relay.png':'voice-duplex.png'),fullPage:true})
    await page.getByRole('button',{name:'Leave call',exact:true}).click()
    await expect(page.getByTestId('remote-voice-audio')).toHaveCount(0)
    await expect(admin.getByTestId('voice-participant')).toHaveCount(1)
  }finally{await adminContext.close()}
})

for(const failure of ['NotAllowedError','NotFoundError','NotReadableError'])test('actionable microphone error '+failure,async({page})=>{
  await page.addInitScript(name=>{navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('Synthetic device failure',name)}},failure)
  await signInCustomer(page);await page.goto(await room(page))
  await page.getByRole('button',{name:'Join voice call',exact:true}).click()
  await expect(page.locator('[data-voice-error]')).toHaveAttribute('data-voice-error',failure==='NotAllowedError'?'permission':failure==='NotFoundError'?'noDevice':'deviceBusy')
  await expect(page.getByTestId('voice-room')).toHaveAttribute('data-voice-state','idle')
  await expect(page.getByRole('button',{name:'Join voice call',exact:true})).toBeEnabled()
})

test('autoplay refusal offers an explicit playback recovery action',async({page,browser,baseURL})=>{
  test.setTimeout(90000)
  const context=await browser.newContext({baseURL,permissions:['microphone']})
  const admin=await context.newPage()
  try{
    await page.addInitScript(()=>{
      const play=HTMLMediaElement.prototype.play
      ;(window as any).__qaAllowAudio=false
      HTMLMediaElement.prototype.play=function(){return (window as any).__qaAllowAudio?play.call(this):Promise.reject(new DOMException('Synthetic autoplay refusal','NotAllowedError'))}
    })
    await signInCustomer(page);const path=await room(page)
    await signInCustomer(admin,'admin@damghan.com','AdminPass123!')
    await page.goto(path);await admin.goto(path)
    await page.getByRole('button',{name:'Join voice call',exact:true}).click()
    await admin.getByRole('button',{name:'Join voice call',exact:true}).click()
    const enable=page.getByRole('button',{name:'Enable audio playback',exact:true})
    await expect(enable).toBeVisible({timeout:30000})
    await page.evaluate(()=>{(window as any).__qaAllowAudio=true})
    await enable.click()
    await expect(enable).toHaveCount(0)
    await expect.poll(()=>page.getByTestId('remote-voice-audio').evaluate((audio:HTMLAudioElement)=>!audio.paused&&audio.currentTime>0)).toBe(true)
  }finally{await context.close()}
})

for(const locale of ['fa','en','ar','tr'])for(const mode of ['light','dark'])test(`voice interface ${locale} ${mode} with permission guidance`,async({page},info)=>{
  const errors:string[]=[]
  page.on('pageerror',error=>errors.push(error.message))
  await page.addInitScript(theme=>{localStorage.setItem('damghan-theme',theme);navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('Synthetic refusal','NotAllowedError')}},mode)
  await page.setViewportSize({width:mode==='light'?390:1024,height:900})
  await signInCustomer(page)
  await page.goto(await room(page,locale==='fa'?'':'/'+locale))
  const voice=page.getByTestId('voice-room')
  await voice.locator('button.btn-primary').click()
  await expect(voice.locator('[data-voice-error]')).toHaveAttribute('data-voice-error','permission')
  await expect(voice.getByTestId('voice-device')).toBeVisible()
  expect(await voice.innerText()).not.toMatch(/voice\.(state|errors|device|help)/)
  expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(2)
  await voice.screenshot({path:info.outputPath(`voice-${locale}-${mode}.png`)})
  expect(errors).toEqual([])
})
