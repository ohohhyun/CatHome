const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),pixels=require('./png-pixels.cjs');
const url=process.env.DUNGEON_TEST_URL||'file://'+path.resolve('app/src/main/assets/index.html');
(async()=>{
 fs.mkdirSync('build/previews',{recursive:true});
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/usr/bin/google-chrome',args:['--no-sandbox']}),results=[],errors=[];
 try{
  for(const s of [{width:1920,height:960,dpr:2},{width:1280,height:800,dpr:2},{width:2560,height:1440,dpr:1},{width:640,height:296,dpr:2},{width:1024,height:768,dpr:1}]){
   const context=await browser.newContext({viewport:{width:s.width,height:s.height},deviceScaleFactor:s.dpr}),p=await context.newPage();p.on('pageerror',e=>errors.push(e.message));
   await p.goto(url);await p.waitForFunction(()=>window.DungeonDisplay&&window.DungeonWorld);
   await p.evaluate(()=>{window.requestAnimationFrame=()=>0;for(const n of document.body.children)if(n.id!=='scene')n.style.visibility='hidden';document.getElementById('scene').style.visibility='visible';});await p.waitForTimeout(100);
   async function paint(old){return p.evaluate(old=>{
    const cv=document.getElementById('scene'),c=cv.getContext('2d');
    if(old){cv.width=1600;cv.height=800;c.setTransform(1,0,0,1,0,0);}else DungeonDisplay.beginScene(c);
    c.fillStyle='#303030';c.fillRect(0,0,1600,800);const v=DungeonWorld.viewport(),dpr=devicePixelRatio,pattern=document.createElement('canvas');pattern.width=256;pattern.height=128;const q=pattern.getContext('2d');
    for(let x=0;x<256;x++){q.fillStyle=x%2?'#fff':'#000';q.fillRect(x,0,1,128);}
    const physicalScale=v.scale*dpr,x=(Math.round((v.x+800*v.scale)*dpr)/dpr-v.x)/v.scale,y=(Math.round((v.y+400*v.scale)*dpr)/dpr-v.y)/v.scale;
    c.drawImage(pattern,x,y,256/physicalScale,128/physicalScale);
    return {profile:DungeonDisplay.get(),backing:[cv.width,cv.height],viewport:v,patch:{x:Math.round((v.x+x*v.scale)*dpr),y:Math.round((v.y+y*v.scale)*dpr),width:256,height:128}};
   },old);}
   function contrast(buffer,patch){const im=pixels(buffer),a=[];for(let x=patch.x+8;x<patch.x+patch.width-8;x++)a.push(im.data[((patch.y+64)*im.width+x)*im.channels]);return a.slice(1).reduce((s,n,i)=>s+Math.abs(n-a[i]),0)/(2*(a.length-1));}
   const old=await paint(true),bad=contrast(await p.screenshot(),old.patch),now=await paint(false),good=contrast(await p.screenshot({path:`build/previews/display-density-${s.width}-${s.dpr}.png`}),now.patch);
   assert.equal(now.backing[0]/now.backing[1],2);assert(now.backing[0]<=4096&&now.backing[1]<=2048,'physical pixel allocation bounded');assert(good>90,'native one-pixel detail survives at '+JSON.stringify({s,good,bad}));
   console.log(JSON.stringify({s,bad,good,oldBacking:old.backing,backing:now.backing}));if(now.profile.density>1.5)assert(good>bad*2,'real screenshot detects old fixed-buffer blur '+JSON.stringify({s,bad,good}));
   assert.deepEqual(now.viewport,old.viewport,'render density does not change camera/hit projection');results.push({screen:s,oldContrast:bad,contrast:good,...now});await context.close();
  }
  // Delay actual decoded atlas installation. No missing model or size change is
  // allowed while a complete, higher-detail replacement is being prepared.
  const p=await browser.newPage({viewport:{width:1280,height:640}});p.on('pageerror',e=>errors.push(e.message));
  // An80MiB fixture fits the full current pinned set while keeping the large
  // combat atlas capped at the initial viewport. This exercises a real asynchronous
  // resolution upgrade; an already-native source needs no reload.
  await p.addInitScript(()=>Object.defineProperty(window,'DungeonDisplay',{configurable:true,set(value){const get=value.get;value.get=()=>({...get(),actorBudget:80*1024*1024});Object.defineProperty(window,'DungeonDisplay',{value,writable:true,configurable:true});}}));
  await p.goto(url);await p.evaluate(()=>DungeonActors.warmCombat(0));await p.waitForFunction(()=>DungeonActors.combatReady(0));
  const before=await p.evaluate(()=>({body:JSON.stringify(DungeonActors.actors[0]),save:JSON.stringify(RiftApp.getSave()),cache:DungeonActors.status()}));
  await p.evaluate(()=>{const Native=window.Image;window.__nativeDisplayImage=Native;window.Image=function(...args){const image=new Native(...args);let handler=null;Object.defineProperty(image,'onload',{get:()=>handler,set:fn=>{handler=fn;if(fn)image.addEventListener('load',()=>{window.__displayLoads=(window.__displayLoads||[]);window.__displayLoads.push(()=>fn.call(image));},{once:true});},configurable:true});return image;};});
  await p.setViewportSize({width:2560,height:1440});await p.waitForFunction(()=>DungeonActors.status().textureLimit===768);await p.waitForFunction(()=>window.__displayLoads?.length>0);
  const inFlight=await p.evaluate(()=>{const cv=document.createElement('canvas'),c=cv.getContext('2d'),p=Rift.player(991,'',0),calls=[],draw=c.drawImage.bind(c);c.drawImage=(...a)=>{calls.push({alpha:c.globalAlpha,matrix:c.getTransform().toJSON(),dest:a.slice(-4)});return draw(...a);};Object.assign(p,{action:'basic',at:.3,actionDuration:.4,impactTime:.13});const drawn=DungeonActors.actor(c,0,800,600,260,1,p,5);return {ready:DungeonActors.combatReady(0),drawn,calls,body:JSON.stringify(DungeonActors.actors[0]),save:JSON.stringify(RiftApp.getSave())};});
  assert(inFlight.ready&&inFlight.drawn);assert.equal(inFlight.calls.length,1);assert.equal(inFlight.calls[0].alpha,1);assert.equal(inFlight.body,before.body);assert.equal(inFlight.save,before.save);
  await p.setViewportSize({width:1280,height:640});assert(await p.evaluate(()=>DungeonActors.combatReady(0)));
  await p.evaluate(()=>{const release=()=>{for(const f of window.__displayLoads.splice(0))f();if(DungeonActors.status().pending)setTimeout(release,25);};release();});await p.waitForFunction(()=>!DungeonActors.status().pending,null,{timeout:90000});
  assert(await p.evaluate(()=>DungeonActors.status().cacheQuality.filter(e=>e.src.includes('kael')).every(e=>e.limit===320)),'a rapid resize finishes at current quality, without installing stale oversized tiles');
  await p.evaluate(()=>window.Image=window.__nativeDisplayImage);await p.setViewportSize({width:2560,height:1440});await p.waitForFunction(()=>DungeonActors.status().textureLimit===768&&!DungeonActors.status().pending,null,{timeout:90000});
  const effectSample=()=>p.evaluate(()=>{DungeonSound.set('reducedEffects',false);const c=document.createElement('canvas').getContext('2d'),draw=c.drawImage.bind(c),calls=[],before=JSON.stringify(RiftApp.getState());c.drawImage=(tile,...a)=>{calls.push({source:[tile.width,tile.height],dest:a.slice(-4)});return draw(tile,...a);};DungeonEnemyFX.beginFrame(99117);DungeonEnemyFX.effect(c,{id:41,x:800,y:550,vfx:DungeonEnemyFX.profiles[0].id,enemy:true,boss:true,type:'impact',range:180,duration:.55,life:.35},0,.2);return{calls,unchanged:before===JSON.stringify(RiftApp.getState()),stats:DungeonEnemyFX.stats()};});
  const highEffects=await effectSample();assert(highEffects.calls.some(q=>q.source[0]>=384));assert(highEffects.unchanged);assert(highEffects.stats.cachedTextures<=48);
  const upgraded=await p.evaluate(()=>DungeonActors.status());assert(upgraded.cachedBytes<=upgraded.cacheBudget);assert(upgraded.cacheQuality.filter(e=>e.src.includes('kael')).every(e=>e.fullResolution||e.limit===768),JSON.stringify(upgraded.cacheQuality.filter(e=>e.src.includes('kael'))));
  await p.setViewportSize({width:1280,height:640});await p.waitForFunction(()=>DungeonActors.status().textureLimit===320);assert(await p.evaluate(()=>DungeonActors.combatReady(0)));
  const lowEffects=await effectSample();assert(lowEffects.unchanged);assert.deepEqual(highEffects.calls.map(q=>q.dest),lowEffects.calls.map(q=>q.dest),'boss effect resolution preserves world extent');assert(lowEffects.calls.some(q=>q.source[0]===192));
  await p.evaluate(()=>{window.Image=window.__nativeDisplayImage;window.__qualityParty=['noel','ember','lunar','aurora'].map((theme,i)=>Rift.player(i,'검수',0,1,{costume:'kael-'+theme}));DungeonPremiumArt.prepare(__qualityParty);});await p.waitForFunction(()=>DungeonPremiumArt.readyPlayers(__qualityParty),null,{timeout:90000});
  const paidBefore=await p.evaluate(()=>JSON.stringify(DungeonPremiumArtData.costumes));
  for(const size of [{width:2560,height:1440},{width:1280,height:640}]){
   await p.setViewportSize(size);const during=await p.evaluate(()=>{const c=document.createElement('canvas').getContext('2d'),draw=c.drawImage.bind(c),calls=[];c.drawImage=(...a)=>{calls.push({alpha:c.globalAlpha,dest:a.slice(-4)});return draw(...a);};for(const p of __qualityParty)DungeonPremiumArt.actor(c,0,800,600,260,1,p,5);return {ready:DungeonPremiumArt.readyPlayers(__qualityParty),calls};});assert(during.ready);assert.equal(during.calls.length,4);assert(during.calls.every(c=>c.alpha===1));
   await p.waitForFunction(limit=>DungeonPremiumArt.status().textureLimit===limit&&!DungeonPremiumArt.status().pending.length,size.width>2000?768:320,{timeout:90000});const status=await p.evaluate(()=>DungeonPremiumArt.status());assert(status.bytes<=status.budget,'four paid looks stay within this display cache budget');assert.equal(await p.evaluate(()=>JSON.stringify(DungeonPremiumArtData.costumes)),paidBefore);
  }
  await require('./canvas-cover.cjs')(p);await p.close();
  const low=await browser.newContext({viewport:{width:2560,height:1440},deviceScaleFactor:2});await low.addInitScript(()=>Object.defineProperty(navigator,'deviceMemory',{get:()=>2}));const lowPage=await low.newPage();await lowPage.goto(url);await lowPage.waitForFunction(()=>window.DungeonDisplay&&document.getElementById('scene').width>1600);const limited=await lowPage.evaluate(()=>({profile:DungeonDisplay.get(),width:document.getElementById('scene').width,height:document.getElementById('scene').height}));assert(limited.profile.density<=1.75);assert(limited.width*limited.height<=2800*1400);assert(limited.profile.actorBudget<=192*1024*1024&&limited.profile.premiumBudget<=128*1024*1024);await low.close();
  const selectionContext=await browser.newContext({viewport:{width:1280,height:800},deviceScaleFactor:2}),selectionPage=await selectionContext.newPage(),paintings=[];selectionPage.on('pageerror',e=>errors.push(e.message));await selectionPage.goto(url);await selectionPage.waitForFunction(()=>window.DungeonKeyArt);await selectionPage.locator('#title-cover-open').click();await selectionPage.locator('#game-start').click();await require('./nickname-flow.cjs').completeNickname(selectionPage);await selectionPage.evaluate(()=>RiftApp.transaction(s=>{for(const it of DungeonPremium.ITEMS)DungeonPremium.purchase(s,it.id);return{ok:true};}));
  const marks=JSON.parse(fs.readFileSync('art-source/selection-presentation.json')).bodyLandmarks;
  for(const[id,mark]of Object.entries(marks)){
   await selectionPage.evaluate(({id,cls})=>{RiftApp.choose(cls);RiftApp.transaction(s=>DungeonPremium.equip(s,cls,id.includes('-')?id:'','outfit'));DungeonClient.go('characters');DungeonClient.refresh();DungeonKeyArt.selection();},{id,cls:mark.cls});await selectionPage.waitForFunction(()=>document.getElementById('select-key-art').dataset.state==='ready');
   const row=await selectionPage.locator('#select-key-art').evaluate((im,mark)=>{const style=getComputedStyle(im),m=new DOMMatrix(style.transform),scale=Math.min(im.clientHeight/mark.height,im.clientWidth/mark.width)*Math.hypot(m.a,m.b),physicalUpscale=scale*devicePixelRatio;return{source:im.getAttribute('src'),natural:[im.naturalWidth,im.naturalHeight],physicalUpscale,requiresSourceReview:physicalUpscale>1.5,uniform:Math.abs(Math.hypot(m.a,m.b)-Math.hypot(m.c,m.d))<1e-6};},mark);assert.deepEqual(row.natural,[mark.width,mark.height]);assert(row.uniform);paintings.push({id,...row});
  }
  assert.equal(paintings.length,36);await selectionContext.close();
  assert.deepEqual(errors,[]);fs.writeFileSync('build/previews/display-density-audit.json',JSON.stringify({passed:true,physicalHardware:false,results,atomicUpgrade:{before:before.cache,upgraded},lowMemory:limited,effects:{high:highEffects,low:lowEffects},paintings,sourceQualityApproved:false},null,2));console.log('PASS: five real desktop/tablet/phone pixel profiles, old fixed-buffer negative control, bounded backing store, unchanged geometry and atomic pose-cache upgrade.');
 }finally{await browser.close();}
 // Keep native source retention and constrained-cache recovery in the existing CI display suite.
 await require('./native-hero-cache.test.cjs')();
})().catch(e=>{console.error(e);process.exit(1);});
