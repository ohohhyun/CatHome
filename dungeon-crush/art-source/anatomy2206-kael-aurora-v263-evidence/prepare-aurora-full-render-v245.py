from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,copy,cv2,numpy as np,statistics,math
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v245-aurora-bodyroots');D.mkdir(parents=True,exist_ok=True);full=json.load(open(B/'v243-full-models.json'))['models'];review=json.load(open(B/'v244-full-source-audit.json'));entries=json.load(open(B/'v243-selected-models.json'));candidates={};markers=[]
def marker(im):
 a=np.asarray(im);h,w=a.shape[:2];hsv=cv2.cvtColor(a[:,:,:3],cv2.COLOR_RGB2HSV);mask=((hsv[:,:,0]>=38)&(hsv[:,:,0]<=100)&(hsv[:,:,1]>70)&(a[:,:,3]>200)).astype('uint8');mask[:round(h*.3)]=0;mask[round(h*.72):]=0;_,labels,stats,cent=cv2.connectedComponentsWithStats(mask,8)
 if len(stats)<2:return None
 k=max(range(1,len(stats)),key=lambda k:stats[k][4])
 if stats[k][4]<8:return None
 x,y,ww,hh,n=stats[k];return dict(center=cent[k].tolist(),area=int(n),region=[int(x),int(y),int(x+ww),int(y+hh)],sourceCellPixelSha256=hashlib.sha256(a.tobytes()).hexdigest(),width=w,height=h,reviewed=False,semantics='Visible actual emeraldfrontwaistmarker; NOT an invisiblehip/eye estimate. Markerproposals not anatomyapproval.')
for entry,contact in zip(entries,review['sourceContacts']):
 assert entry['name']==contact['name'];m=entry['model'];im=Image.open(m['source']).convert('RGBA')
 for q in contact['rows']:
  f=m['frames'][q['sourceFrame']];x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));mark=marker(z)if not(entry['name']=='reaction'and q['frame']==7)else None;candidates[(q['rawSha256'],q['rawIndex'])]=dict(marker=mark,point=q,sourceCellPixelSha256=hashlib.sha256(z.tobytes()).hexdigest())
cm=full['combat'];im=Image.open(cm['source']).convert('RGBA')
for bank in['combo0','combo1','combo2','cast']:
 for q in review['banks'][bank]:
  f=cm['frames'][q['sourceFrame']];x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));candidates[(q['rawSha256'],q['rawIndex'])]=dict(marker=marker(z),point=q,sourceCellPixelSha256=hashlib.sha256(z.tobytes()).hexdigest())
missing=[]
for bank,rows in review['banks'].items():
 for q in rows:
  c=candidates[(q['rawSha256'],q['rawIndex'])]
  if c['marker']is None and not(bank=='reaction'and q['frame']==7):missing.append((bank,q['frame']))
print('MISSING WAIST MARKERS',missing,flush=True)
# Source-bound marker only: missing/occluded markers must never be replaced by a colored artifact automatically.
(B/'v245-missing-waist-markers.json').write_text(json.dumps(missing));assert not[q for q in missing if q[0]=='jump'],'Jump needs actual visible markers in everypose';#Otherstates keep authoredsheet-center root proposals, not inferred waist/hip.
neutral=review['banks']['reaction'][:4];offset=statistics.median((q['eye'][0]-candidates[(q['rawSha256'],q['rawIndex'])]['marker']['center'][0])/q['reference']for q in neutral if candidates[(q['rawSha256'],q['rawIndex'])]['marker'] is not None);shifts={};legs={}
for raw,mod in review['models'].items():
 source=[c for key,c in candidates.items()if key[0]==raw];contact=next((c for c in review['sourceContacts']if c['rows'][0]['rawSha256']==raw),None)
 guards=contact['rows'][:4]if contact and contact['name']=='reaction'else contact['rows'][4:6]if contact else[q for bank,rows in review['banks'].items()if bank.startswith('combo')or bank=='cast'for q in[rows[0],rows[-1]]if q['rawSha256']==raw]
 valid=[q for q in guards if candidates[(raw,q['rawIndex'])]['marker']is not None]
 if not valid:continue
 ref=mod['reference'];shifts[raw]=statistics.median(q['eye'][0]-offset*ref-candidates[(raw,q['rawIndex'])]['marker']['center'][0]for q in valid);legs[raw]=statistics.median(q['sole']-candidates[(raw,q['rawIndex'])]['marker']['center'][1]for q in valid)
s=(R/'app/src/main/assets/premium-art-data.js').read_text();start=s.index('window.DungeonPremiumArtData=')+len('window.DungeonPremiumArtData=');data,n=json.JSONDecoder().raw_decode(s[start:]);banks=data['costumes']['kael-aurora']['banks'];sources={k:'art/__qa-aurora-full191-'+k+'.png'for k in full};rootAudit=[]
for name,points in review['banks'].items():
 kind='movement'if name in['reaction','jump','dash']else'locomotion'if name in['walk','run']else'combat';m=full[kind];im=Image.open(m['source']).convert('RGBA');frames=[];bounds=[];spans=[(q['sole']-q['eye'][1])/q['reference']for q in points]if name in['walk','run']else[];contacts=[spans[0],spans[4]]if spans else[];tw=max(m['frames'][q['sourceFrame']]['rect'][2]for q in points);th=max(m['frames'][q['sourceFrame']]['rect'][3]for q in points);cv=Image.new('RGB',(tw*4,(th+40)*math.ceil(len(points)/4)),'#203345');dr=ImageDraw.Draw(cv)
 for i,q in enumerate(points):
  f=m['frames'][q['sourceFrame']];x,y,w,h=f['rect'];c=candidates[(q['rawSha256'],q['rawIndex'])];ref=q['reference'];py=q['sole'];mark=c['marker']
  if name in['walk','run']:
   px=q['eye'][0]-offset*ref
   if name=='run':
    phase=i/8;height=(contacts[0]+contacts[1])/2+(contacts[0]-contacts[1])/2*math.cos(2*math.pi*phase)+.018*math.sin(2*math.pi*phase)**2;py=q['eye'][1]+max(height,spans[i])*ref
   method='Existing unmodified register-anatomy-roots gait equation, onephysicalunit per source.'
  elif name=='reaction'and i==7:
   px=w*.5;method='Pronebody boundingcenter proposal; actualeyes/waistoccluded remainunknown, no detectorface used.'
  else:
   model=next(g for g in m['models']if g['rawSha256']==q['rawSha256']);cellwidth=Image.open(model['rawPath']).width/model['columns'];px=f['nominalOrigin'][0]+cellwidth/2-f['nativeBBox'][0]+10;method='Authored originalsheet cell-center translation PROPOSAL, not an asserted pelvis/waist coordinate. Source anatomy scale unchanged.'
   if name=='jump':
    assert mark is not None;px=mark['center'][0]+shifts[q['rawSha256']];method='Jump only: exact visible waistmarker + ownupright waist-to-ground span; no hiddenhip or head fitting.'
    t=math.sin(i/3*math.pi)**2;py=q['sole']*(1-t)+(mark['center'][1]+legs[q['rawSha256']])*t
  if name=='reaction'and i<4:px=q['eye'][0]-offset*ref
  frames.append([x,y,w,h,round(px,4),round(py,4),ref]);bounds.append(f['bounds']);rootAudit.append(dict(bank=name,index=i,rawSha256=q['rawSha256'],rawIndex=q['rawIndex'],root=[px,py],sourceReference=ref,sourceWaistMarker=mark,method=method,anatomyApproval=False));xx=i%4*tw;yy=i//4*(th+40);z=im.crop((x,y,x+w,y+h));cv.paste(z,(xx,yy+35),z);dr.text((xx+3,yy+3),f'{name}/{i} rootPROPOSAL ({px:.1f},{py:.1f})',fill='white')
  if mark:
   cx,cy=mark['center'];dr.ellipse((xx+cx-4,yy+35+cy-4,xx+cx+4,yy+35+cy+4),outline='cyan',width=2)
  dr.line((xx+px-7,yy+35+py,xx+px+7,yy+35+py),fill='orange',width=2)
 cv.save(D/f'{name}-root-proposals.png');banks[name]=dict(banks[name],frames=frames,reference=frames[0][6],src=sources[kind],bounds=bounds,soles=[q['sole']for q in points],authoredPivots=[[r[4],r[5]]for r in frames],bodyScale=1)
patched=s[:start]+json.dumps(data,separators=(',',':'))+s[start+n:];(B/'v245-private-premium.js').write_text(patched);report=dict(approved=False,productionIntegrated=False,scope='Private root PROPOSALS: jump uses actual visible waistmarkers; gait retains original authored eye/boot equation; otherstates keep originalsheet cellcenter translation, not a claimed pelvis/waist estimate. Occludedmarkers remainunknown. Review full64/roots/native/gaits/transitions before acceptance. No sourcebody/head fitting. Product unchanged.',models=full,bodyRootProposals=rootAudit,constantSourceShifts=shifts,constantSourceWaistToGround=legs,neutralEyeToWaistOffset=offset,banks=banks,sources=sources,productionPremiumSha256=hashlib.sha256(s.encode()).hexdigest());(B/'v245-private-banks.json').write_text(json.dumps(report,indent=2)+'\n');print('Built full64 sourcebound candidate roots, NOT source/anatomy acceptance. Offset',offset)
