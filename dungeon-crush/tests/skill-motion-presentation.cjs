const assert=require('node:assert/strict'),fs=require('node:fs');

module.exports=async function verifySkillMotions(page){
 const cases=[[0,1,'combo0'],[0,2,'combo1'],[0,3,'combo0'],[1,1,'combo0'],[1,2,'combo1'],[1,3,'combo0'],[2,1,'combo0'],[2,2,'combo0'],[2,3,'combo2'],[5,1,'combo0'],[5,2,'combo1']];
 const audit=[],boards=[];
 await page.evaluate(()=>{
  RiftApp.home();
  const cv=document.createElement('canvas');cv.id='skill-motion-review';cv.width=1280;cv.height=840;
  Object.assign(cv.style,{position:'fixed',left:'0',top:'0',width:'1280px',height:'840px',zIndex:99999});document.body.append(cv);
 });
 try{
  for(const cls of [0,1,2,5]){
   await page.evaluate(cls=>{DungeonActors.setActiveClasses([cls]);DungeonActors.warmCombat(cls);DungeonActors.warmSkill(cls);},cls);
   await page.waitForFunction(cls=>DungeonActors.combatReady(cls),cls,{timeout:90000});
   const outfits=await page.evaluate(cls=>['',...DungeonPremium.ITEMS.filter(i=>i.kind==='outfit'&&i.cls===cls).map(i=>i.id)],cls);
   for(const costume of outfits){
    if(costume){await page.evaluate(id=>DungeonPremiumArt.prepare([],id),costume);await page.waitForFunction(id=>DungeonPremiumArt.readyCostume(id),costume,{timeout:90000});}
    const rows=await page.evaluate(({cls,costume,cases})=>{
     const cv=document.getElementById('skill-motion-review'),board=cv.getContext('2d'),scratch=document.createElement('canvas'),out=[];
     scratch.width=640;scratch.height=430;const c=scratch.getContext('2d');
     board.fillStyle='#203242';board.fillRect(0,0,cv.width,cv.height);board.font='16px sans-serif';
     for(const [row,[,code,expected]]of cases.filter(x=>x[0]===cls).entries())for(const dir of [-1,1]){
      const h=Rift.player(9000+row,'검수',cls,100,{ranks:Array(9).fill(1),advanced:true,awakened:true,costume});
      h.loadout=[6,5,4,3,2,code];h.rage=100;h.dir=dir;
      const state=Rift.create();state.players=[h];if(!Rift.attack(state,h,6))throw Error('Skill refused');
      const attackStart=JSON.stringify(state),impact=h.impactTime;
      const times=[0,impact*.25,impact*.6,impact-1e-5,impact,impact+1e-5,(impact+h.actionDuration)*.5,h.actionDuration-.001];
      for(const [tick,elapsed]of times.entries()){
       h.at=h.actionDuration-elapsed;
       c.clearRect(0,0,scratch.width,scratch.height);
       const frame=costume?DungeonPremiumArt.frame(h,0):DungeonActors.frame(h,0),pre=JSON.stringify(state);
       const wanted=h.action==='rush'&&elapsed<impact?'dash':expected;
       if(frame.bank!==wanted)throw Error('Wrong skill pose '+cls+'/'+code+'/'+frame.bank+'/'+elapsed);
       if(elapsed===impact&&frame.index!==4)throw Error('Wrong contact cel');
       let draws=0,packet;const draw=c.drawImage;
       c.drawImage=function(...args){draws++;packet={alpha:c.globalAlpha,matrix:c.getTransform().toJSON(),rect:args.slice(1)};return draw.apply(this,args)};
       try{
        const fn=costume?DungeonPremiumArt.actor:DungeonActors.actor;
        if(!fn(c,cls,320,385,260,dir,h,1+tick/60,1))throw Error('Missing actor');
       }finally{c.drawImage=draw;}
       if(draws!==1||packet.alpha!==1)throw Error('Skill must draw exactly one opaque body');
       if(!c.getImageData(240,120,160,180).data.some((v,i)=>i%4===3&&v>200))throw Error('Skill body pixels are missing');
       if(Math.abs(Math.abs(packet.matrix.a)-Math.abs(packet.matrix.d))>1e-8)throw Error('Body stretched');
       if(JSON.stringify(state)!==pre)throw Error('Rendering mutated combat');
       out.push({cls,costume,code,slot:6,dir,elapsed,bank:frame.bank,index:frame.index,draws,alpha:packet.alpha});
      }
      // Draw one immutable review board per appearance: common old cast versus
      // the now-connected weapon action at the exact hit release, both directions.
      h.at=h.actionDuration-impact;
      const fn=costume?DungeonPremiumArt.actor:DungeonActors.actor;
      for(const [column,before]of [[0,true],[1,false]]){
       const x=column*640+(dir===-1?175:465),y=row*280+255;
       const pose=before?{...h,action:'heal',skillIndex:5}:h;
       fn(board,cls,x,y,190,dir,pose,10+row,1);
       board.fillStyle='#e9dcb9';board.fillText(`${costume||'base'} skill${code} ${before?'previous cast':expected} ${dir}`,column*640+(dir===-1?8:328),row*280+20);
      }
      h.at=h.actionDuration;if(JSON.stringify(state)!==attackStart)throw Error('Review modified authoritative attack');
     }
     return out;
    },{cls,costume,cases});
    assert(rows.length);audit.push(...rows);
    if(!costume||costume.endsWith('-noel')){
     const name='build/previews/skill-motion-'+(costume||'base-'+cls)+'.png';await page.locator('#skill-motion-review').screenshot({path:name});boards.push(name);
    }
   }
  }
  assert.equal(audit.length,1056);assert(audit.every(q=>q.draws===1&&q.alpha===1));
  const growth=[];
  for(const cls of [1,5]){
   await page.evaluate(cls=>{DungeonActors.setActiveClasses([cls]);DungeonActors.warmCombat(cls);},cls);await page.waitForFunction(cls=>DungeonActors.combatReady(cls),cls);
   growth.push(...await page.evaluate(cls=>{
    const out=[],c=document.createElement('canvas').getContext('2d');c.canvas.width=640;c.canvas.height=430;
    for(const dir of [-1,1]){
     const h=Rift.player(9500,'성장 스킬',cls,100,{ranks:Array(9).fill(1),advanced:true,awakened:true}),s=Rift.create();h.loadout=[8,0,0,0,0,0];h.dir=dir;s.players=[h];if(!Rift.attack(s,h,1))throw Error('Growth skill refused');
     for(const contact of [false,true]){
      h.at=h.actionDuration-(contact?h.impactTime:0);const f=DungeonActors.frame(h,0),want=cls===1?(contact?'combo0':'dash'):'cast';if(f.bank!==want)throw Error('Growth behavior wrongly reused old weapon skill');
      let draws=0;const draw=c.drawImage;c.drawImage=function(...a){draws++;return draw.apply(this,a)};try{DungeonActors.actor(c,cls,320,385,260,dir,h,1,1);}finally{c.drawImage=draw;}if(draws!==1)throw Error('Growth body missing');out.push({cls,code:8,dir,contact,bank:f.bank,draws});
     }
    }return out;
   },cls));
  }
  assert.equal(growth.length,8);
  fs.writeFileSync('build/previews/skill-motion-audit.json',JSON.stringify({passed:true,scope:'Skill clip routing and contact synchrony only. Existing body artwork/anatomy and unimplemented unique skill art are separately reviewed.',renders:audit.length,growthRenders:growth.length,growth,appearances:24,boards,audit},null,2));
  console.log('PASS: 1,056 real basic/outfit skill body renders, rearranged slots, both directions, rush-to-contact, uppercuts/slams/sweeps, exact contact timing, one opaque unwarped body and immutable simulation.');
 }finally{await page.evaluate(()=>document.getElementById('skill-motion-review')?.remove());}
};
