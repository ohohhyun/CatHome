/* Authored full-body premium animation. Rendering never mutates game state. */
(function(root){'use strict';
const D=root.DungeonPremiumArtData||{costumes:{},pets:{},effects:{}},P=root.DungeonPremium,cache=new Map(),pending=new Set(),failed=new Set(),pins=new Set(),history=new Map(),followers=new Map(),queue=[];let bytes=0,loads=0,clock=0,draws=0,petDraws=0,misses=0;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function quality(){return root.DungeonDisplay?.get()||{heroLimit:320,petLimit:144,effectLimit:256,premiumBudget:96*1024*1024};}
const descriptors=new Map();
function descriptor(src){
 if(descriptors.has(src))return descriptors.get(src);
 let spec=null;
 for(const costume of Object.values(D.costumes)){
  const banks=Object.values(costume.banks).filter(b=>b.src===src);
  if(banks.length){spec={frames:banks.flatMap(b=>b.frames),kind:'hero'};break;}
 }
 if(!spec)for(const pet of Object.values(D.pets))if(pet.src===src){spec={frames:pet.frames,kind:'pet'};break;}
 if(!spec)for(const fx of Object.values(D.effects))if(fx.src===src){spec={frames:fx.frames,kind:'effect'};break;}
 descriptors.set(src,spec);return spec;
}
function pixelLimit(spec){return quality()[spec.kind+'Limit'];}
function evict(){for(const[src,v]of [...cache].sort((a,b)=>a[1].used-b[1].used)){if(bytes<=quality().premiumBudget)break;if(pins.has(src))continue;cache.delete(src);bytes-=v.bytes;}}
function load(src,reduce=false){if(!src||pending.has(src)||failed.has(src))return;const entry=cache.get(src),spec=descriptor(src);if(entry&&(!reduce&&(entry.fullResolution||entry.limit>=(spec?pixelLimit(spec):0)&&(spec?.kind!=='hero'||entry.nativeBudget>=quality().premiumBudget))||reduce&&entry.limit===(spec?pixelLimit(spec):0)&&!entry.nativeRetained))return;pending.add(src);queue.push({src,reduce});pump();}
function tileBytes(spec,limit,native=false){const seen=new Set();let size=0;for(const r of spec.frames){const key=r.slice(0,4).join(',');if(seen.has(key))continue;seen.add(key);const [x,y,w,h]=r,scale=native?1:Math.min(1,limit/(r[6]||h));size+=Math.max(1,Math.ceil(w*scale))*Math.max(1,Math.ceil(h*scale))*4;}return size;}
function nativeHeroAllowed(src,spec,limit,reduce){
 if(reduce||spec.kind!=='hero')return false;
 const budget=quality().premiumBudget,nativeBytes=tileBytes(spec,limit,true);if(nativeBytes>budget/4)return false;
 let projected=bytes-(cache.get(src)?.bytes||0)+nativeBytes;
 for(const held of pins)if(held!==src&&!cache.has(held)){const other=descriptor(held);if(other)projected+=tileBytes(other,pixelLimit(other));}
 return projected<=budget;
}
function pump(){while(loads<2&&queue.length){
 const {src,reduce}=queue.shift(),spec=descriptor(src);if(!spec){pending.delete(src);failed.add(src);continue;}loads++;const im=new Image();im.onerror=()=>{pending.delete(src);failed.add(src);loads--;pump();};
 im.onload=()=>{try{const limit=pixelLimit(spec),tiles=new Map(),retain=nativeHeroAllowed(src,spec,limit,reduce);let size=0,fullResolution=true;
 for(const r of spec.frames){const key=r.slice(0,4).join(',');if(tiles.has(key))continue;const [x,y,w,h]=r,scale=retain?1:Math.min(1,limit/(r[6]||h)),cv=document.createElement('canvas');fullResolution=fullResolution&&scale===1;cv.width=Math.max(1,Math.ceil(w*scale));cv.height=Math.max(1,Math.ceil(h*scale));const c=cv.getContext('2d');c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';c.drawImage(im,x,y,w,h,0,0,cv.width,cv.height);tiles.set(key,cv);size+=cv.width*cv.height*4;}
 const old=cache.get(src),nativeRetained=retain&&spec.frames.some(r=>(r[6]||r[3])>limit);cache.set(src,{tiles,bytes:size,limit,fullResolution,nativeRetained,nativeBudget:quality().premiumBudget,used:++clock});bytes+=size-(old?.bytes||0);pending.delete(src);evict();}catch(_){pending.delete(src);failed.add(src);}im.onload=im.onerror=null;loads--;pump();};im.src=src;
}}
root.addEventListener?.('dungeon-display-change',()=>{evict();for(const src of pins)load(src,bytes>quality().premiumBudget);});
function costumeSources(id){return Object.values(D.costumes[id]?.banks||{}).map(b=>b.src);}
function prepare(players=[],preview='',visible=[]){pins.clear();const ids=new Set(visible);for(const p of players){if(p.costume)ids.add(p.costume);if(p.pet)ids.add(p.pet);}if(preview)ids.add(preview);for(const id of ids){const item=P.item(id);if(!item)continue;if(item.kind==='outfit'){const costume=D.costumes[id],full=players.some(p=>p.costume===id)||preview===id;for(const [name,bank]of Object.entries(costume?.banks||{})){if(!full&&!['reaction','run','jump','dash'].includes(name))continue;pins.add(bank.src);load(bank.src);}const fx=D.effects[item.theme];if(full&&fx){pins.add(fx.src);load(fx.src);}}else{const pet=D.pets[id];if(pet){pins.add(pet.src);load(pet.src);}}}evict();}
function readyCostume(id,full=true){if(!id)return true;const a=D.costumes[id];if(!a||full&&!a.complete)return false;return Object.entries(a.banks).filter(([k])=>full||['run','reaction','jump','dash'].includes(k)).every(([,b])=>cache.has(b.src))&&(!full||!!D.effects[a.theme]&&cache.has(D.effects[a.theme].src));}
function readyPlayers(players){return players.every(p=>readyCostume(p.costume)&&(!p.pet||!!D.pets[p.pet]&&cache.has(D.pets[p.pet].src)));}
function retryFailed(){const sources=[...failed];failed.clear();for(const src of sources)load(src);}
function drawCel(c,b,index,height,alpha=1,grounded=false){const r=b?.frames[Math.min(index,b.frames.length-1)],entry=b&&cache.get(b.src);if(!r||!entry)return false;entry.used=++clock;const tile=entry.tiles.get(r.slice(0,4).join(','));if(!tile)return false;const scale=height/(r[6]||r[3]),pivotY=grounded&&b.soles?b.soles[index]:r[5];c.save();c.globalAlpha*=alpha;c.drawImage(tile,0,0,tile.width,tile.height,-r[4]*scale,-pivotY*scale,r[2]*scale,r[3]*scale);c.restore();return true;}
function drawPose(c,b,index,mix,height,grounded=false){return drawCel(c,b,index,height,1,grounded);}
function frame(p,time){const base=root.DungeonActors.frame(p,time),a=D.costumes[p.costume];if(!a)return null;const bank=a.banks[base.bank],n=bank?.frames.length||1;let v=base.bank==='run'?root.DungeonActors.runIndex(bank,base.phase,base.gaitKind==='walk'):base.bank==='reaction'?Math.min(n-1,base.index):clamp(base.phase||0,0,.999)*n;return {...base,index:Math.floor(v),blend:0};}
function actor(c,cls,x,y,height,dir,p,time,alpha=1){const it=P.item(p.costume);if(it?.kind!=='outfit'||it.cls!==cls)return false;const a=D.costumes[p.costume],f=frame(p,time),bank=a?.banks[f?.bank];if(!bank||!cache.has(bank.src)){if(bank)load(bank.src);misses++;return true;}const key=p.id+':'+p.costume,old=history.get(key),motion=root.DungeonActors.locomotion(p,old,time),landing=f.state==='landing'?Math.sin(clamp(p.landing/.14,0,1)*Math.PI)*3:0;c.save();c.translate(x,y+(f.rise||0)*height+landing);c.scale(motion.travelFacing?motion.dir:dir,1);c.rotate(motion.lean);c.globalAlpha*=alpha*(p.hp<=0?.62:1);c.imageSmoothingEnabled=true;drawPose(c,bank,f.index,f.blend,height,f.gaitKind==='walk');c.restore();history.set(key,{...motion,state:f.state,index:f.index,bank:f.bank});if(history.size>48)history.delete(history.keys().next().value);draws++;return true;}
function thumbnail(c,id,width,height,time=0){const it=P.item(id);if(!it)return false;const a=it.kind==='outfit'?D.costumes[id]:D.pets[id],bank=it.kind==='outfit'?a?.banks.reaction:a;if(!bank)return false;load(bank.src);if(!cache.has(bank.src))return false;const index=it.kind==='outfit'?Math.floor(time*2)%4:8+Math.floor(time*2)%4,r=bank.frames[index],b=bank.bounds?.[index]||[0,0,r[2],r[3]],scale=Math.min(width*.88/(b[2]-b[0]),height*.82/(b[3]-b[1]));c.save();c.translate(width/2-((b[0]+b[2])/2-r[4])*scale,height*.92);const ok=drawCel(c,bank,index,scale*r[6]);c.restore();return ok;}
function pet(c,p,x,y,time,options={}){const data=D.pets[p.pet];if(!data)return false;load(data.src);if(!cache.has(data.src))return false;const key=(options.scene||'battle')+':'+p.id+':'+p.pet,old=followers.get(key),dt=old?clamp(time-old.time,0,.1):1/60,dir=p.dir||1,target={x:x-dir*100,y:y+18},far=!old||Math.abs(old.x-target.x)>600||Math.abs(old.y-target.y)>300,k=1-Math.exp(-dt*7),pos=far?target:{x:old.x+(target.x-old.x)*k,y:old.y+(target.y-old.y)*k},moving=!!p.vx||!!p.vy||Math.abs(pos.x-target.x)>10||p.action==='run',gait=(old?.gait||0)+Math.abs(pos.x-(old?.x??pos.x))/70,celebrate=options.greeting||p.action==='ultimate',index=celebrate?12+Math.floor(time*5)%4:moving?Math.floor(gait*8)%8:8+Math.floor(time*2)%4;c.save();c.globalAlpha*=options.alpha??1;c.fillStyle='#01081144';c.beginPath();c.ellipse(pos.x,pos.y+3,22,6,0,0,Math.PI*2);c.fill();c.translate(pos.x,pos.y-(data.flying?22+Math.sin(time*3+p.id)*5:0));c.scale(dir,1);drawCel(c,data,index,75);c.restore();followers.set(key,{...pos,time,gait});if(followers.size>24)followers.delete(followers.keys().next().value);petDraws++;return true;}
function effectCel(c,theme,row,col,x,y,w,h,alpha=1,angle=0,dir=1){const fx=D.effects[theme],entry=fx&&cache.get(fx.src),r=fx?.frames[row*8+Math.min(7,col)];if(!fx||!r)return false;load(fx.src);if(!entry)return false;entry.used=++clock;const tile=entry.tiles.get(r.slice(0,4).join(','));if(!tile)return false;c.save();c.translate(x,y);c.rotate(angle);c.scale(dir,1);c.globalCompositeOperation='screen';c.globalAlpha*=alpha;c.drawImage(tile,0,0,tile.width,tile.height,-w/2,-h/2,w,h);c.restore();return true;}
function status(){return {draws,petDraws,misses,bytes,budget:quality().premiumBudget,textureLimit:quality().heroLimit,cacheQuality:[...cache].map(([src,v])=>({src,limit:v.limit,fullResolution:v.fullResolution,nativeRetained:!!v.nativeRetained,bytes:v.bytes})),cached:cache.size,pending:[...pending],failures:[...failed].filter(s=>pins.has(s)),costumes:Object.keys(D.costumes).length,pets:Object.keys(D.pets).length};}
root.DungeonPremiumArt={DATA:D,prepare,readyPlayers,readyCostume,readyPet:id=>!id||!!D.pets[id]&&cache.has(D.pets[id].src),retryFailed,actor,pet,frame,thumbnail,effectCel,status};
})(window);
