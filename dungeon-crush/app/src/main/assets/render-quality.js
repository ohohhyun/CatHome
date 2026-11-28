/* Physical pixel density changes raster quality, never world geometry or actor anatomy. */
(function(root){'use strict';
const WIDTH=1600,HEIGHT=800,MiB=1024*1024;
let current=null;
function profile(){
 const width=Math.max(1,root.innerWidth||WIDTH),height=Math.max(1,root.innerHeight||HEIGHT),dpr=Math.max(1,root.devicePixelRatio||1),memory=root.navigator?.deviceMemory||4;
 const density=Math.min(memory<=2?1.75:2.56,Math.max(.5,Math.max(width/WIDTH,height/HEIGHT)*dpr));
 const tier=density>1.75?2:density>1.05?1:0,small=memory<=2;
 return {width,height,dpr,density,backingWidth:2*Math.round(HEIGHT*density),backingHeight:Math.round(HEIGHT*density),tier,
  heroLimit:small?[320,384,384][tier]:[320,512,768][tier],enemyLimit:small?[440,512,512][tier]:[440,640,768][tier],
  petLimit:[144,224,320][tier],effectLimit:[256,384,512][tier],actorBudget:(small?[160,192,192]:[160,256,320])[tier]*MiB,premiumBudget:(small?[96,128,128]:[96,160,192])[tier]*MiB};
}
function refresh(){
 const next=profile(),changed=current&&['heroLimit','enemyLimit','petLimit','effectLimit','actorBudget','premiumBudget'].some(k=>current[k]!==next[k]);
 current=next;
 if(changed&&root.dispatchEvent)root.dispatchEvent(new CustomEvent('dungeon-display-change',{detail:{...next}}));
 return next;
}
function get(){return current||refresh();}
function smooth(c){c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';}
function beginScene(c){
 const p=refresh(),cv=c.canvas;
 if(cv.width!==p.backingWidth||cv.height!==p.backingHeight){cv.width=p.backingWidth;cv.height=p.backingHeight;}
 // Exact 2:1 backing aspect avoids introducing any horizontal/vertical distortion.
 const scale=cv.height/HEIGHT;c.setTransform(scale,0,0,scale,0,0);smooth(c);return {...p,scale};
}
function beginPreview(c,width,height,cssWidth,cssHeight){
 const p=refresh(),scale=Math.min(2.56,Math.max(.5,Math.max(cssWidth/width,cssHeight/height)*p.dpr)),cv=c.canvas;
 const w=Math.max(1,Math.round(width*scale)),h=Math.max(1,Math.round(height*scale));
 if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;}
 c.setTransform(w/width,0,0,w/width,0,0);smooth(c);
}
root.DungeonDisplay={get,refresh,beginScene,beginPreview,smooth,WIDTH,HEIGHT};
root.addEventListener?.('resize',refresh);root.visualViewport?.addEventListener('resize',refresh);refresh();
})(window);
