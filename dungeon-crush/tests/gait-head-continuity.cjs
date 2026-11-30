const assert=require('node:assert/strict');
function adjacent(samples,label,wrap=false){
 assert(samples.length>=2,label+' needs adjacent real render samples');
 assert(samples.every(q=>Number.isFinite(q.normalizedHeadY)),label+' finite composed head coordinates');
 let maximum=0;for(let i=1;i<samples.length;i++)maximum=Math.max(maximum,Math.abs(samples[i].normalizedHeadY-samples[i-1].normalizedHeadY));
 if(wrap)maximum=Math.max(maximum,Math.abs(samples[0].normalizedHeadY-samples.at(-1).normalizedHeadY));
 assert(maximum<=8,label+' head jumps between gait cels: '+maximum.toFixed(3)+' physical world pixels');return maximum;
}
function loop(samples,label){
 assert.equal(samples.length,8,label+' complete8-pose gait loop');const maximumAdjacent=adjacent(samples,label,true);
 const maximumOpposite=Math.max(...samples.slice(0,4).map((q,i)=>Math.abs(q.normalizedHeadY-samples[i+4].normalizedHeadY)));
 assert(maximumOpposite<=6,label+' opposite-foot head heights differ: '+maximumOpposite.toFixed(3)+' physical world pixels');
 return{maximumAdjacent,maximumOpposite};
}
module.exports={adjacent,loop};
