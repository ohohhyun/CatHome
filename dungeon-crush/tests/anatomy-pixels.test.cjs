/* Independent source-pixel/scale regression check for the reported big-head defect. */
const fs=require('node:fs'),crypto=require('node:crypto'),vm=require('node:vm'),assert=require('node:assert/strict'),pixels=require('./png-pixels.cjs');
require('node:child_process').execFileSync('python3',['tests/physical-density.test.py'],{stdio:'inherit'});
require('node:child_process').execFileSync('python3',['tests/boot-source-binding.test.py'],{stdio:'inherit'});
require('./skill-contact-source-controls.cjs')();
const read=p=>JSON.parse(fs.readFileSync(p)),sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'),root='app/src/main/assets/';
const M=read('generated-art-sources.json'),V=read('art-source/anatomy2206-review.json'),C=read('art-source/anatomy2206-head-calibration.json'),N=read('art-source/anatomy2206-head-pixels.json'),entries=new Map(M.assets.map(q=>[q.file,q])),head=new Map(N.map(q=>[q.id,q]));
assert.deepEqual(Object.values(V.heightCm),[185,170,200,165,160,190]);assert.equal(Object.keys(V.looks).length,36);assert.equal(C.looks.length,36);assert.equal(N.length,36);
// A source explicitly rejected during visual identity review must never be packaged.
const sourceReviewDir='art-source/anatomy2206-in-progress-v11',rejectedSources=new Map(),excludedSourceCells=new Map();
if(fs.existsSync(sourceReviewDir))for(const file of fs.readdirSync(sourceReviewDir).filter(q=>q.endsWith('.json'))){const q=read(sourceReviewDir+'/'+file);if(q.rejected){assert(q.rawSha256&&q.path&&q.rejectionReason);assert.equal(sha(q.path),q.rawSha256,'rejected source record is bound to the actual wrong-weapon PNG');rejectedSources.set(q.rawSha256,q);}if(q.excludedSourceFrameIndices?.length){assert(q.excludedSourceFrameReason&&q.rawSha256&&q.path);assert.equal(sha(q.path),q.rawSha256,'excluded source-cell policy binds the actual generator PNG');const cells=excludedSourceCells.get(q.rawSha256)||new Set();for(const index of q.excludedSourceFrameIndices){assert(Number.isInteger(index)&&index>=0);cells.add(index);}excludedSourceCells.set(q.rawSha256,cells);}}
function requireUnrejectedSource(entry){for(const raw of entry.rawGeneratorSources||[])assert(!rejectedSources.has(raw.sha256),entry.id+' must not package an explicitly rejected source: '+raw.sha256);}
for(const entry of M.assets)requireUnrejectedSource(entry);
for(const[rawSha,q]of rejectedSources)assert.throws(()=>requireUnrejectedSource({id:q.id,rawGeneratorSources:[{sha256:rawSha}]}),/explicitly rejected/);
console.log('PASS: '+rejectedSources.size+' exact rejected source PNGs are excluded from packaged artwork.');
// A source sheet can contain three accepted run cells and one rejected head.
// Keep that real superseded cell excluded without banning its valid siblings.
function requireAllowedSourceCell(point){assert(!excludedSourceCells.get(point.rawSha256)?.has(point.rawIndex),'excluded native source cell must not return to an active animation');}
for(const look of Object.values(V.looks))for(const points of Object.values(look.banks))for(const point of points)requireAllowedSourceCell(point);
for(const[rawSha256,cells]of excludedSourceCells)for(const rawIndex of cells)assert.throws(()=>requireAllowedSourceCell({rawSha256,rawIndex}),/excluded native source cell/);
console.log('PASS: source-bound excluded native cells stay out of every active bank while valid sibling cells remain usable.');

// Actual narrow heel pixels sit below the other foot in these two source poses.
// The old global minimum-width rule missed them; reviewed boot regions must not.
const heelControls=read('tests/fixtures/anatomy2206/forward-heel-controls.json');
for(const spec of heelControls.cases){
 assert.equal(sha(spec.file),spec.sha256);const im=pixels(fs.readFileSync(spec.file));assert.equal(im.channels,4);assert.equal(im.width,spec.width);assert.equal(im.height,spec.height);
 function boot(review){const args=['tools/anatomy_boot_pixels.py','--width',String(im.width),'--height',String(im.height)];if(review)args.push('--review',JSON.stringify(review));return JSON.parse(require('node:child_process').execFileSync('python3',args,{input:Buffer.from(im.data),stdio:['pipe','pipe','pipe']}).toString());}
 assert.equal(boot().sole,spec.legacySole,spec.id+' reproduces the real prior missed heel');assert.equal(boot(spec.review).sole,spec.expectedSole,spec.id+' actual forward heel support');assert(spec.expectedSole>spec.legacySole);
 assert.throws(()=>boot({...spec.review,sourceCellPixelSha256:'0'.repeat(64)}),/exact source pixels/,'changed source pixels invalidate manual boot evidence');
}
console.log('PASS: two actual forward-heel source controls and stale-source rejection.');
// A real pose detector placed Aria's contact on her robe,74px above the boot.
for(const spec of read('tests/fixtures/anatomy2206/contact-region-controls.json').cases){
 assert.equal(sha(spec.file),spec.sha256);const im=pixels(fs.readFileSync(spec.file));
 if(spec.previousReview){const old=JSON.parse(require('node:child_process').execFileSync('python3',['tools/anatomy_boot_pixels.py','--width',String(im.width),'--height',String(im.height),'--review',JSON.stringify(spec.previousReview)],{input:Buffer.from(im.data)}));assert.equal(old.sole,spec.previousPoseSole,spec.id+' reproduces prior reviewed-region omission');}
 assert(im.data[(spec.previousPoseSole*im.width+spec.previousPoseX)*4+3]>200,'the old contact lies on actual opaque pixels, so opacity alone cannot validate support');
 if(spec.excludePreviousPoint!==false)assert(!spec.review.bootRegions.some(([l,t,r,b])=>spec.previousPoseX>=l&&spec.previousPoseX<r&&spec.previousPoseSole>=t&&spec.previousPoseSole<b),'reviewed boot region excludes the robe label');
 const output=require('node:child_process').execFileSync('python3',['tools/anatomy_boot_pixels.py','--width',String(im.width),'--height',String(im.height),'--review',JSON.stringify(spec.review)],{input:Buffer.from(im.data)});
 assert.equal(JSON.parse(output).sole,spec.expectedSole);const direction=spec.correctionDirection==='upward'?-1:1;assert(direction*(spec.expectedSole-spec.previousPoseSole)>(spec.minimumCorrection??70),'actual cloth/ankle/weapon false positives must be corrected toward the reviewed body contact');
}
console.log('PASS: actual robe/ankle false positives and weapon-as-ground corrected using native toe and grounded-hand pixels.');
// The secondary pose model placed this real opaque root on Rin's hair.
// Opacity alone must never approve a pelvic root or shift the whole sprite.
for(const spec of read('tests/fixtures/anatomy2206/root-region-controls.json').cases){
 assert.equal(sha(spec.file),spec.sha256);const im=pixels(fs.readFileSync(spec.file));
 const locate=review=>JSON.parse(require('node:child_process').execFileSync('python3',['tools/anatomy_root_pixels.py','--width',String(im.width),'--height',String(im.height),'--raw-sha',spec.review.rawSha256,'--raw-index',String(spec.review.rawIndex),'--review',JSON.stringify(review)],{input:Buffer.from(im.data),stdio:['pipe','pipe','pipe']}).toString());
 const[x,y]=(spec.rejectedNonPelvicRoot||spec.rejectedHairRoot).map(Math.round);assert(im.data[(y*im.width+x)*4+3]>200,'the rejected model root really lies on opaque non-pelvic artwork');
 assert.deepEqual(locate(spec.review),spec.review.root);
 assert.throws(()=>locate({...spec.review,root:spec.rejectedNonPelvicRoot||spec.rejectedHairRoot}),/outside the reviewed pelvis region/);
 assert.throws(()=>locate({...spec.review,sourceCellPixelSha256:'0'.repeat(64)}),/exact source pixels/);
 assert.throws(()=>locate({...spec.review,rawIndex:spec.review.rawIndex+1}),/different source pose/);
 assert.throws(()=>locate({...spec.review,reviewed:false}),/explicit semantic pelvis review/);
}
console.log('PASS: real opaque hair/skirt-as-pelvis false positives and stale/unreviewed source-root rejection.');
// Actual occluded eyes stay unknown; armor, knees and weapon orbs are not faces.
for(const spec of read('tests/fixtures/anatomy2206/head-region-controls.json').cases){
 assert.equal(sha(spec.file),spec.sha256);const im=pixels(fs.readFileSync(spec.file));
 const check=(review,face)=>JSON.parse(require('node:child_process').execFileSync('python3',['tools/anatomy_head_pixels.py','--width',String(im.width),'--height',String(im.height),'--review',JSON.stringify(review),'--face',JSON.stringify(face)],{input:Buffer.from(im.data),stdio:['pipe','pipe','pipe']}).toString());
 const[x,y]=spec.falseFace.eye.map(Math.round);assert(im.data[(y*im.width+x)*4+3]>200,'the rejected face really lies on opaque armor/knee/weapon pixels');
 assert.equal(check(spec.review,null),null);
 assert.throws(()=>check(spec.review,spec.falseFace),/outside the actual reviewed head region/);
 assert.throws(()=>check({...spec.review,sourceCellPixelSha256:'0'.repeat(64)},null),/exact source pixels/);
 assert.throws(()=>check({...spec.review,rawIndex:0},null),/allowed reviewed pose/);
}
console.log('PASS: actual armor/knee/weapon-as-face false positives rejected; occluded eyes remain unknown and upright guard occlusion is rejected.');
// These19 actual opaque pixels belong to the next generator row's hat, not Rin's foot.
const neighborControl=read('tests/fixtures/anatomy2206/neighbor-cell-controls.json');assert.equal(sha(neighborControl.rawFile),neighborControl.rawSha256);
const neighborImages={};for(const key of ['before','after']){const q=neighborControl[key];assert.equal(sha(q.file),q.sha256);const im=pixels(fs.readFileSync(q.file));assert.equal(im.width,q.width);assert.equal(im.height,q.height);assert.equal(crypto.createHash('sha256').update(im.data).digest('hex'),q.sourceCellPixelSha256);neighborImages[key]=im;}
function opaqueBelow(im,row){let count=0;for(let y=row+1;y<im.height;y++)for(let x=0;x<im.width;x++)if(im.data[(y*im.width+x)*4+3]>200)count++;return count;}
assert.equal(opaqueBelow(neighborImages.before,neighborControl.mainLastOpaqueRow),neighborControl.unrelatedOpaquePixelsBefore);assert.equal(opaqueBelow(neighborImages.after,neighborControl.mainLastOpaqueRow),0);
assert.equal(neighborImages.before.width,neighborImages.after.width);let alphaChanges=0,rgbChanges=0;for(let y=0;y<=neighborControl.mainLastOpaqueRow;y++)for(let x=0;x<neighborImages.before.width;x++){const at=(y*neighborImages.before.width+x)*4,a=neighborImages.before.data,b=neighborImages.after.data;if((a[at+3]>0||b[at+3]>0)&&a[at+3]!==b[at+3])alphaChanges++;if(a[at+3]>200||b[at+3]>200)for(let k=0;k<3;k++)if(a[at+k]!==b[at+k])rgbChanges++;}
assert.equal(alphaChanges,neighborControl.visibleAlphaChangesWithinBodyRows);assert.equal(rgbChanges,0,'native body RGB pixels and their positions must stay unchanged by component isolation');
console.log('PASS: actual next-row19-pixel contamination and private corrected native component-isolation controls; no whole-artwork approval inferred.');
require('./gait-leg-source-controls.cjs');
// Real Kael poses5/6 formerly jumped almost14world pixels with one fixed body scale.
const gaitControl=read('tests/fixtures/anatomy2206/gait-head-jump-controls.json');
for(const q of [...gaitControl.samples,...gaitControl.correctedSamples]){assert.equal(sha(q.file),q.sha256);assert.equal(sha(q.rawFile),q.rawSha256);const im=pixels(fs.readFileSync(q.file));assert.equal(crypto.createHash('sha256').update(im.data).digest('hex'),q.sourceCellPixelSha256);const[x,y]=q.eye.map(Math.round);assert(im.data[(y*im.width+x)*4+3]>200,'the measured eye lies on actual opaque head pixels');assert(Math.abs((q.eye[1]-q.pivotY)*260/q.reference-q.normalizedHeadY)<1e-9);if(q.actualCanvasNormalizedHeadY!==undefined)assert(Math.abs(q.actualCanvasNormalizedHeadY-q.normalizedHeadY)<.00001,'actual composed Canvas head agrees with the source-pixel projection');}
assert(gaitControl.expectedMaximumAdjacent>13);assert.throws(()=>require('./gait-head-continuity.cjs').adjacent(gaitControl.samples,'actual old Kael run'),/head jumps between gait cels/);
const correctedJump=require('./gait-head-continuity.cjs').adjacent(gaitControl.correctedSamples,'actual corrected Kael run');assert(correctedJump<gaitControl.expectedMaximumAdjacent/4,'native posture correction removes the abrupt head jump without weakening the same gate');
console.log('PASS: actual old/corrected Kael source pixels and real Canvas coordinates reject the jump and verify its posture correction.');
const coreData=read('art-source/anatomy2206-head-core-diagnostic.json'),core=new Map(coreData.records.map(q=>[q.id,q]));assert.equal(core.size,36);assert.equal(coreData.version,3);assert.equal(coreData.toolSha256,sha('tools/audit-head-core.py'),'main head measurements use this exact diagnostic algorithm');
function validHead(q){return !!q&&!q.estimatedAnchor&&q.score>=.75&&q.anchorErrorWorld<=4&&q.scale>=.9&&q.scale<=1.1;}
function validBody(ratio){return ratio>=.97&&ratio<=1.03;}
const actualControls=read('art-source/anatomy2206-head-core-controls.json'),controlSpec=read('tests/fixtures/anatomy2206/head-core-controls.json');assert.equal(actualControls.toolSha256,sha('tools/audit-head-core.py'));assert.equal(actualControls.cases.length,7);assert.equal(actualControls.cases.length,controlSpec.controls.length);
for(const spec of controlSpec.controls){
 for(const q of [spec.canonical,spec.candidate])assert.equal(sha(q.file),q.sha256,'real control PNG pixels');
 const actual=actualControls.cases.find(q=>q.id===spec.id);assert(actual);assert.equal(actual.sourceSha256.movement,spec.canonical.sha256);assert.equal(actual.sourceSha256.combat,spec.candidate.sha256);
 const ratio=((spec.candidate.sole-spec.candidate.eye[1])/spec.candidate.reference)/((spec.canonical.sole-spec.canonical.eye[1])/spec.canonical.reference);assert(Math.abs(ratio-actual.bodyRatio)<1e-9);assert.equal(validHead(actual.head),spec.expectedHeadAccept,spec.id);assert.equal(validBody(ratio),spec.expectedBodyAccept,spec.id);assert.equal(validHead(actual.head)&&validBody(ratio),spec.expectedAccept,spec.id);
}
console.log('PASS: same head/stature policy on seven actual source-pixel controls, including complete heads near crop edges.');
const context={Image:class{set src(v){}}};context.window=context;vm.createContext(context);for(const file of ['actors','premium-art-data'])vm.runInContext(fs.readFileSync(root+file+'.js','utf8'),context);
let sourceFrames=0,bodyFrames=0,headSamples=0;const sourceImages=new Map();
for(const entry of M.assets.filter(q=>q.originalFile?.startsWith('art-source/anatomy2206/')&&q.cells)){
 const im=pixels(fs.readFileSync(entry.originalFile));assert.equal(im.channels,4);assert.equal(im.width,entry.width);assert.equal(im.height,entry.height);assert.equal(sha(entry.originalFile),entry.originalSha256);assert.equal(sha(root+entry.file),entry.sha256);const covered=new Uint8Array(im.width*im.height);
 for(const rect of entry.cells){const[x,y,w,h]=rect;let opaque=0;for(let yy=y;yy<y+h;yy++)for(let xx=x;xx<x+w;xx++){const at=yy*im.width+xx;assert(!covered[at],entry.id+' disjoint whole-body cells');covered[at]=1;if(im.data[at*4+3]>200){opaque++;assert(xx-x>=2&&yy-y>=2&&x+w-1-xx>=2&&y+h-1-yy>=2,entry.id+' complete boots/weapon/head have source padding');}}assert(opaque>300,entry.id+' actual nonempty sprite');sourceFrames++;}
 for(let at=0;at<covered.length;at++)assert(covered[at]||im.data[at*4+3]<=2,entry.id+' no anatomy lost outside registered crops');sourceImages.set(entry.file,im);
}
const median=a=>{const v=[...a].sort((a,b)=>a-b);return v.length%2?v[Math.floor(v.length/2)]:(v[v.length/2-1]+v[v.length/2])/2;};
function adult(eye,mouth,sole){const unit=Math.hypot(eye[0]-mouth[0],eye[1]-mouth[1]);return(sole-eye[1])/unit>=18;}
for(const[id,look]of Object.entries(V.looks)){
 const basic=!id.includes('-'),banks=basic?context.DungeonActors.actors[look.cls]:context.DungeonPremiumArtData.costumes[id].banks,scan=head.get(id);assert(scan,id+' source head-pixel review');const neutral=look.banks.reaction[0];assert(neutral.face&&neutral.eye);assert(adult(neutral.eye,neutral.face.mouth,neutral.sole),id+' adult neutral anatomy, excluding hat/halo/weapon');
 const rb=banks.reaction.frames[0],neutralSrc=basic?banks.reaction.sources[0]:banks.reaction.src,ni=sourceImages.get(neutralSrc),nr=Array.from(basic?rb.slice(1,5):rb.slice(0,4));for(const p of [neutral.eye,neutral.face.mouth]){let opaque=0;for(let yy=Math.floor(p[1])-1;yy<=Math.ceil(p[1])+1;yy++)for(let xx=Math.floor(p[0])-1;xx<=Math.ceil(p[0])+1;xx++)if(xx>=0&&yy>=0&&xx<nr[2]&&yy<nr[3]&&ni.data[((nr[1]+yy)*ni.width+nr[0]+xx)*4+3]>200)opaque++;assert(opaque,id+' eye/mouth labels lie on actual opaque head pixels');}assert(Math.abs((neutral.sole-neutral.eye[1])/rb.at(-1)-V.commonEyeRatio)<1e-5,id+' canonical physical height');
 for(const[name,points]of Object.entries(look.banks)){
  const b=banks[name];if(name.startsWith('combo')||name==='cast'){
   const standing=(neutral.sole-neutral.eye[1])/rb.at(-1);
   for(const n of [0,7]){const point=points[n];assert(point.eye&&point.face,id+'/'+name+' both upright guards need actual facial pixel landmarks');const guard=(point.sole-point.eye[1])/b.frames[n].at(-1);assert(guard/standing>=.97&&guard/standing<=1.03,id+'/'+name+' standing body must retain physical height within 3%, without growing to fit a facial template');const actual=core.get(id)?.guards.find(q=>q.bank===name&&q.frame===n);assert(actual,id+'/'+name+' anchored source-head pixels required');assert.equal(actual.reference,b.frames[n].at(-1));assert(validHead(actual),id+'/'+name+'/'+n+' actual skull pixels must stay within 10% at fixed body stature (scale '+actual.scale+', confidence '+actual.score+'); eye-to-mouth expression is not skull size');}
  }const src=basic?b.sources[0]:b.src,entry=entries.get(src),kind=['walk','run'].includes(name)?'locomotion':['reaction','jump','dash'].includes(name)?'movement':'combat';assert.equal(scan.sourceSha256[kind],entry.originalSha256,id+' head measurements are bound to these actual PNG pixels');assert.equal(core.get(id).sourceSha256[kind],entry.originalSha256,id+' actual head-core pixels match this exact source');assert.equal(points.length,b.frames.length);
  const scales=new Map();for(const point of points){const r=b.frames[point.frame],ref=r.at(-1);assert(Number.isFinite(ref)&&ref>80);assert.equal(ref,point.reference);if(scales.has(point.rawSha256))assert.equal(scales.get(point.rawSha256),ref,id+'/'+name+' uses a constant clip scale, no frame-by-frame pumping');else scales.set(point.rawSha256,ref);const rect=basic?r.slice(1,5):r.slice(0,4);assert.deepEqual(Array.from(rect),entry.cells[point.sourceFrame]);bodyFrames++;}
  for(const rawSha of scales.keys()){
   const calibration=look.clipCalibration.find(q=>q.bank===name&&q.rawSha256===rawSha);assert(calibration);assert.equal(scales.get(rawSha),calibration.reference);assert.equal(calibration.reference,Math.round(calibration.originalReference*calibration.factor*1e6)/1e6);
   const indices=new Set(points.filter(p=>p.rawSha256===rawSha).map(p=>p.frame)),samples=scan.rows.filter(q=>q.bank===name&&indices.has(q.frame)&&q.score>=.7&&q.scale>.65&&q.scale<1.4);headSamples+=samples.length;if(name==='reaction'||name.startsWith('combo')||name==='cast'||samples.length<2)continue;const values=samples.map(q=>q.scale/calibration.factor).sort((a,b)=>a-b),median=values.length%2?values[Math.floor(values.length/2)]:(values[values.length/2-1]+values[values.length/2])/2;assert(Math.abs(median-1)<.08,id+'/'+name+' actual head pixels retain the canonical world size');
  }
 }
}
// Real source eyes must follow a smooth root: hip-detection failures used to shift
// faces by tens of pixels, and anchoring to a tucked knee bounced whole bodies.
let rejectedOldHipRoot=false;
for(const[id,look]of Object.entries(V.looks)){
 const banks=id.includes('-')?context.DungeonPremiumArtData.costumes[id].banks:context.DungeonActors.actors[look.cls];
 for(const name of ['walk','run']){
  const points=look.banks[name],b=banks[name],x=[],y=[];
  for(const p of points){const r=b.frames[p.frame],k=260/r.at(-1);x.push((p.eye[0]-r.at(-3))*k);y.push((p.eye[1]-r.at(-2))*k);assert((p.sole-r.at(-2))*k<=.001,id+'/'+name+' support foot never sinks below the floor');}
  assert(Math.max(...x)-Math.min(...x)<.001,id+'/'+name+' no horizontal head jitter from alternating hip/face roots');
  assert(Math.max(...y)-Math.min(...y)<20,id+'/'+name+' controlled body rise rather than knee-based bouncing');
  const legacy=points.map(p=>(p.eye[0]-(p.hip?.[0]??p.eye[0]))*260/p.reference);if(Math.max(...legacy)-Math.min(...legacy)>30)rejectedOldHipRoot=true;
 }
}
assert(rejectedOldHipRoot,'actual source poses demonstrate the previous hip/fallback registration defect');
assert.equal(bodyFrames,2328);assert.equal(sourceFrames,2640);assert(headSamples>1000,'actual independent head pixels cover the entire roster');
// The exact previously shipped Sera image must fail the same policy; a matrix-only test missed it.
const controls=read('tests/fixtures/anatomy2206/negative-controls.json');const bad=controls.find(q=>q.id==='reported-sera-aurora');assert.equal(sha(bad.file),bad.sha256);assert(!adult(bad.eye,bad.mouth,bad.sole),'reported old big-head source is a real negative control');const normalHead=V.looks['sera-aurora'].banks.reaction[0],relativeBad=Math.hypot(bad.eye[0]-bad.mouth[0],bad.eye[1]-bad.mouth[1])/(bad.sole-bad.eye[1])/(normalHead.face.unit/(normalHead.sole-normalHead.eye[1]));assert(relativeBad>1.15,'standing-height normalization alone must not hide the exact previously reported oversized head');
function palette(im,rect,chin,sole){let total=0,red=0,white=0;const[x,y,w,h]=rect;for(let yy=Math.max(0,Math.ceil(chin));yy<=Math.min(h-1,Math.floor(sole));yy++)for(let xx=0;xx<w;xx++){const at=((y+yy)*im.width+x+xx)*4;if(im.data[at+3]<=200)continue;const r=im.data[at],g=im.data[at+1],b=im.data[at+2];total++;if(r>g*1.35&&r>b*1.35&&r>80)red++;if(Math.max(r,g,b)-Math.min(r,g,b)<50&&(r+g+b)/3>120)white++;}assert(total>100);return{red:red/total,white:white/total};}
const golden=V.looks['kael-aurora'],gb=context.DungeonPremiumArtData.costumes['kael-aurora'].banks,gp=golden.banks.reaction[0],gr=Array.from(gb.reaction.frames[0]),canonical=palette(sourceImages.get(gb.reaction.src),gr.slice(0,4),Math.max(...gp.face.boxQuad.map(p=>p[1])),gp.sole);
for(const name of ['combo0','combo1','combo2','cast'])for(const n of [0,7]){const point=golden.banks[name][n],r=Array.from(gb[name].frames[n]);if(!point.face)continue;const actual=palette(sourceImages.get(gb[name].src),r.slice(0,4),Math.max(...point.face.boxQuad.map(p=>p[1])),point.sole);assert(actual.red<=canonical.red+.18,'Aurora must not change into a red coat during '+name);assert(actual.white>=canonical.white*.45,'Aurora white/gold armor remains visible during '+name);}
const wrong=controls.find(q=>q.id==='unapproved-kael-aurora-red');assert.equal(sha(wrong.file),wrong.sha256);const wi=pixels(fs.readFileSync(wrong.file)),wrongPalette=palette(wi,[0,0,wi.width,wi.height],wrong.faceBottom,wrong.sole);assert(wrongPalette.red>canonical.red+.18&&wrongPalette.white<canonical.white*.45,'real unreleased wrong-costume fixture is rejected');
console.log('PASS: 108 RGBA atlases / 2,640 complete source cels, 2,328 active hero poses, 36 adult neutral bodies, exact height profiles, '+headSamples+' independent source-head pixel samples, constant per-clip anatomy scale and the previously reported Sera negative control.');
