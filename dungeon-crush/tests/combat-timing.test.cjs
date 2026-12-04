const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),c={};vm.createContext(c);for(const n of ['rpg','engine'])vm.runInContext(fs.readFileSync('app/src/main/assets/'+n+'.js','utf8'),c);const E=c.Rift;
function arena(cls=0){const s=E.create();s.players=[E.player(0,'연결',cls,60,{ranks:[1,1,1,1,1,1],advanced:true,awakened:true})];E.start(s);Object.assign(s.players[0],{x:800,y:550,inv:0});s.enemies=[{id:999,type:'knight',x:890,y:550,hp:99999,maxHp:99999,cd:99,at:20,stun:0}];return s;}
function tick(s,n=1,input={}){for(let i=0;i<n;i++)E.step(s,{0:input},1/60);}
for(let cls=0;cls<4;cls++){const s=arena(cls),p=s.players[0],e=s.enemies[0];assert(E.attack(s,p,0));assert.equal(e.hp,99999);assert.equal(s.projectiles.length,0);tick(s,4);assert.equal(e.hp,99999,'no damage while drawing back');assert.equal(s.projectiles.length,0,'no muzzle before firing frame');tick(s,4);assert(e.hp<99999,'strike happens after windup');if(cls<3){assert(p.poseHold>0||p.posePhase===.54);assert(e.hurt>0);assert(e.x>890,'smooth knockback starts at the hit');}const hp=e.hp;tick(s,5);assert.equal(e.hp,hp,'one press cannot hit every animation frame');}
{const s=arena(),p=s.players[0];E.attack(s,p,0);tick(s,11);assert(p.at>.1&&p.at<.18);const mp=p.mp;tick(s,1,{skill:1});assert.equal(p.skillIndex,0);assert.equal(p.bufferIndex,1);tick(s,9);assert.equal(p.skillIndex,1,'a released early skill tap is preserved until recovery cancel');assert(p.mp<mp-10);const pending=p.pending;assert(pending||s.fx.some(f=>f.index===1));}
{const s=arena(),p=s.players[0];E.attack(s,p,1);const mp=p.mp;tick(s,1,{dash:true,x:-1});assert.equal(p.pending,null);assert.equal(p.bufferTime,0);tick(s,20);assert.equal(s.enemies[0].hp,99999,'dodge cancels an unreleased cast');assert(p.mp>=mp&&p.mp<mp+5,'cancel never charges or refunds the skill twice');}
{const s=arena(2),p=s.players[0];E.attack(s,p,1);assert.equal(p.x,800,'rush no longer teleports on press');tick(s,1);assert(p.x>800&&p.x<840);tick(s,11);assert(Math.abs(p.x-975)<1,'rush travels its authored distance continuously');}
{const s=arena(),p=s.players[0],stages=[];let previous=0;for(let i=0;i<100;i++){tick(s,1,{attack:true});if(p.combo!==previous){stages.push(p.comboStage);previous=p.combo;}}assert.deepEqual(stages.slice(0,6),[0,1,2,0,1,2]);}
{const s=arena(3),p=s.players[0];p.basicChain=2;E.attack(s,p,0);tick(s,9);assert.equal(s.projectiles.length,2,'heavy gunner combo fires two barrels');const expected=E.CLASSES[3].damage*1.8;assert(Math.abs(s.projectiles.reduce((n,q)=>n+q.damage,0)-expected)<.001,'two barrels split the finisher damage');}
{const a=arena(1),b=arena(1);E.attack(a,a.players[0],1);const restored=JSON.parse(JSON.stringify(a));for(let i=0;i<90;i++){const input={attack:i>20,skill:i===12?2:0};tick(a,1,input);tick(restored,1,input);}assert.equal(JSON.stringify(a),JSON.stringify(restored),'pending attacks and buffered inputs survive LAN serialization deterministically');}
// The simulation already distinguishes these skills; their authored body clips
// must also differ. Rendering must use the executed behavior after a slot swap.
c.window=c;c.Image=class{set src(v){}};
for(const n of ['growth','actors','premium','premium-art-data','premium-art'])vm.runInContext(fs.readFileSync('app/src/main/assets/'+n+'.js','utf8'),c);
const A=c.DungeonActors,PA=c.DungeonPremiumArt;
const skillCases=[[0,1,'combo0'],[0,2,'combo1'],[0,3,'combo0'],[1,1,'combo0'],[1,2,'combo1'],[1,3,'combo0'],[2,1,'combo0'],[2,2,'combo0'],[2,3,'combo2'],[5,1,'combo0'],[5,2,'combo1']];
let skillPoses=0;
for(const [cls,code,expected]of skillCases)for(const dir of [-1,1]){
 const s=arena(cls),p=s.players[0];p.dir=dir;p.loadout=[6,5,4,3,2,code];p.rage=100;
 assert(E.attack(s,p,6),'a moved hotbar slot executes its equipped skill');assert.equal(p.skillCode,code);
 const outfits=['',...Object.keys(c.DungeonPremiumArtData.costumes).filter(id=>c.DungeonPremiumArtData.costumes[id].cls===cls)];
 for(const costume of outfits){
  const h={...p,costume},frame=costume?PA.frame:A.frame,read=()=>frame(h,0);
  const before=JSON.stringify(h);if(p.action==='rush')assert.equal(read().bank,'dash','rush starts with its authored movement pose');
  h.at=p.actionDuration-p.impactTime;const contact=read();assert.equal(contact.bank,expected,'contact uses the skill weapon action');assert.equal(contact.index,4,'hit release coincides with the authored contact frame');assert.equal(contact.state,'attack');
  h.at=.001;assert.equal(read().bank,expected,'recovery stays with the selected strike');h.at=p.at;assert.equal(JSON.stringify(h),before,'frame resolution never mutates the authoritative player');skillPoses++;
 }
}
for(const [cls,code]of [[0,5],[3,1],[3,5],[4,1],[4,5],[5,3],[5,5]]){
 const s=arena(cls),p=s.players[0];assert(E.attack(s,p,code));p.at=p.actionDuration-p.impactTime;assert.equal(A.frame(p,0).bank,'cast','ranged spells/healing/protection keep their authored casting pose');
}
for(let cls=0;cls<6;cls++)for(const code of [7,8,9]){
 const s=E.create(),p=E.player(0,'성장 스킬',cls,100,{ranks:Array(9).fill(1),advanced:true,awakened:true});s.players=[p];p.rage=100;p.loadout=[code,0,0,0,0,0];assert(E.attack(s,p,1));p.at=p.actionDuration-p.impactTime;
 const expected=code===7&&(cls===0||cls===1)||code===8&&cls===1?'combo0':'cast';assert.equal(A.frame(p,0).bank,expected,'growth spells sharing an old behavior keep their actual casting identity');
}
{const p={...arena().players[0],action:'lift',skillIndex:2,at:.2,actionDuration:.5,impactTime:.13};assert.equal(A.frame({...p,hp:0},0).state,'down');assert.equal(A.frame({...p,hurt:.2},0).state,'hurt');assert.equal(A.frame({...p,dashTime:.1},0).state,'dash');}
require('./launch-physics.cjs');
console.log('PASS: delayed single strikes and muzzle release, three-stage hold combo, released-tap buffer, dodge cancellation, one-time resources, continuous skill rush, contact feedback, split-damage two-barrel finisher and deterministic pending/buffer snapshots; '+skillPoses+' base/outfit skill poses resolve to distinct authored uppercuts, ground slams, sweeps and rush/contact clips on rearranged slots in both directions.');
