/* Real source pixels: changing leg silhouettes must still alternate limbs. */
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process'),pixels=require('./png-pixels.cjs');
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const controls=JSON.parse(fs.readFileSync('tests/fixtures/anatomy2206/gait-leg-contact-controls.json'));
function check(samples,mode='contacts'){
 const images=samples.map(q=>pixels(fs.readFileSync(q.file))),metadata=samples.map((q,i)=>({width:images[i].width,height:images[i].height,rawSha256:q.rawSha256,rawIndex:q.rawIndex,phase:q.phase,reference:q.reference,review:q.review}));
 return JSON.parse(execFileSync('python3',['tools/anatomy_gait_pixels.py','--mode',mode,'--samples',JSON.stringify(metadata)],{input:Buffer.concat(images.map(im=>Buffer.from(im.data))),stdio:['pipe','pipe','pipe']}).toString());
}
for(const spec of controls.cases){
 for(const q of spec.samples){
  assert.equal(sha(q.file),q.sha256);assert.equal(sha(q.rawFile),q.rawSha256);
  const im=pixels(fs.readFileSync(q.file)),e=q.densityEvidence;
  assert.equal(im.channels,4);assert.equal(im.width,q.width);assert.equal(im.height,q.height);
  assert.equal(sha(e.file),e.sha256);assert.equal(e.rawSha256,q.rawSha256);
  assert.equal(Math.round((e.sole-e.eye[1])/(349/418.681)*1e6)/1e6,q.reference,'independent actual upright guard fixes the source body unit');
 }
 if(!spec.expectedAccept){assert.throws(()=>check(spec.samples),new RegExp(spec.error));continue;}
 const result=check(spec.samples);assert.equal(result.length,2);assert(result[0].leadWorld*result[1].leadWorld<0);
 for(const change of [review=>({...review,reviewed:false}),review=>({...review,legIdentityReviewed:false})]){
  const bad=structuredClone(spec.samples);bad[0].review=change(bad[0].review);assert.throws(()=>check(bad),/explicit semantic near\/far leg review/);
 }
 const stale=structuredClone(spec.samples);stale[0].review.sourceCellPixelSha256='0'.repeat(64);assert.throws(()=>check(stale),/exact source pixels/);
 const wrong=structuredClone(spec.samples);wrong[0].review.rawIndex++;assert.throws(()=>check(wrong),/different source pose or density/);
 const overlap=structuredClone(spec.samples);overlap[0].review.nearBootRegions=overlap[0].review.farBootRegions;assert.throws(()=>check(overlap),/separate limbs/);
 const repeated=structuredClone(spec.samples);[repeated[1].review.nearBootRegions,repeated[1].review.farBootRegions]=[repeated[1].review.farBootRegions,repeated[1].review.nearBootRegions];assert.throws(()=>check(repeated),/same leading leg repeats/);
}
for(const spec of [...controls.runningCycles,...(controls.walkingCycles||[])]){
 for(const q of spec.samples){
  assert.equal(sha(q.file),q.sha256);assert.equal(sha(q.rawFile),q.rawSha256);
  const im=pixels(fs.readFileSync(q.file)),e=q.densityEvidence;
  assert.equal(im.channels,4);assert.equal(im.width,q.width);assert.equal(im.height,q.height);
  assert.equal(sha(e.file),e.sha256);assert.equal(e.rawSha256,q.rawSha256);
  assert.equal(Math.round((e.sole-e.eye[1])/(349/418.681)*1e6)/1e6,q.reference);
 }
 if(!spec.expectedAccept){assert.throws(()=>check(spec.samples,'running-cycle'),new RegExp(spec.error));continue;}
 const result=check(spec.samples,'running-cycle');assert.equal(result.length,8);
 assert(result[0].leadWorld*result[4].leadWorld<0);
 // A real opposite-half airborne source assigned to the first-half slot
 // reproduces a pose mapping regression without inventing an old art defect.
 const swapped=structuredClone(spec.samples);
 swapped[2]=structuredClone(spec.samples[6]);swapped[2].phase=2;swapped[2].review.phase=2;
 assert.throws(()=>check(swapped,'running-cycle'),/support\/swing leg identity is out of phase/);
 const missing=structuredClone(spec.samples);missing.splice(3,1);
 assert.throws(()=>check(missing,'running-cycle'),/all eight running phases/);
 const shuffled=structuredClone(spec.samples);[shuffled[2],shuffled[3]]=[shuffled[3],shuffled[2]];
 assert.throws(()=>check(shuffled,'running-cycle'),/chronological order/);
}
console.log('PASS: actual walking/running repeated-leg failures and corrected opposite-leg contact controls, independent upright density, and stale/unreviewed/wrong-index/overlapping-limb rejection; leg identity only, no whole-gait or stride approval.');
console.log('PASS: all8 native walking/running limb identities, actual wrong loaded support legs, opposite-half swing misassignment, missing and reordered phase controls; no anatomy or whole-animation approval.');
