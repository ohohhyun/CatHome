/* Actual art regression: a forward punch cannot certify a ground slam. */
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict'),cp=require('node:child_process'),decode=require('./png-pixels.cjs');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex'),read=p=>JSON.parse(fs.readFileSync(p));
module.exports=()=>{
 const spec=read('tests/fixtures/anatomy2206/skill-ground-contact-controls.json'),review=read('art-source/anatomy2206-review.json');
 function load(s){
  const bytes=fs.readFileSync(s.file);assert.equal(hash(bytes),s.sha256,'contact control PNG changed');const im=decode(bytes);assert.equal(im.channels,4);assert.equal(im.width,s.width);assert.equal(im.height,s.height);assert.equal(hash(Buffer.from(im.data)),s.sourceCellPixelSha256);
  if(s.sourceGeneration){const j=read(s.sourceGeneration);assert.equal(j.rawSha256,s.rawSha256);assert.equal(hash(fs.readFileSync(j.path)),s.rawSha256);assert(!j.rejected,'an explicitly rejected source cannot serve as a positive contact control');if(s.targetIndex!==undefined){assert.equal(j.targetIndices[j.includeIndices.indexOf(s.rawIndex)],s.targetIndex,'contact must be from the specified actual action frame');}else assert(j.standingProbeIndices.includes(s.rawIndex),'stature must use its own unplayed upright');}
  if(s.sourceOriginal){const bytes=fs.readFileSync(s.sourceOriginal);assert.equal(hash(bytes),s.sourceOriginalSha256);const full=decode(bytes),[x,y,w,h]=s.sourceRect;assert.equal(w,im.width);assert.equal(h,im.height);for(let row=0;row<h;row++)for(let col=0;col<w;col++)for(let k=0;k<4;k++)assert.equal(im.data[(row*w+col)*4+k],full.data[((y+row)*full.width+x+col)*4+k],'negative must contain actual old source pixels');}
  return im;
 }
 function contact(im,proof){return JSON.parse(cp.execFileSync('python3',['tools/anatomy_boot_pixels.py','--width',String(im.width),'--height',String(im.height),'--review',JSON.stringify(proof)],{input:Buffer.from(im.data),stdio:['pipe','pipe','pipe']}).toString()).sole;}
 const upright=load(spec.upright),u=contact(upright,spec.upright.bootProof);assert.equal(u,spec.upright.expectedSole);const reference=(u-spec.upright.eye[1])/review.commonEyeRatio;assert(Math.abs(reference-spec.upright.expectedReference)<1e-9);
 const positive=load(spec.positive),boot=contact(positive,spec.positive.bootProof),hand=contact(positive,spec.positive.handProof);assert.equal(boot,spec.positive.expectedBootSole);assert.equal(hand,spec.positive.expectedGauntletSole);assert(Math.abs(hand-boot)*spec.worldStature/reference<=spec.maxContactDifferenceWorld,'new contact must actually reach the boot floor');
 const negative=load(spec.oldForwardPunch),old=spec.oldForwardPunch,oldBoot=contact(negative,old.bootProof),oldHand=contact(negative,old.handProof),oldReference=old.reference;assert(Math.abs(oldHand-oldBoot)*spec.worldStature/oldReference>spec.maxContactDifferenceWorld,'actual old forward punch must fail the same floor-contact rule');
 assert.throws(()=>contact(positive,{...spec.positive.bootProof,sourceCellPixelSha256:'0'.repeat(64)}),/exact source pixels/,'a stale manual region cannot certify another source');assert.throws(()=>load({...spec.positive,rawIndex:1}),/specified actual action frame/,'a neighboring downstroke cannot replace the impact frame');
 console.log('PASS: actual new groundslam reaches the boot floor using its own upright density; actual old forwardpunch, stale pixel proof and wrong contact index are rejected. Source semantics only, not whole-art approval.');
};
