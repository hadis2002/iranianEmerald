# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: voice-playback.spec.ts >> duplex playback over forced TURN relay with two authenticated roles
- Location: tests\e2e\voice-playback.spec.ts:57:33

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: true
Received: false

Call Log:
- Timeout 15000ms exceeded while waiting on the predicate
```

# Page snapshot

```yaml
- generic [ref=f2e3]:
  - link "Skip to content" [ref=f2e4] [cursor=pointer]:
    - /url: "#main"
  - banner [ref=f2e5]:
    - generic [ref=f2e6]:
      - link "Negin Sabz Iran" [ref=f2e7] [cursor=pointer]:
        - /url: /en
      - navigation "Main" [ref=f2e9]:
        - link "Baklava" [ref=f2e10] [cursor=pointer]:
          - /url: /en/product
        - link "Wholesale" [ref=f2e11] [cursor=pointer]:
          - /url: /en/wholesale
        - link "Export" [ref=f2e12] [cursor=pointer]:
          - /url: /en/export
        - link "Journal" [ref=f2e13] [cursor=pointer]:
          - /url: /en/articles
        - link "About" [ref=f2e14] [cursor=pointer]:
          - /url: /en/about
      - generic [ref=f2e15]:
        - button "Appearance" [ref=f2e17] [cursor=pointer]
        - link "Cart" [ref=f2e21] [cursor=pointer]:
          - /url: /en/cart
        - button "Notifications" [ref=f2e26] [cursor=pointer]:
          - generic [ref=f2e29]: 9+
        - button "L Leila Karimi" [ref=f2e31] [cursor=pointer]:
          - generic [ref=f2e32]: L
          - generic [ref=f2e33]: Leila Karimi
  - main [ref=f2e36]:
    - main [ref=f2e37]:
      - generic [ref=f2e38]:
        - paragraph [ref=f2e39]: Negin Sabz Iran · WS-261222-195097
        - heading "Your private trade room" [level=1] [ref=f2e40]
        - paragraph [ref=f2e41]: Shape the details together. Every proposal keeps its own history.
      - generic [ref=f2e42]:
        - status [ref=f2e43]: ● Live updates connected
        - link "My orders" [ref=f2e44] [cursor=pointer]:
          - /url: /en/orders
      - generic [ref=f2e45]:
        - region [ref=f2e46]:
          - generic [ref=f2e47]:
            - generic [ref=f2e48]:
              - heading "Private voice call" [level=2] [ref=f2e49]
              - paragraph [ref=f2e50]: Audio is not recorded. Joining requests microphone access; you can leave at any time.
            - status [ref=f2e51]: Voice connected
          - status [ref=f2e52]: Both parties connected
          - generic [ref=f2e53]:
            - article [ref=f2e54]:
              - generic [ref=f2e55]:
                - strong [ref=f2e56]: Buyer (You)
                - generic [ref=f2e57]: Speaking
            - article [ref=f2e60]:
              - generic [ref=f2e61]:
                - strong [ref=f2e62]: Seller
                - generic [ref=f2e63]: Speaking
          - generic [ref=f2e66]:
            - text: Microphone
            - combobox "Microphone" [ref=f2e67]:
              - option "Browser default microphone"
              - option "Fake Default Audio Input" [selected]
              - option "Fake Audio Input 1"
              - option "Fake Audio Input 2"
          - generic [ref=f2e68]:
            - button "Mute microphone" [ref=f2e69] [cursor=pointer]
            - button "Leave call" [ref=f2e70] [cursor=pointer]
          - group [ref=f2e71]:
            - generic "Microphone and connection help" [ref=f2e72] [cursor=pointer]
        - paragraph [ref=f2e73]:
          - generic [ref=f2e74]: ● Buyer · Online recently
          - generic [ref=f2e75]: ● Seller · Online recently
        - region [ref=f2e76]:
          - heading "Conversation" [level=2] [ref=f2e78]
          - log [ref=f2e79]
          - generic [ref=f2e80]:
            - generic [ref=f2e81]:
              - text: Write a message
              - textbox "Write a message" [ref=f2e82]
            - generic [ref=f2e83]:
              - generic [ref=f2e84]:
                - text: Original language
                - combobox "Original language" [ref=f2e85]:
                  - option "Automatic / original" [selected]
                  - option "FA"
                  - option "EN"
                  - option "AR"
                  - option "TR"
              - button "Send message" [disabled] [ref=f2e86]
            - group [ref=f2e87]:
              - generic "Attach PDF or image · Suggest a meeting" [ref=f2e88] [cursor=pointer]
        - region [ref=f2e89]:
          - generic [ref=f2e90]:
            - heading "Formal proposals" [level=2] [ref=f2e91]
            - button "New proposal" [ref=f2e92] [cursor=pointer]
          - paragraph [ref=f2e93]: Start with a proposal. A message alone never creates an agreement.
      - region [ref=f2e94]:
        - generic [ref=f2e95]:
          - heading "Local language assistant" [level=2] [ref=f2e96]
          - paragraph [ref=f2e97]: AI output is a draft. It never approves an agreement or replaces review by both parties.
        - group [ref=f2e98]:
          - generic "I consent to processing the selected text and audio on the store’s own servers." [ref=f2e99] [cursor=pointer]
        - paragraph [ref=f2e100]:
          - text: Buyer ☐ · Seller ☐
          - generic [ref=f2e101]: Waiting for consent from both parties
        - status
      - paragraph [ref=f2e103]: Only you and authorised store staff can access this room. Messages and proposals are retained with the trade record. Contact support for privacy and retention requests.
  - contentinfo [ref=f2e104]:
    - generic [ref=f2e106]:
      - generic [ref=f2e107]:
        - link "Negin Sabz Iran" [ref=f2e108] [cursor=pointer]:
          - /url: /en
        - paragraph [ref=f2e110]: A Taste of Authentic Iran
        - paragraph [ref=f2e111]: Damghan baklava with pistachio and almond — for the table, gifting, and the world.
      - navigation "Explore" [ref=f2e112]:
        - paragraph [ref=f2e113]: Explore
        - list [ref=f2e114]:
          - listitem [ref=f2e115]:
            - link "Home" [ref=f2e116] [cursor=pointer]:
              - /url: /en
          - listitem [ref=f2e117]:
            - link "Sales terms and customer rights" [ref=f2e118] [cursor=pointer]:
              - /url: /en/terms
          - listitem [ref=f2e119]:
            - link "About" [ref=f2e120] [cursor=pointer]:
              - /url: /en/about
          - listitem [ref=f2e121]:
            - link "Journal" [ref=f2e122] [cursor=pointer]:
              - /url: /en/articles
          - listitem [ref=f2e123]:
            - link "Contact" [ref=f2e124] [cursor=pointer]:
              - /url: /en/contact
          - listitem [ref=f2e125]:
            - link "Support" [ref=f2e126] [cursor=pointer]:
              - /url: /en/support
      - navigation "Shop" [ref=f2e127]:
        - paragraph [ref=f2e128]: Shop
        - list [ref=f2e129]:
          - listitem [ref=f2e130]:
            - link "Baklava" [ref=f2e131] [cursor=pointer]:
              - /url: /en/product
          - listitem [ref=f2e132]:
            - link "Cart" [ref=f2e133] [cursor=pointer]:
              - /url: /en/cart
          - listitem [ref=f2e134]:
            - link "Track order" [ref=f2e135] [cursor=pointer]:
              - /url: /en/track-order
      - navigation "Services" [ref=f2e136]:
        - paragraph [ref=f2e137]: Services
        - list [ref=f2e138]:
          - listitem [ref=f2e139]:
            - link "Wholesale" [ref=f2e140] [cursor=pointer]:
              - /url: /en/wholesale
          - listitem [ref=f2e141]:
            - link "Export" [ref=f2e142] [cursor=pointer]:
              - /url: /en/export
      - navigation "Your account" [ref=f2e143]:
        - paragraph [ref=f2e144]: Your account
        - list [ref=f2e145]:
          - listitem [ref=f2e146]:
            - link "My orders" [ref=f2e147] [cursor=pointer]:
              - /url: /en/orders
          - listitem [ref=f2e148]:
            - link "Account" [ref=f2e149] [cursor=pointer]:
              - /url: /en/account
          - listitem [ref=f2e150]:
            - link "Tickets" [ref=f2e151] [cursor=pointer]:
              - /url: /en/tickets
    - generic [ref=f2e153]:
      - paragraph [ref=f2e154]:
        - generic [ref=f2e155]: © 2026
        - generic [ref=f2e156]: Negin Sabz Iran. All rights reserved.
      - link "IP Geolocation by DB-IP" [ref=f2e157] [cursor=pointer]:
        - /url: https://db-ip.com
  - button "Quick access" [ref=f2e159] [cursor=pointer]
```

# Test source

```ts
  1   | import {test,expect,type Page} from '@playwright/test'
  2   | import {resolve} from 'node:path'
  3   | import {writeFile} from 'node:fs/promises'
  4   | import {signInCustomer} from './helpers/auth'
  5   | 
  6   | const api=process.env.NUXT_PUBLIC_API_BASE||'http://localhost:18021'
  7   | const pin=process.env.PLAYWRIGHT_LOCAL_CERT_PIN
  8   | test.skip(process.env.SALES_SANDBOX!=='1','Only isolated QA records and synthetic audio')
  9   | test.use({permissions:['microphone'],launchOptions:{args:[
  10  |   '--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream',
  11  |   '--use-file-for-fake-audio-capture='+resolve('../docs/qa/voice21-synthetic.wav'),
  12  |   ...(pin?['--ignore-certificate-errors-spki-list='+pin]:[]),
  13  | ]}})
  14  | 
  15  | async function room(page:Page,prefix='/en'){
  16  |   const token=await page.evaluate(()=>localStorage.getItem('damghan-access'))
  17  |   const response=await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'Voice playback QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
  18  |   expect(response.status).toBe(200)
  19  |   const row=await response.json()
  20  |   return prefix+'/negotiations/wholesale/'+row.id
  21  | }
  22  | async function instrument(page:Page,relay:boolean){
  23  |   await page.addInitScript(forceRelay=>{
  24  |     const Peer=window.RTCPeerConnection,Socket=window.WebSocket
  25  |     ;(window as any).__qaPeers=[];(window as any).__qaVoiceSockets=[]
  26  |     window.RTCPeerConnection=new Proxy(Peer,{construct(target,args){
  27  |       if(forceRelay)args[0]={...args[0],iceTransportPolicy:'relay'}
  28  |       const peer=Reflect.construct(target,args)
  29  |       if(forceRelay){const configure=peer.setConfiguration.bind(peer);peer.setConfiguration=(config:RTCConfiguration)=>configure({...config,iceTransportPolicy:'relay'})}
  30  |       ;(window as any).__qaPeers.push(peer);return peer
  31  |     }})
  32  |     window.WebSocket=new Proxy(Socket,{construct(target,args){const socket=Reflect.construct(target,args);if(String(args[0]).includes('/livekit/rtc'))(window as any).__qaVoiceSockets.push(socket);return socket}})
  33  |   },relay)
  34  | }
  35  | async function playable(page:Page){
  36  |   const play=page.getByRole('button',{name:'Enable audio playback',exact:true})
  37  |   if(await play.isVisible())await play.click()
  38  |   await expect.poll(()=>page.getByTestId('remote-voice-audio').evaluateAll(nodes=>nodes.some(node=>{
  39  |     const audio=node as HTMLAudioElement
  40  |     return !audio.paused&&!audio.muted&&audio.volume>0&&audio.readyState>=2&&audio.currentTime>0
  41  |   })),{timeout:30000}).toBe(true)
  42  |   await page.evaluate(()=>{
  43  |     const audio=document.querySelector('[data-testid="remote-voice-audio"]') as HTMLAudioElement
  44  |     const context=new AudioContext(),analyser=context.createAnalyser()
  45  |     const source=context.createMediaStreamSource(audio.srcObject as MediaStream)
  46  |     const gain=context.createGain();gain.gain.value=0
  47  |     source.connect(analyser);analyser.connect(gain);gain.connect(context.destination)
  48  |     ;(window as any).__qaOutput={context,analyser};void context.resume()
  49  |   })
  50  |   await expect.poll(()=>page.evaluate(()=>{
  51  |     const {analyser}=(window as any).__qaOutput
  52  |     const samples=new Float32Array(analyser.fftSize);analyser.getFloatTimeDomainData(samples)
  53  |     return samples.reduce((sum,value)=>sum+value*value,0)/samples.length
  54  |   }),{timeout:30000}).toBeGreaterThan(0.000001)
  55  | }
  56  | 
  57  | for(const relay of [false,true])test(`duplex playback over ${relay?'forced TURN relay':'LAN ICE'} with two authenticated roles`,async({page,browser,baseURL},info)=>{
  58  |   test.setTimeout(150000)
  59  |   const adminContext=await browser.newContext({baseURL,permissions:['microphone']})
  60  |   const admin=await adminContext.newPage()
  61  |   try{
  62  |     await instrument(page,relay);await instrument(admin,relay)
  63  |     await signInCustomer(page)
  64  |     const path=await room(page)
  65  |     await signInCustomer(admin,'admin@damghan.com','AdminPass123!')
  66  |     await page.goto(path);await admin.goto(path)
  67  |     expect(await page.evaluate(()=>window.isSecureContext)).toBe(true)
  68  |     await page.getByRole('button',{name:'Join voice call',exact:true}).click()
  69  |     await admin.getByRole('button',{name:'Join voice call',exact:true}).click()
  70  |     for(const target of [page,admin]){
  71  |       await expect(target.getByText('Both parties connected',{exact:true})).toBeVisible({timeout:45000})
  72  |       await expect(target.getByTestId('voice-participant')).toHaveCount(2)
  73  |       await expect(target.getByTestId('voice-participant').filter({hasText:'You'})).toHaveAttribute('data-muted','false')
  74  |       await playable(target)
  75  |       if(relay){
  76  |         const diagnostic=await target.evaluate(async()=>Promise.all((window as any).__qaPeers.map(async(peer:RTCPeerConnection)=>({
  77  |           policy:peer.getConfiguration().iceTransportPolicy,state:peer.connectionState,
  78  |           servers:peer.getConfiguration().iceServers?.map(server=>server.urls),
  79  |           stats:[...(await peer.getStats()).values()].filter(stat=>['transport','candidate-pair','local-candidate','remote-candidate'].includes(stat.type)).map(stat=>({type:stat.type,id:stat.id,state:stat.state,nominated:stat.nominated,selected:stat.selectedCandidatePairId,local:stat.localCandidateId,remote:stat.remoteCandidateId,candidateType:stat.candidateType,address:stat.address,port:stat.port,protocol:stat.protocol})),
  80  |         }))))
  81  |         await info.attach(target===page?'buyer-ice.json':'seller-ice.json',{body:JSON.stringify(diagnostic,null,2),contentType:'application/json'})
  82  |         await writeFile(info.outputPath(target===page?'buyer-ice.json':'seller-ice.json'),JSON.stringify(diagnostic,null,2))
  83  |         await expect.poll(()=>target.evaluate(async()=>{
  84  |         for(const peer of (window as any).__qaPeers){
  85  |           const stats=await peer.getStats()
  86  |           const selected=new Set([...stats.values()].filter(stat=>stat.type==='transport').map(stat=>stat.selectedCandidatePairId))
  87  |           for(const stat of stats.values())if(stat.type==='candidate-pair'&&stat.state==='succeeded'&&(stat.nominated||selected.has(stat.id))&&stats.get(stat.localCandidateId)?.candidateType==='relay')return true
  88  |         }
  89  |         return false
> 90  |         }),{timeout:15000}).toBe(true)
      |                             ^ Error: expect(received).toBe(expected) // Object.is equality
  91  |       }
  92  |     }
  93  |     await page.getByRole('button',{name:'Mute microphone',exact:true}).click()
  94  |     await expect(admin.getByTestId('voice-participant').filter({hasText:'Buyer'})).toHaveAttribute('data-muted','true')
  95  |     await page.getByRole('button',{name:'Unmute microphone',exact:true}).click()
  96  |     await expect(admin.getByTestId('voice-participant').filter({hasText:'Buyer'})).toHaveAttribute('data-muted','false')
  97  |     if(!relay){
  98  |       await page.evaluate(()=>{for(const socket of (window as any).__qaVoiceSockets)if(socket.readyState===WebSocket.OPEN)socket.close()})
  99  |       await expect(page.getByTestId('voice-room')).toHaveAttribute('data-voice-state','connected',{timeout:45000})
  100 |       await expect(page.getByText('Both parties connected',{exact:true})).toBeVisible()
  101 |       await expect(page.getByTestId('remote-voice-audio')).toHaveCount(1)
  102 |       await expect.poll(()=>page.getByTestId('remote-voice-audio').evaluate((node:HTMLAudioElement)=>!node.paused&&node.currentTime>0)).toBe(true)
  103 |     }
  104 |     await page.screenshot({path:info.outputPath(relay?'voice-relay.png':'voice-duplex.png'),fullPage:true})
  105 |     await page.getByRole('button',{name:'Leave call',exact:true}).click()
  106 |     await expect(page.getByTestId('remote-voice-audio')).toHaveCount(0)
  107 |     await expect(admin.getByTestId('voice-participant')).toHaveCount(1)
  108 |   }finally{await adminContext.close()}
  109 | })
  110 | 
  111 | for(const failure of ['NotAllowedError','NotFoundError','NotReadableError'])test('actionable microphone error '+failure,async({page})=>{
  112 |   await page.addInitScript(name=>{navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('Synthetic device failure',name)}},failure)
  113 |   await signInCustomer(page);await page.goto(await room(page))
  114 |   await page.getByRole('button',{name:'Join voice call',exact:true}).click()
  115 |   await expect(page.locator('[data-voice-error]')).toHaveAttribute('data-voice-error',failure==='NotAllowedError'?'permission':failure==='NotFoundError'?'noDevice':'deviceBusy')
  116 |   await expect(page.getByTestId('voice-room')).toHaveAttribute('data-voice-state','idle')
  117 |   await expect(page.getByRole('button',{name:'Join voice call',exact:true})).toBeEnabled()
  118 | })
  119 | 
  120 | test('autoplay refusal offers an explicit playback recovery action',async({page,browser,baseURL})=>{
  121 |   test.setTimeout(90000)
  122 |   const context=await browser.newContext({baseURL,permissions:['microphone']})
  123 |   const admin=await context.newPage()
  124 |   try{
  125 |     await page.addInitScript(()=>{
  126 |       const play=HTMLMediaElement.prototype.play
  127 |       ;(window as any).__qaAllowAudio=false
  128 |       HTMLMediaElement.prototype.play=function(){return (window as any).__qaAllowAudio?play.call(this):Promise.reject(new DOMException('Synthetic autoplay refusal','NotAllowedError'))}
  129 |     })
  130 |     await signInCustomer(page);const path=await room(page)
  131 |     await signInCustomer(admin,'admin@damghan.com','AdminPass123!')
  132 |     await page.goto(path);await admin.goto(path)
  133 |     await page.getByRole('button',{name:'Join voice call',exact:true}).click()
  134 |     await admin.getByRole('button',{name:'Join voice call',exact:true}).click()
  135 |     const enable=page.getByRole('button',{name:'Enable audio playback',exact:true})
  136 |     await expect(enable).toBeVisible({timeout:30000})
  137 |     await page.evaluate(()=>{(window as any).__qaAllowAudio=true})
  138 |     await enable.click()
  139 |     await expect(enable).toHaveCount(0)
  140 |     await expect.poll(()=>page.getByTestId('remote-voice-audio').evaluate((audio:HTMLAudioElement)=>!audio.paused&&audio.currentTime>0)).toBe(true)
  141 |   }finally{await context.close()}
  142 | })
  143 | 
  144 | for(const locale of ['fa','en','ar','tr'])for(const mode of ['light','dark'])test(`voice interface ${locale} ${mode} with permission guidance`,async({page},info)=>{
  145 |   const errors:string[]=[]
  146 |   page.on('pageerror',error=>errors.push(error.message))
  147 |   await page.addInitScript(theme=>{localStorage.setItem('damghan-theme',theme);navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('Synthetic refusal','NotAllowedError')}},mode)
  148 |   await page.setViewportSize({width:mode==='light'?390:1024,height:900})
  149 |   await signInCustomer(page)
  150 |   await page.goto(await room(page,locale==='fa'?'':'/'+locale))
  151 |   const voice=page.getByTestId('voice-room')
  152 |   await voice.locator('button.btn-primary').click()
  153 |   await expect(voice.locator('[data-voice-error]')).toHaveAttribute('data-voice-error','permission')
  154 |   await expect(voice.getByTestId('voice-device')).toBeVisible()
  155 |   expect(await voice.innerText()).not.toMatch(/voice\.(state|errors|device|help)/)
  156 |   expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(2)
  157 |   await voice.screenshot({path:info.outputPath(`voice-${locale}-${mode}.png`)})
  158 |   expect(errors).toEqual([])
  159 | })
  160 | 
```