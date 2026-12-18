// Android bridge protocol, release/debug mode decision, refund handling and consumable flow (fake native shell).
const assert=require('node:assert/strict'),fs=require('fs');
const {boot}=require('./game.test.cjs');
const flush=async(n=6)=>{for(let i=0;i<n;i++)await new Promise(r=>setImmediate(r))};
function shell({debug=false,checkoutMode='store',unlockAll=false,throwConfig=false,handlers={}}={}){
 const calls=[];let game=null;
 const reply=(id,obj)=>setImmediate(()=>game.env.window.CatHomeNativeResult(id,JSON.stringify(obj)));
 const answer=(name,id,args,fallback)=>{calls.push([name,...args]);const h=handlers[name];let out=h?h(...args):fallback(...args);reply(id,out)};
 return {calls,attach:g=>{game=g},stub:{
  getConfig:()=>{if(throwConfig)throw Error('boom');return JSON.stringify({debug,checkoutMode,unlockAll,version:'test'})},
  purchase:(id,p)=>answer('purchase',id,[p],p=>({status:'purchased',productId:p,entitlementVerified:true})),
  purchaseConsumable:(id,p)=>answer('purchaseConsumable',id,[p],p=>({status:'purchased',productId:p,entitlementVerified:true,consumed:true,transactionId:'GPA.1'})),
  restore:id=>answer('restore',id,[],()=>({purchases:[]})),
  reconcile:id=>answer('reconcile',id,[],()=>({complete:true,productIds:[]})),
  prices:id=>answer('prices',id,[],()=>({prices:{}})),
  debugSetMode:m=>calls.push(['debugSetMode',m]),
  debugSetUnlockAll:b=>calls.push(['debugSetUnlockAll',b])}};
}
async function start(opts,storage={}){const sh=shell(opts);const g=boot(storage,1,'preview',true,sh.stub);sh.attach(g);await flush();return {g,sh,r:g.run}}
const saved=owned=>({catHomeSave:JSON.stringify({cosmetics:{owned,equipped:{hero:'hero.duck',cats:'default',map:'default'}}})});
(async()=>{
 // 1. Release shell: store mode, locked, no debug controls, even if the shell wrongly claims preview/unlockAll.
 {const {g,r}=await start({debug:false,checkoutMode:'preview',unlockAll:true});
  assert.equal(r('SKIN_CHECKOUT_MODE'),'store');assert.equal(r('PROTOTYPE_UNLOCK_ALL'),false);assert.equal(g.element('debug-tools').classList.contains('hidden'),true);
  assert.equal(g.element('crazy').disabled,true);assert.equal(g.element('endless').disabled,true);
  assert.equal(r("ownsSkin('hero.duck')"),false);assert.equal(r("grantSkinEntitlement('hero.duck','preview')"),false);
  assert.equal(typeof g.env.window.CatHomeStore.reconcile,'function');assert.equal(g.env.window.CatHomeStore.mode,'store');}
 // 2. Unreadable shell report fails closed.
 {const {r}=await start({throwConfig:true});assert.equal(r('SKIN_CHECKOUT_MODE'),'store');assert.equal(r('PROTOTYPE_UNLOCK_ALL'),false)}
 // 3. Debug shell: preview + unlock by default, toggles reach the shell, nothing else changes.
 {const {g,sh,r}=await start({debug:true,checkoutMode:'preview',unlockAll:true});
  assert.equal(r('SKIN_CHECKOUT_MODE'),'preview');assert.equal(r('PROTOTYPE_UNLOCK_ALL'),true);assert.equal(g.element('debug-tools').classList.contains('hidden'),false);
  g.element('debug-mode').onclick();g.element('debug-unlock').onclick();
  assert.deepEqual(sh.calls.filter(c=>c[0].startsWith('debug')),[['debugSetMode','store'],['debugSetUnlockAll',false]]);
  assert.equal(sh.calls.some(c=>c[0]==='purchase'||c[0]==='restore'),false,'no billing calls in preview');
  r("skinOwnership={'hero.duck':'preview'};equippedSkins.hero='hero.duck'");g.element('debug-reset').onclick();assert.equal(r('Object.keys(skinOwnership).length'),0);assert.equal(r('equippedSkins.hero'),'default');}
 // 3b. Debug shell may select the real store mode (takes effect on next launch).
 {const {r}=await start({debug:true,checkoutMode:'store',unlockAll:false});assert.equal(r('SKIN_CHECKOUT_MODE'),'store');assert.equal(r('PROTOTYPE_UNLOCK_ALL'),false)}
 // 4. Purchase mapping and prices.
 {const {g,sh,r}=await start({handlers:{prices:()=>({prices:{'cathome.hero.duck':'₩1,100','cathome.continue.once':'₩1,100'}})}});
  assert.deepEqual(sh.calls.slice(0,3).map(c=>c[0]),['prices','restore','reconcile'],'startup: prices, restore, reconcile');
  assert.equal(r("skinBillingAdapter.prices['cathome.hero.duck']"),'₩1,100');
  assert.equal(await r("purchaseSkin('hero.duck')"),true);assert.equal(r("skinOwnership['hero.duck']"),'store');assert.equal(r("equippedSkins.hero"),'hero.duck');
  assert.deepEqual(sh.calls.filter(c=>c[0]==='purchase'),[['purchase','cathome.hero.duck']]);}
 for(const [label,result,expectOwned] of [['cancel',{status:'cancelled'}],['pending',{status:'pending'}],['error',{error:'BILLING_UNAVAILABLE'}],['unverified',{status:'purchased',productId:'cathome.hero.duck',entitlementVerified:false}],['wrong product',{status:'purchased',productId:'cathome.hero.courier',entitlementVerified:true}]]){
  const {r}=await start({handlers:{purchase:()=>result}});assert.equal(await r("purchaseSkin('hero.duck')"),false,label);assert.equal(r("ownsSkin('hero.duck')"),false,label);assert.equal(r('skinBusy'),false,label)}
 // 5. Restore at startup grants only verified purchased skins; never the consumable.
 {const {r}=await start({handlers:{restore:()=>({purchases:[{status:'purchased',productId:'cathome.map.neon',entitlementVerified:true},{status:'purchased',productId:'cathome.continue.once',entitlementVerified:true},{status:'pending',productId:'cathome.cats.royal',entitlementVerified:true},{status:'purchased',productId:'cathome.cats.cosmic',entitlementVerified:false}]}),reconcile:()=>({complete:true,productIds:['cathome.map.neon']})}});
  assert.equal(r("skinOwnership['map.neon']"),'store');assert.equal(r("ownsSkin('cats.royal')"),false);assert.equal(r("ownsSkin('cats.cosmic')"),false);assert.equal(r('Object.keys(skinOwnership).length'),1)}
 // 6. Refund handling: only a complete answer removes ownership.
 {const {r}=await start({handlers:{restore:()=>({purchases:[{status:'purchased',productId:'cathome.map.neon',entitlementVerified:true}]}),reconcile:()=>({complete:true,productIds:['cathome.map.neon']})}},saved({'hero.duck':'store','map.neon':'store'}));
  assert.equal(r("ownsSkin('hero.duck')"),false);assert.equal(r('equippedSkins.hero'),'default');assert.equal(r("ownsSkin('map.neon')"),true);}
 for(const [label,reply] of [['incomplete',()=>({complete:false,productIds:[]})],['error',()=>({error:'BILLING_UNAVAILABLE'})],['malformed',()=>({complete:true})]]){
  const {r}=await start({handlers:{reconcile:reply}},saved({'hero.duck':'store'}));assert.equal(r("ownsSkin('hero.duck')"),true,label);assert.equal(r('equippedSkins.hero'),'hero.duck',label)}
 // 6b. A purchase that lands while reconcile is waiting is never revoked.
 {const sh=shell({handlers:{}});let release;const orig=sh.stub.reconcile;sh.stub.reconcile=id=>{sh.calls.push(['reconcile']);release=()=>g.env.window.CatHomeNativeResult(id,JSON.stringify({complete:true,productIds:[]}))};
  const g=boot({},1,'preview',true,sh.stub);sh.attach(g);await flush();assert.equal(await g.run("purchaseSkin('hero.courier')"),true);release();await flush();assert.equal(g.run("ownsSkin('hero.courier')"),true);}
 // 7. Consumable paid continue.
 {const {r,sh}=await start({});
  r("goHome();start(0);inventory.continue=0;panel('fail')");assert.equal(await r('purchaseContinue()'),true);assert.equal(r('state'),'play');assert.equal(r('paidUsed'),true);
  assert.deepEqual(sh.calls.filter(c=>c[0]==='purchaseConsumable'),[['purchaseConsumable','cathome.continue.once']]);
  r("panel('fail')");assert.equal(await r('purchaseContinue()'),false,'once per run');}
 for(const [label,result] of [['cancel',{status:'cancelled'}],['pending',{status:'pending'}],['not consumed',{status:'purchased',productId:'cathome.continue.once',entitlementVerified:true,consumed:false,transactionId:'x'}],['no transaction id',{status:'purchased',productId:'cathome.continue.once',entitlementVerified:true,consumed:true}],['error',{error:'CONSUME_FAILED'}]]){
  const {r}=await start({handlers:{purchaseConsumable:()=>result}});r("goHome();start(0);inventory.continue=0;panel('fail')");assert.equal(await r('purchaseContinue()'),false,label);assert.equal(r('state'),'fail',label);assert.equal(r('paidUsed'),false,label);assert.equal(r('paidBusy'),false,label)}
 // 8. Product list: the Java side must carry exactly the same IDs as the game catalog.
 {const g=boot();const ids=new Set(g.run("SKIN_CATALOG.map(p=>p.productId)"));ids.add('cathome.continue.once');assert.equal(ids.size,13);
  const java=fs.readFileSync(__dirname+'/../app/src/main/java/com/cathome/game/PurchaseRules.java','utf8');
  const found=new Set(java.match(/"cathome\.[a-z]+\.[a-z]+"/g).map(x=>x.slice(1,-1)));
  assert.deepEqual([...found].sort(),[...ids].sort(),'PurchaseRules.java IDs match index.html');}
 console.log('PASS billing bridge: release lock, fail-closed config, debug toggles, purchase/consumable mapping, restore, refund reconcile, price pull, ID parity.');
})().catch(e=>{console.error(e);process.exitCode=1});
