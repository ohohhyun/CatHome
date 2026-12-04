const assert=require('node:assert/strict'),fs=require('node:fs');
module.exports=async page=>{
 await page.evaluate(()=>{RiftApp.home();window.launchPixelAudit=[];});
 const count=await page.evaluate(()=>DungeonActors.enemies.length);
 for(let index=0;index<count;index++){
  await page.evaluate(index=>DungeonActors.prepareEnemies([index]),index);
  await page.waitForFunction(index=>DungeonActors.enemiesReady([index]),index,{timeout:90000});
  await page.evaluate(index=>{
   function canvas(){const cv=document.createElement('canvas');cv.width=800;cv.height=800;return cv.getContext('2d',{willReadFrequently:true})}
   const c=canvas(),ref=canvas(),bad=canvas(),b=DungeonActors.enemies[index].walk,r=b.frames[Math.floor(b.frames.length*.25)],scale=300/r[7];
   let groundControl;
   for(const dir of [-1,1])for(const z of [0,98]){
    c.clearRect(0,0,800,800);ref.clearRect(0,0,800,800);bad.clearRect(0,0,800,800);
    const body={id:9900+index,hp:100,dir,hurt:0,at:0,moving:false,airVz:560,airZ:z};let draws=0,packet,tile;const draw=c.drawImage;
    c.drawImage=function(...v){draws++;tile=v[0];packet={matrix:c.getTransform().toJSON(),alpha:c.globalAlpha,rect:v.slice(1)};return draw.apply(this,v)};
    try{DungeonActors.enemy(c,index,400,690,300,dir,body,0,1)}finally{c.drawImage=draw}
    if(draws!==1||!tile||packet.alpha!==1)throw Error('Missing, translucent or duplicate airborne body');
    const facing=dir*(b.facing===-1?-1:1),m=packet.matrix;
    if(m.a!==facing||m.b!==0||m.c!==0||m.d!==1||m.e!==400||m.f!==690-z)throw Error('Body transform changed size, skewed or moved off its air-height root');
    const rect=[0,0,tile.width,tile.height,-r[5]*scale,-r[6]*scale,r[3]*scale,r[4]*scale];
    if(packet.rect.some((v,i)=>Math.abs(v-rect[i])>1e-8))throw Error('Source crop/anchor/physical density changed');
    // Rasterize the same immutable source at the independently specified world
    // position. Shifting an already resampled bitmap is not a valid Canvas
    // oracle: Chromium can round a fractional sample edge differently (recorded
    // brute control:121edge pixels, max7/255), even for an integer translation.
    ref.save();ref.translate(400,690-z);ref.scale(facing,1);ref.drawImage(tile,...rect);ref.restore();
    bad.save();bad.translate(400,690-z);bad.scale(facing*1.1,1.1);bad.drawImage(tile,...rect);bad.restore();
    const actual=c.getImageData(0,0,800,800).data,expected=ref.getImageData(0,0,800,800).data,enlarged=bad.getImageData(0,0,800,800).data;let opaque=0,negativeDifferences=0;
    for(let i=0;i<actual.length;i++){if(actual[i]!==expected[i])throw Error('Rendered source differs from the independent Canvas reference '+index+'/'+dir+'/'+z);if(i%4===3&&actual[i]>200)opaque++;if(actual[i]!==enlarged[i])negativeDifferences++;}
    if(opaque<1000||negativeDifferences<1000)throw Error('Empty body or ineffective size-change negative control');
    let roundingControl;
    if(index===2&&dir===-1){
     if(z===0)groundControl=expected;
     else{let pixels=0,bytes=0,max=0;for(let y=0;y<702;y++)for(let x=0;x<800;x++){let differs=false;for(let k=0;k<4;k++){const d=Math.abs(expected[(y*800+x)*4+k]-groundControl[((y+98)*800+x)*4+k]);if(d){bytes++;max=Math.max(max,d);differs=true;}}if(differs)pixels++;}roundingControl={independentRawCanvasShiftComparison:true,shiftedBaselineDifferentPixels:pixels,differentBytes:bytes,maxChannelDifference:max};}
    }
    launchPixelAudit.push({index,id:DungeonActors.enemies[index].id,dir,z,opaque,...(roundingControl?{roundingControl}:{}),independentReferenceRGBAExact:true,enlargedBodyNegativeRejected:true});
   }
  },index);
 }
 const audit=await page.evaluate(()=>launchPixelAudit);assert.equal(audit.length,count*4);
 fs.writeFileSync('build/previews/launch-v131-rendering.json',JSON.stringify({passed:true,appearances:count,renders:count*4,scope:'Actual source crop, uniform body matrix and exact independent native-Canvas reference at0/98height, both directions, plus10percent enlargement negative control. Not source anatomy or authored airborne-pose quality approval. Boss sheets are renderer coverage only; simulation forbids boss launch.',rasterOracle:'Same source at final world transform; no pixel threshold relaxation. A shifted already-resampled bitmap was rejected as the oracle after an independent Chromium edge-rounding reproduction.',audit},null,2));
 console.log('PASS: '+count+' monster sheets / '+count*4+' actual draws match independent Canvas source references at0/98height; no body scale/skew/crop/opacity/duplicate changes, enlargement negative controls rejected.');
};
