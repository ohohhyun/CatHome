const assert=require('node:assert/strict'),fs=require('node:fs');
module.exports=async pages=>{
 const host=pages[0],saved=await host.evaluate(()=>JSON.stringify(RiftApp.getState()));
 try{
  await host.evaluate(()=>{
   window.launchPackets=[];window.launchOriginalSend=RiftNative.send;
   RiftNative.send=raw=>{launchPackets.push(JSON.parse(raw));return launchOriginalSend(raw)};
   onNativeEvent({kind:'packet',peer:99,body:{type:'hello',protocol:12,player:{name:'구버전',cls:0,level:1,upgrades:{}}}});
  });
  assert(await host.evaluate(()=>launchPackets.some(p=>p.type==='rejected'&&p.target===99)),'previous protocol cannot join the new combat model');
  for(const page of pages)await page.evaluate(()=>{
   window.launchDraws=[];const original=DungeonActors.enemy,c=document.getElementById('scene').getContext('2d'),ellipse=c.ellipse,fill=c.fillRect;
   window.launchOriginalEnemy=original;window.launchOriginalEllipse=ellipse;window.launchOriginalFill=fill;
   c.ellipse=function(...a){window.launchLastEllipse=a;return ellipse.apply(this,a)};
   c.fillRect=function(...a){if(a[2]===64&&a[3]===4)window.launchLastHealth=a;return fill.apply(this,a)};
   DungeonActors.enemy=function(...a){
    if(a[6].id!==98765)return original(...a);
    const [ctx,index,x,y,height,dir,enemy,time,alpha]=a,draw=ctx.drawImage,translate=ctx.translate,shadow=window.launchLastEllipse;let count=0,first,packet;
    ctx.translate=function(...v){first||=v;return translate.apply(this,v)};
    ctx.drawImage=function(...v){count++;packet={alpha:ctx.globalAlpha,matrix:ctx.getTransform().toJSON()};return draw.apply(this,v)};
    try{return original(...a)}finally{
     ctx.drawImage=draw;ctx.translate=translate;
     if(Rift.airHeight(enemy)>0)launchDraws.push({z:Rift.airHeight(enemy),x,y,height,first,shadow,count,packet,pose:DungeonActors.enemyFrame(index,enemy)});
     if(launchDraws.length>100)launchDraws.shift();
    }
   };
  });
  await host.evaluate(()=>{
   const s=RiftApp.getState(),p=s.players[0];Object.assign(p,{level:100,ranks:Array(9).fill(1),advanced:true,awakened:true,mp:100,at:0,pending:null,rushTime:0,dashTime:0,jump:0,x:800,y:550,dir:1,loadout:[1,2,3,4,5,6]});p.cd.fill(0);
   s.telegraphs=[];s.projectiles=[];s.enemies=[{id:98765,type:'knight',skin:0,x:900,y:550,hp:1e6,maxHp:1e6,dir:-1,stun:0,at:4,cd:999}];
   if(!Rift.attack(s,p,2))throw Error('Uppercut refused');
   const observe=()=>{if(s.enemies[0]&&Rift.airHeight(s.enemies[0])>60)document.getElementById('pause').click();else requestAnimationFrame(observe)};requestAnimationFrame(observe);
  });
  await host.waitForFunction(()=>!document.getElementById('pause-screen').hidden&&RiftApp.getState().enemies[0]?.airZ>60);
  await host.evaluate(async()=>{await RiftNative.send(JSON.stringify({type:'state',state:RiftApp.getState()}));});
  const frozen=await host.evaluate(()=>RiftApp.getState().enemies[0].airZ),audit=[];
  for(const [index,page]of pages.entries()){
   await page.waitForFunction(z=>!document.getElementById('pause-screen').hidden&&Math.abs((RiftApp.getState().enemies.find(e=>e.id===98765)?.airZ||0)-z)<1e-8,frozen);
   await page.waitForFunction(z=>launchDraws.length>1&&launchDraws.slice(-2).every(d=>Math.abs(d.z-z)<1e-8)&&window.launchLastHealth,frozen);
   const row=await page.evaluate(()=>({draws:launchDraws.slice(-2),health:launchLastHealth,tick:RiftApp.getState().tick}));
   for(const d of row.draws){assert(Math.abs(d.z-frozen)<1e-8,'each peer draws the same frozen height');assert.equal(d.height,225);assert.equal(d.count,1);assert.equal(d.pose.state,'airborne');assert(Math.abs(d.first[1]-(d.y-d.z))<1e-7);assert(Math.abs(d.shadow[1]-(d.y+4))<1e-7);assert(Math.abs(Math.abs(d.packet.matrix.a)-Math.abs(d.packet.matrix.d))<1e-7);assert.equal(d.packet.alpha,.8);}
   if(audit.length)assert.equal(row.tick,audit[0].tick,'each peer has the same authoritative snapshot tick');assert(Math.abs(row.health[1]-(550-frozen-225-10))<1e-7,'HP follows the raised body');audit.push({peer:index,...row});
   if(index===0||index===2){await page.locator('#pause-screen').evaluate(n=>n.style.visibility='hidden');await page.screenshot({path:'build/previews/launch-v131-peer-'+index+'.png'});await page.locator('#pause-screen').evaluate(n=>n.style.visibility='');}
  }
  // Preserve the normal-FX screenshots above, then inspect the body unobscured
  // in a paused QA fixture. This does not change product effects or animation.
  await host.evaluate(async()=>{RiftApp.getState().fx=[];await RiftNative.send(JSON.stringify({type:'state',state:RiftApp.getState()}));});
  for(const index of [0,2]){const page=pages[index];await page.waitForFunction(()=>RiftApp.getState().fx.length===0);await page.locator('#pause-screen').evaluate(n=>n.style.visibility='hidden');await page.screenshot({path:'build/previews/launch-v131-peer-'+index+'-quiet.png'});await page.locator('#pause-screen').evaluate(n=>n.style.visibility='');}
  assert.equal(new Set(audit.map(p=>p.tick)).size,1,'same frozen authoritative snapshot on all peers');
  fs.writeFileSync('build/previews/launch-v131-party.json',JSON.stringify({passed:true,protocol:13,peers:4,frozenHeight:frozen,scope:'Actual four-page host/client bridge, source-body translation and ground shadow, HP, uniform scale/single body, immutable pause. Not physical device Wi-Fi evidence.',audit},null,2));
  console.log('PASS: protocol12 rejected; four protocol13 peers share airborne snapshot/body/shadow/HP without body stretch or duplicate draws.');
 }finally{
  await host.evaluate(saved=>{const s=RiftApp.getState();for(const k of Object.keys(s))delete s[k];Object.assign(s,JSON.parse(saved));if(!document.getElementById('pause-screen').hidden)document.getElementById('resume').click();if(window.launchOriginalSend)RiftNative.send=launchOriginalSend;},saved);
  for(const page of pages)await page.evaluate(()=>{if(window.launchOriginalEnemy)DungeonActors.enemy=launchOriginalEnemy;const c=document.getElementById('scene').getContext('2d');if(window.launchOriginalEllipse)c.ellipse=launchOriginalEllipse;if(window.launchOriginalFill)c.fillRect=launchOriginalFill;});
 }
};
