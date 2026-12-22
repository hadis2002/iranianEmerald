# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: voice-playback.spec.ts >> duplex playback over forced TURN relay with two authenticated roles
- Location: tests\e2e\voice-playback.spec.ts:54:33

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
        - paragraph [ref=f2e39]: Negin Sabz Iran · WS-261222-842671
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
          - status [ref=f2e52]: Waiting for the other party
          - article [ref=f2e54]:
            - generic [ref=f2e55]:
              - strong [ref=f2e56]: Buyer (You)
              - generic [ref=f2e57]: Listening
          - generic [ref=f2e59]:
            - text: Microphone
            - combobox "Microphone" [ref=f2e60]:
              - option "Browser default microphone"
              - option "Fake Default Audio Input" [selected]
              - option "Fake Audio Input 1"
              - option "Fake Audio Input 2"
          - generic [ref=f2e61]:
            - button "Mute microphone" [ref=f2e62] [cursor=pointer]
            - button "Leave call" [ref=f2e63] [cursor=pointer]
          - group [ref=f2e64]:
            - generic "Microphone and connection help" [ref=f2e65] [cursor=pointer]
        - paragraph [ref=f2e66]:
          - generic [ref=f2e67]: ● Buyer · Online recently
          - generic [ref=f2e68]: ● Seller · Online recently
        - region [ref=f2e69]:
          - heading "Conversation" [level=2] [ref=f2e71]
          - log [ref=f2e72]
          - generic [ref=f2e73]:
            - generic [ref=f2e74]:
              - text: Write a message
              - textbox "Write a message" [ref=f2e75]
            - generic [ref=f2e76]:
              - generic [ref=f2e77]:
                - text: Original language
                - combobox "Original language" [ref=f2e78]:
                  - option "Automatic / original" [selected]
                  - option "FA"
                  - option "EN"
                  - option "AR"
                  - option "TR"
              - button "Send message" [disabled] [ref=f2e79]
            - group [ref=f2e80]:
              - generic "Attach PDF or image · Suggest a meeting" [ref=f2e81] [cursor=pointer]
        - region [ref=f2e82]:
          - generic [ref=f2e83]:
            - heading "Formal proposals" [level=2] [ref=f2e84]
            - button "New proposal" [ref=f2e85] [cursor=pointer]
          - paragraph [ref=f2e86]: Start with a proposal. A message alone never creates an agreement.
      - region [ref=f2e87]:
        - generic [ref=f2e88]:
          - heading "Local language assistant" [level=2] [ref=f2e89]
          - paragraph [ref=f2e90]: AI output is a draft. It never approves an agreement or replaces review by both parties.
        - group [ref=f2e91]:
          - generic "I consent to processing the selected text and audio on the store’s own servers." [ref=f2e92] [cursor=pointer]
        - paragraph [ref=f2e93]:
          - text: Buyer ☐ · Seller ☐
          - generic [ref=f2e94]: Waiting for consent from both parties
        - status
      - paragraph [ref=f2e96]: Only you and authorised store staff can access this room. Messages and proposals are retained with the trade record. Contact support for privacy and retention requests.
  - contentinfo [ref=f2e97]:
    - generic [ref=f2e99]:
      - generic [ref=f2e100]:
        - link "Negin Sabz Iran" [ref=f2e101] [cursor=pointer]:
          - /url: /en
        - paragraph [ref=f2e103]: A Taste of Authentic Iran
        - paragraph [ref=f2e104]: Damghan baklava with pistachio and almond — for the table, gifting, and the world.
      - navigation "Explore" [ref=f2e105]:
        - paragraph [ref=f2e106]: Explore
        - list [ref=f2e107]:
          - listitem [ref=f2e108]:
            - link "Home" [ref=f2e109] [cursor=pointer]:
              - /url: /en
          - listitem [ref=f2e110]:
            - link "Sales terms and customer rights" [ref=f2e111] [cursor=pointer]:
              - /url: /en/terms
          - listitem [ref=f2e112]:
            - link "About" [ref=f2e113] [cursor=pointer]:
              - /url: /en/about
          - listitem [ref=f2e114]:
            - link "Journal" [ref=f2e115] [cursor=pointer]:
              - /url: /en/articles
          - listitem [ref=f2e116]:
            - link "Contact" [ref=f2e117] [cursor=pointer]:
              - /url: /en/contact
          - listitem [ref=f2e118]:
            - link "Support" [ref=f2e119] [cursor=pointer]:
              - /url: /en/support
      - navigation "Shop" [ref=f2e120]:
        - paragraph [ref=f2e121]: Shop
        - list [ref=f2e122]:
          - listitem [ref=f2e123]:
            - link "Baklava" [ref=f2e124] [cursor=pointer]:
              - /url: /en/product
          - listitem [ref=f2e125]:
            - link "Cart" [ref=f2e126] [cursor=pointer]:
              - /url: /en/cart
          - listitem [ref=f2e127]:
            - link "Track order" [ref=f2e128] [cursor=pointer]:
              - /url: /en/track-order
      - navigation "Services" [ref=f2e129]:
        - paragraph [ref=f2e130]: Services
        - list [ref=f2e131]:
          - listitem [ref=f2e132]:
            - link "Wholesale" [ref=f2e133] [cursor=pointer]:
              - /url: /en/wholesale
          - listitem [ref=f2e134]:
            - link "Export" [ref=f2e135] [cursor=pointer]:
              - /url: /en/export
      - navigation "Your account" [ref=f2e136]:
        - paragraph [ref=f2e137]: Your account
        - list [ref=f2e138]:
          - listitem [ref=f2e139]:
            - link "My orders" [ref=f2e140] [cursor=pointer]:
              - /url: /en/orders
          - listitem [ref=f2e141]:
            - link "Account" [ref=f2e142] [cursor=pointer]:
              - /url: /en/account
          - listitem [ref=f2e143]:
            - link "Tickets" [ref=f2e144] [cursor=pointer]:
              - /url: /en/tickets
    - generic [ref=f2e146]:
      - paragraph [ref=f2e147]:
        - generic [ref=f2e148]: © 2026
        - generic [ref=f2e149]: Negin Sabz Iran. All rights reserved.
      - link "IP Geolocation by DB-IP" [ref=f2e150] [cursor=pointer]:
        - /url: https://db-ip.com
  - button "Quick access" [ref=f2e152] [cursor=pointer]
```

# Test source

```ts
  1   | import {test,expect,type Page} from '@playwright/test'
  2   | import {resolve} from 'node:path'
  3   | import {signInCustomer} from './helpers/auth'
  4   | 
  5   | const api=process.env.NUXT_PUBLIC_API_BASE||'http://localhost:18021'
  6   | const pin=process.env.PLAYWRIGHT_LOCAL_CERT_PIN
  7   | test.skip(process.env.SALES_SANDBOX!=='1','Only isolated QA records and synthetic audio')
  8   | test.use({permissions:['microphone'],launchOptions:{args:[
  9   |   '--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream',
  10  |   '--use-file-for-fake-audio-capture='+resolve('../docs/qa/voice21-synthetic.wav'),
  11  |   ...(pin?['--ignore-certificate-errors-spki-list='+pin]:[]),
  12  | ]}})
  13  | 
  14  | async function room(page:Page,prefix='/en'){
  15  |   const token=await page.evaluate(()=>localStorage.getItem('damghan-access'))
  16  |   const response=await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'Voice playback QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
  17  |   expect(response.status).toBe(200)
  18  |   const row=await response.json()
  19  |   return prefix+'/negotiations/wholesale/'+row.id
  20  | }
  21  | async function instrument(page:Page,relay:boolean){
  22  |   await page.addInitScript(forceRelay=>{
  23  |     const Peer=window.RTCPeerConnection,Socket=window.WebSocket
  24  |     ;(window as any).__qaPeers=[];(window as any).__qaVoiceSockets=[]
  25  |     window.RTCPeerConnection=new Proxy(Peer,{construct(target,args){
  26  |       if(forceRelay)args[0]={...args[0],iceTransportPolicy:'relay'}
  27  |       const peer=Reflect.construct(target,args);(window as any).__qaPeers.push(peer);return peer
  28  |     }})
  29  |     window.WebSocket=new Proxy(Socket,{construct(target,args){const socket=Reflect.construct(target,args);if(String(args[0]).includes('/livekit/rtc'))(window as any).__qaVoiceSockets.push(socket);return socket}})
  30  |   },relay)
  31  | }
  32  | async function playable(page:Page){
  33  |   const play=page.getByRole('button',{name:'Enable audio playback',exact:true})
  34  |   if(await play.isVisible())await play.click()
  35  |   await expect.poll(()=>page.getByTestId('remote-voice-audio').evaluateAll(nodes=>nodes.some(node=>{
  36  |     const audio=node as HTMLAudioElement
  37  |     return !audio.paused&&!audio.muted&&audio.volume>0&&audio.readyState>=2&&audio.currentTime>0
  38  |   })),{timeout:30000}).toBe(true)
  39  |   await page.evaluate(()=>{
  40  |     const audio=document.querySelector('[data-testid="remote-voice-audio"]') as HTMLAudioElement
  41  |     const context=new AudioContext(),analyser=context.createAnalyser()
  42  |     const source=context.createMediaStreamSource(audio.srcObject as MediaStream)
  43  |     const gain=context.createGain();gain.gain.value=0
  44  |     source.connect(analyser);analyser.connect(gain);gain.connect(context.destination)
  45  |     ;(window as any).__qaOutput={context,analyser};void context.resume()
  46  |   })
  47  |   await expect.poll(()=>page.evaluate(()=>{
  48  |     const {analyser}=(window as any).__qaOutput
  49  |     const samples=new Float32Array(analyser.fftSize);analyser.getFloatTimeDomainData(samples)
  50  |     return samples.reduce((sum,value)=>sum+value*value,0)/samples.length
  51  |   }),{timeout:30000}).toBeGreaterThan(0.000001)
  52  | }
  53  | 
  54  | for(const relay of [false,true])test(`duplex playback over ${relay?'forced TURN relay':'LAN ICE'} with two authenticated roles`,async({page,browser,baseURL},info)=>{
  55  |   test.setTimeout(150000)
  56  |   const adminContext=await browser.newContext({baseURL,permissions:['microphone']})
  57  |   const admin=await adminContext.newPage()
  58  |   try{
  59  |     await instrument(page,relay);await instrument(admin,relay)
  60  |     await signInCustomer(page)
  61  |     const path=await room(page)
  62  |     await signInCustomer(admin,'admin@damghan.com','AdminPass123!')
  63  |     await page.goto(path);await admin.goto(path)
  64  |     expect(await page.evaluate(()=>window.isSecureContext)).toBe(true)
  65  |     await page.getByRole('button',{name:'Join voice call',exact:true}).click()
  66  |     await admin.getByRole('button',{name:'Join voice call',exact:true}).click()
  67  |     for(const target of [page,admin]){
  68  |       await expect(target.getByText('Both parties connected',{exact:true})).toBeVisible({timeout:45000})
  69  |       await expect(target.getByTestId('voice-participant')).toHaveCount(2)
  70  |       await expect(target.getByTestId('voice-participant').filter({hasText:'You'})).toHaveAttribute('data-muted','false')
  71  |       await playable(target)
  72  |       if(relay)await expect.poll(()=>target.evaluate(async()=>{
  73  |         for(const peer of (window as any).__qaPeers){
  74  |           const stats=await peer.getStats()
  75  |           for(const stat of stats.values())if(stat.type==='candidate-pair'&&stat.state==='succeeded'&&stat.nominated&&stats.get(stat.localCandidateId)?.candidateType==='relay')return true
  76  |         }
  77  |         return false
> 78  |       }),{timeout:15000}).toBe(true)
      |                           ^ Error: expect(received).toBe(expected) // Object.is equality
  79  |     }
  80  |     await page.getByRole('button',{name:'Mute microphone',exact:true}).click()
  81  |     await expect(admin.getByTestId('voice-participant').filter({hasText:'Buyer'})).toHaveAttribute('data-muted','true')
  82  |     await page.getByRole('button',{name:'Unmute microphone',exact:true}).click()
  83  |     await expect(admin.getByTestId('voice-participant').filter({hasText:'Buyer'})).toHaveAttribute('data-muted','false')
  84  |     if(!relay){
  85  |       await page.evaluate(()=>{for(const socket of (window as any).__qaVoiceSockets)if(socket.readyState===WebSocket.OPEN)socket.close()})
  86  |       await expect(page.getByTestId('voice-room')).toHaveAttribute('data-voice-state','connected',{timeout:45000})
  87  |       await expect(page.getByText('Both parties connected',{exact:true})).toBeVisible()
  88  |       await expect(page.getByTestId('remote-voice-audio')).toHaveCount(1)
  89  |       await expect.poll(()=>page.getByTestId('remote-voice-audio').evaluate((node:HTMLAudioElement)=>!node.paused&&node.currentTime>0)).toBe(true)
  90  |     }
  91  |     await page.screenshot({path:info.outputPath(relay?'voice-relay.png':'voice-duplex.png'),fullPage:true})
  92  |     await page.getByRole('button',{name:'Leave call',exact:true}).click()
  93  |     await expect(page.getByTestId('remote-voice-audio')).toHaveCount(0)
  94  |     await expect(admin.getByTestId('voice-participant')).toHaveCount(1)
  95  |   }finally{await adminContext.close()}
  96  | })
  97  | 
  98  | for(const failure of ['NotAllowedError','NotFoundError','NotReadableError'])test('actionable microphone error '+failure,async({page})=>{
  99  |   await page.addInitScript(name=>{navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('Synthetic device failure',name)}},failure)
  100 |   await signInCustomer(page);await page.goto(await room(page))
  101 |   await page.getByRole('button',{name:'Join voice call',exact:true}).click()
  102 |   await expect(page.locator('[data-voice-error]')).toHaveAttribute('data-voice-error',failure==='NotAllowedError'?'permission':failure==='NotFoundError'?'noDevice':'deviceBusy')
  103 |   await expect(page.getByTestId('voice-room')).toHaveAttribute('data-voice-state','idle')
  104 |   await expect(page.getByRole('button',{name:'Join voice call',exact:true})).toBeEnabled()
  105 | })
  106 | 
  107 | test('autoplay refusal offers an explicit playback recovery action',async({page,browser,baseURL})=>{
  108 |   test.setTimeout(90000)
  109 |   const context=await browser.newContext({baseURL,permissions:['microphone']})
  110 |   const admin=await context.newPage()
  111 |   try{
  112 |     await page.addInitScript(()=>{
  113 |       const play=HTMLMediaElement.prototype.play
  114 |       ;(window as any).__qaAllowAudio=false
  115 |       HTMLMediaElement.prototype.play=function(){return (window as any).__qaAllowAudio?play.call(this):Promise.reject(new DOMException('Synthetic autoplay refusal','NotAllowedError'))}
  116 |     })
  117 |     await signInCustomer(page);const path=await room(page)
  118 |     await signInCustomer(admin,'admin@damghan.com','AdminPass123!')
  119 |     await page.goto(path);await admin.goto(path)
  120 |     await page.getByRole('button',{name:'Join voice call',exact:true}).click()
  121 |     await admin.getByRole('button',{name:'Join voice call',exact:true}).click()
  122 |     const enable=page.getByRole('button',{name:'Enable audio playback',exact:true})
  123 |     await expect(enable).toBeVisible({timeout:30000})
  124 |     await page.evaluate(()=>{(window as any).__qaAllowAudio=true})
  125 |     await enable.click()
  126 |     await expect(enable).toHaveCount(0)
  127 |     await expect.poll(()=>page.getByTestId('remote-voice-audio').evaluate((audio:HTMLAudioElement)=>!audio.paused&&audio.currentTime>0)).toBe(true)
  128 |   }finally{await context.close()}
  129 | })
  130 | 
  131 | for(const locale of ['fa','en','ar','tr'])for(const mode of ['light','dark'])test(`voice interface ${locale} ${mode} with permission guidance`,async({page},info)=>{
  132 |   const errors:string[]=[]
  133 |   page.on('pageerror',error=>errors.push(error.message))
  134 |   await page.addInitScript(theme=>{localStorage.setItem('damghan-theme',theme);navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('Synthetic refusal','NotAllowedError')}},mode)
  135 |   await page.setViewportSize({width:mode==='light'?390:1024,height:900})
  136 |   await signInCustomer(page)
  137 |   await page.goto(await room(page,locale==='fa'?'':'/'+locale))
  138 |   const voice=page.getByTestId('voice-room')
  139 |   await voice.locator('button.btn-primary').click()
  140 |   await expect(voice.locator('[data-voice-error]')).toHaveAttribute('data-voice-error','permission')
  141 |   await expect(voice.getByTestId('voice-device')).toBeVisible()
  142 |   expect(await voice.innerText()).not.toMatch(/voice\.(state|errors|device|help)/)
  143 |   expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(2)
  144 |   await voice.screenshot({path:info.outputPath(`voice-${locale}-${mode}.png`)})
  145 |   expect(errors).toEqual([])
  146 | })
  147 | 
```