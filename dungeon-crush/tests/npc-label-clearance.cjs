const assert=require('node:assert/strict'),fs=require('node:fs');
module.exports=async p=>{
 await p.evaluate(()=>{RiftApp.choose(2);DungeonClient.go('town');DungeonActors.ensure(2);DungeonClient.getTown().hero.costume='';});
 await p.waitForFunction(()=>DungeonClient.phase()==='town'&&DungeonActors.ready(2));
 const headTop=await p.evaluate(()=>{
  const cv=document.createElement('canvas');cv.width=1600;cv.height=800;
  const c=cv.getContext('2d'),hero=Rift.player(92001,'',2);
  if(!DungeonArt.actor(c,2,800,580,260,1,hero,0))throw Error('Bane body unavailable');
  const pixels=c.getImageData(0,0,1600,800).data;
  // Bane has no floating head props: the highest opaque body row is his hair.
  for(let y=0;y<800;y++)for(let x=0;x<1600;x++)if(pixels[(y*1600+x)*4+3]>200)return y;
  throw Error('Missing actual Bane body pixels');
 });
 const npcs=await p.evaluate(()=>DungeonClient.getTown().npcs.map(({id,x})=>({id,x}))),rows=[];
 for(const npc of npcs){
  await p.evaluate(x=>Object.assign(DungeonClient.getTown().hero,{x:x-80,y:580,vx:0,vy:0,action:'idle',jump:0,dashTime:0}),npc.x);
  await p.waitForTimeout(350);
  rows.push(await p.evaluate(({id,headTop})=>{
   const label=document.querySelector('[data-npc="'+id+'"] .npc-label'),r=label.getBoundingClientRect(),v=DungeonWorld.viewport();
   return{id,visible:!label.closest('button').hidden&&getComputedStyle(label).visibility!=='hidden',labelBottom:r.bottom,heroHeadTop:v.y+headTop*v.scale};
  },{id:npc.id,headTop}));
 }
 fs.mkdirSync('build/previews',{recursive:true});
 fs.writeFileSync('build/previews/npc-label-clearance.json',JSON.stringify({passed:rows.every(r=>r.visible&&r.labelBottom<=r.heroHeadTop-2),headTop,rows},null,2));
 for(const row of rows){assert(row.visible,row.id+' label stays available');assert(row.labelBottom<=row.heroHeadTop-2,row.id+' label must clear the real200cm Bane head when standing beside the NPC');}
 return rows;
};
