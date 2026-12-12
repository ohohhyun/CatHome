from pathlib import Path
import json,shutil,hashlib
B=Path('/workspace/work/polish2206');P=Path('/dev/shm/dungeon-crush-2206/previews/aria-dash-v292');Q=Path('/dev/shm/dungeon-crush-2206/aria-promotion-v301');
actors_helpers='''function tileBytes(specs,limit,native=false){let bytes=0;for(const spec of specs.values()){const [x,y,w,h]=spec.rect,scale=native?1:Math.min(1,limit/spec.reference);bytes+=Math.max(1,Math.ceil(w*scale))*Math.max(1,Math.ceil(h*scale))*4;}return bytes;}
function nativeHeroAllowed(src,specs,limit,reduce){
 if(reduce||!specs||[...specs.values()].some(s=>s.enemy))return false;
 const budget=quality().actorBudget,nativeBytes=tileBytes(specs,limit,true);if(nativeBytes>budget/4)return false;
 let projected=cachedBytes-(images.get(src)?.bytes||0)+nativeBytes;
 // Reserve the normal quality floor for every other active source still loading.
 for(const held of pinned)if(held!==src&&!images.has(held)){const crops=cropSpecs.get(held);if(crops)projected+=tileBytes(crops,sourceLimit(held));}
 return projected<=budget;
}
'''
actors_pump='''function pump(){while(activeLoads<2&&requestQueue.length){
 const {src,reduce}=requestQueue.shift();activeLoads++;const im=new Image();
 im.onload=()=>{try{const limit=sourceLimit(src),specs=cropSpecs.get(src),tiles=specs?new Map():null,retain=nativeHeroAllowed(src,specs,limit,reduce);let bytes=0,fullResolution=true;
 if(specs){for(const [key,spec]of specs){const [x,y,w,h]=spec.rect,scale=retain?1:Math.min(1,limit/spec.reference),cv=document.createElement('canvas');fullResolution=fullResolution&&scale===1;cv.width=Math.max(1,Math.ceil(w*scale));cv.height=Math.max(1,Math.ceil(h*scale));const c=cv.getContext('2d');c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';c.drawImage(im,x,y,w,h,0,0,cv.width,cv.height);tiles.set(key,cv);bytes+=cv.width*cv.height*4;}}else bytes=(im.naturalWidth||im.width)*(im.naturalHeight||im.height)*4;
 const old=images.get(src),nativeRetained=retain&&[...specs.values()].some(s=>s.reference>limit);images.set(src,{tiles,image:specs?null:im,bytes,limit,fullResolution,nativeRetained,nativeBudget:quality().actorBudget,used:Date.now()});cachedBytes+=bytes-(old?.bytes||0);pending.delete(src);evict();}catch(_){pending.delete(src);failed.add(src);}im.onload=null;im.onerror=null;activeLoads--;pump();};im.onerror=()=>{failed.add(src);pending.delete(src);activeLoads--;pump();};im.src=src;
}}
'''
premium_helpers='''function tileBytes(spec,limit,native=false){const seen=new Set();let size=0;for(const r of spec.frames){const key=r.slice(0,4).join(',');if(seen.has(key))continue;seen.add(key);const [x,y,w,h]=r,scale=native?1:Math.min(1,limit/(r[6]||h));size+=Math.max(1,Math.ceil(w*scale))*Math.max(1,Math.ceil(h*scale))*4;}return size;}
function nativeHeroAllowed(src,spec,limit,reduce){
 if(reduce||spec.kind!=='hero')return false;
 const budget=quality().premiumBudget,nativeBytes=tileBytes(spec,limit,true);if(nativeBytes>budget/4)return false;
 let projected=bytes-(cache.get(src)?.bytes||0)+nativeBytes;
 for(const held of pins)if(held!==src&&!cache.has(held)){const other=descriptor(held);if(other)projected+=tileBytes(other,pixelLimit(other));}
 return projected<=budget;
}
'''
premium_pump='''function pump(){while(loads<2&&queue.length){
 const {src,reduce}=queue.shift(),spec=descriptor(src);if(!spec){pending.delete(src);failed.add(src);continue;}loads++;const im=new Image();im.onerror=()=>{pending.delete(src);failed.add(src);loads--;pump();};
 im.onload=()=>{try{const limit=pixelLimit(spec),tiles=new Map(),retain=nativeHeroAllowed(src,spec,limit,reduce);let size=0,fullResolution=true;
 for(const r of spec.frames){const key=r.slice(0,4).join(',');if(tiles.has(key))continue;const [x,y,w,h]=r,scale=retain?1:Math.min(1,limit/(r[6]||h)),cv=document.createElement('canvas');fullResolution=fullResolution&&scale===1;cv.width=Math.max(1,Math.ceil(w*scale));cv.height=Math.max(1,Math.ceil(h*scale));const c=cv.getContext('2d');c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';c.drawImage(im,x,y,w,h,0,0,cv.width,cv.height);tiles.set(key,cv);size+=cv.width*cv.height*4;}
 const old=cache.get(src),nativeRetained=retain&&spec.frames.some(r=>(r[6]||r[3])>limit);cache.set(src,{tiles,bytes:size,limit,fullResolution,nativeRetained,nativeBudget:quality().premiumBudget,used:++clock});bytes+=size-(old?.bytes||0);pending.delete(src);evict();}catch(_){pending.delete(src);failed.add(src);}im.onload=im.onerror=null;loads--;pump();};im.src=src;
}}
'''
rows=[]
for name in['actors.js','premium-art.js']:
 source=P/'app/src/main/assets'/name;s=source.read_text();before=hashlib.sha256(s.encode()).hexdigest();backup=B/(name.replace('.js','')+'-before-native-v303.js');shutil.copyfile(source,backup)
 if name=='actors.js':
  old='!reduce&&(entry.fullResolution||entry.limit>=limit)||reduce&&entry.limit===limit';new='!reduce&&(entry.fullResolution||entry.limit>=limit&&(cropSpecs.get(src)?.values().next().value?.enemy||entry.nativeBudget>=quality().actorBudget))||reduce&&entry.limit===limit&&!entry.nativeRetained';assert old in s;s=s.replace(old,new,1).replace('requestQueue.push(src);pump();','requestQueue.push({src,reduce});pump();',1);start=s.index('function pump(){');end=s.index("root.addEventListener?.('dungeon-display-change'",start);s=s[:start]+actors_helpers+actors_pump+s[end:];s=s.replace('fullResolution:v.fullResolution,bytes:v.bytes','fullResolution:v.fullResolution,nativeRetained:!!v.nativeRetained,bytes:v.bytes')
 else:
  old="!reduce&&(entry.fullResolution||entry.limit>=(spec?pixelLimit(spec):0))||reduce&&entry.limit===(spec?pixelLimit(spec):0)";new="!reduce&&(entry.fullResolution||entry.limit>=(spec?pixelLimit(spec):0)&&(spec?.kind!=='hero'||entry.nativeBudget>=quality().premiumBudget))||reduce&&entry.limit===(spec?pixelLimit(spec):0)&&!entry.nativeRetained";assert old in s;s=s.replace(old,new,1).replace('queue.push(src);pump();','queue.push({src,reduce});pump();',1);start=s.index('function pump(){');end=s.index("root.addEventListener?.('dungeon-display-change'",start);s=s[:start]+premium_helpers+premium_pump+s[end:];s=s.replace('fullResolution:v.fullResolution,bytes:v.bytes','fullResolution:v.fullResolution,nativeRetained:!!v.nativeRetained,bytes:v.bytes')
 tmp=source.with_suffix('.native.tmp.js');tmp.write_text(s);tmp.replace(source)
 target=Q/'app/src/main/assets'/name
 if name=='actors.js':
  original=target.read_text();a=original.index('const DATA=')+len('const DATA=');od,on=json.JSONDecoder().raw_decode(original[a:]);a=s.index('const DATA=')+len('const DATA=');nd,nn=json.JSONDecoder().raw_decode(s[a:]);assert od==nd
 shutil.copyfile(source,target);rows.append(dict(file=str(source.relative_to(P)),before=before,after=hashlib.sha256(s.encode()).hexdigest(),backup=str(backup)))
plan=json.load(open(B/'v301-promotion-plan.json'))
for q in rows:
 f=q['file'];record=dict(file=f,sha256=q['after']);found=next((x for x in plan['preparedFiles']if x['file']==f),None)
 if found:found.update(record)
 else:plan['preparedFiles'].append(record)
plan['sharedCachePolicy']=dict(scope='Basic and paid hero crops prefer original pixels when an atlas fits one quarter of its existing cache budget and the other active sources retain their normal quality reservation. Pet/enemy/effect sampling unchanged. No body/source-data/animation-timing changes.',files=rows,validated=False);(B/'v301-promotion-plan.json').write_text(json.dumps(plan,indent=2)+'\n');(B/'v303-cache-patch.json').write_text(json.dumps(rows,indent=2)+'\n');print('Patched only candidate/prepared cache code; source/body/timing unchanged. Pending quality/memory tests.')
