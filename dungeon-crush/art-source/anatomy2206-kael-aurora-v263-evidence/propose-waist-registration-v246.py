from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,copy,cv2,numpy as np,statistics,math
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v246-waist-registration');D.mkdir(parents=True,exist_ok=True);cfg=copy.deepcopy(json.load(open(B/'v245-private-banks.json')));audit=json.load(open(B/'v244-full-source-audit.json'));parts=json.load(open(B/'v243-selected-models.json'));allpoints={};anchors={};manual={('reaction',0):[150.5,221],('reaction',3):[147.1,218],('combo0',0):[150,221],('combo0',6):[154,222],('combo0',7):[150,220],('combo1',3):[156.5,239],('combo2',6):[145,230],('cast',0):[156.3,221.1],('cast',6):[154,242],('cast',7):[154,224]};estimated={('reaction',6):[170,210],('combo1',1):[155,245],('combo1',2):[180,238]}
def marker(z):
 aa=np.asarray(z);h,w=aa.shape[:2];hsv=cv2.cvtColor(aa[:,:,:3],cv2.COLOR_RGB2HSV);mask=((hsv[:,:,0]>=38)&(hsv[:,:,0]<=100)&(hsv[:,:,1]>70)&(aa[:,:,3]>200)).astype('uint8');mask[:round(h*.3)]=0;mask[round(h*.72):]=0;_,_,stats,cent=cv2.connectedComponentsWithStats(mask,8)
 if len(stats)<2:return None
 k=max(range(1,len(stats)),key=lambda k:stats[k][4])
 if stats[k][4]<8:return None
 return cent[k].tolist()
def add(q,f,z,bank=None,index=None):
 key=(q['rawSha256'],q['rawIndex']);digest=hashlib.sha256(z.tobytes()).hexdigest();allpoints[key]=dict(point=q,frame=f,image=z,pixels=digest)
 if bank=='reaction'and index==7:return
 pair=(bank,index);xy=manual.get(pair)or estimated.get(pair)or marker(z)
 if xy is None:raise ValueError(('Unresolvedactualwaist proposal',pair,key))
 if pair in estimated:typ='AUTHORED OCCLUDED horizontalwaistaxis estimate';actual=False;reason='Waist ornament occluded by actual hand/weapon. Authored axis at projected waist, uncertainty +/-8nativepixels. NOT a measured/internalpelvis coordinate, not an eye fallback; must pass actual transition and native visual review.'
 elif pair in manual:typ='Manual visible front-waist ornament/casing axis';actual=True;reason='Exact native4x view: tiny differentlylit emeraldfragment or visible goldfrontcasing; Xaxis on the SAME frontwaist ornament. CoordinateY locates visible surface only, never an asserted hipjoint. Not auto green detection.'
 else:typ='Automatic emeraldcentroid PROPOSAL';actual=False;reason='Needs actual native semantic approval: iridescentcapeblade components can be false. No automaticsource/anatomy approval.'
 x,y=xy;assert 0<=x<z.width and 0<=y<z.height and z.getpixel((round(x),round(y)))[3]>200,(bank,index,xy,'notopaque')
 anchors[key]=dict(rawSha256=q['rawSha256'],rawIndex=q['rawIndex'],sourceCellPixelSha256=digest,width=z.width,height=z.height,xy=xy,type=typ,actualSurfaceMeasurement=actual,reviewed=False,anatomyApproval=False,reason=reason)
for part,contact in zip(parts,audit['sourceContacts']):
 assert part['name']==contact['name']
 if part['name'] not in ['reaction','dash','jump']:continue
 m=part['model'];im=Image.open(m['source']).convert('RGBA');sourceRows=contact['rows'] if part['name']=='reaction' else contact['rows'][4:6]
 for q in sourceRows:
  f=m['frames'][q['sourceFrame']];x,y,w,h=f['rect'];bank='reaction'if part['name']=='reaction'else None;add(q,f,im.crop((x,y,x+w,y+h)),bank,q['frame']if bank else None)
# Active annotation labels supersede source-guard-only proposals for missing fragments/casings.
for bank,points in audit['banks'].items():
 if bank in ['walk','run']:continue
 kind='movement'if bank in ['reaction','jump','dash']else'combat';m=cfg['models'][kind];im=Image.open(m['source']).convert('RGBA')
 for i,q in enumerate(points):
  f=m['frames'][q['sourceFrame']];x,y,w,h=f['rect'];add(q,f,im.crop((x,y,x+w,y+h)),bank,i)
# Preserve the already verified gait/idle neutral horizontal axis. No size/head fitting.
offset=cfg['neutralEyeToWaistOffset'];shifts={};guardproof=[]
for raw in {q['rawSha256']for bank,pts in audit['banks'].items()if bank not in ['walk','run']for q in pts}:
 contact=next((c for c in audit['sourceContacts']if c['rows'][0]['rawSha256']==raw),None)
 if contact:
  guards=contact['rows'][:4]if contact['name']=='reaction'else contact['rows'][4:6]
 else:guards=next([pts[0],pts[-1]]for bank,pts in audit['banks'].items()if bank in ['combo0','combo1','combo2','cast']and pts[0]['rawSha256']==raw)
 values=[]
 for q in guards:
  a=anchors[(raw,q['rawIndex'])];values.append(q['eye'][0]-offset*q['reference']-a['xy'][0]);guardproof.append(dict(rawSha256=raw,rawIndex=q['rawIndex'],actualSourceEye=q['eye'],waistProposal=a,reference=q['reference']))
 shifts[raw]=statistics.median(values)
roots=[]
for bank,points in audit['banks'].items():
 if bank in ['walk','run']:continue
 m=cfg['models']['movement'if bank in ['reaction','jump','dash']else'combat'];tw=max(m['frames'][q['sourceFrame']]['rect'][2]for q in points);th=max(m['frames'][q['sourceFrame']]['rect'][3]for q in points);cv=Image.new('RGB',(tw*4,(th+55)*math.ceil(len(points)/4)),'#203345');dr=ImageDraw.Draw(cv)
 for i,q in enumerate(points):
  r=cfg['banks'][bank]['frames'][i];key=(q['rawSha256'],q['rawIndex']);a=anchors.get(key);old=list(r)
  if bank=='reaction'and i<4:method='Unchanged exact idle eye axis; no new per-frame scale.'
  elif bank=='reaction'and i==7:method='Unchanged explicit prone bboxhorizontalcenter/actualboot169, eyes and waist remain unknown.'
  else:r[4]=round(a['xy'][0]+shifts[q['rawSha256']],4);method='Actual sourcefrontwaist horizontalanchor proposal + ONE ownuprightguard cliptranslation. No eye/root switching inside clip; three occluded estimates explicitly labelled. Ground/physicalscale unchanged.'
  roots.append(dict(bank=bank,index=i,oldFrame=old,newFrame=list(r),anchor=a,method=method,approved=False));f=m['frames'][q['sourceFrame']];x,y,w,h=f['rect'];z=Image.open(m['source']).convert('RGBA').crop((x,y,x+w,y+h));xx=i%4*tw;yy=i//4*(th+55);cv.paste(z,(xx,yy+55),z);dr.text((xx+3,yy+3),f'{bank}/{i} rootX {old[4]:.1f}->{r[4]:.1f} PROPOSED',fill='white')
  if a:
   ax,ay=a['xy'];color='magenta'if 'OCCLUDED'in a['type']else'yellow'if a['actualSurfaceMeasurement']else'cyan';dr.ellipse((xx+ax-5,yy+55+ay-5,xx+ax+5,yy+55+ay+5),outline=color,width=2);dr.text((xx+3,yy+20),a['type'][:58],fill=color)
  else:dr.text((xx+3,yy+20),'Actualwaist/eyes UNKNOWN, no inventedlandmark',fill='magenta')
  dr.line((xx+r[4],yy+40,xx+r[4],yy+55+h),fill='#d59944',width=1)
 cfg['banks'][bank]['authoredPivots']=[[r[4],r[5]]for r in cfg['banks'][bank]['frames']];cv.save(D/f'{bank}-frontwaist-proposals.png')
s=(R/'app/src/main/assets/premium-art-data.js').read_text();start=s.index('window.DungeonPremiumArtData=')+len('window.DungeonPremiumArtData=');data,n=json.JSONDecoder().raw_decode(s[start:]);data['costumes']['kael-aurora']['banks']=cfg['banks'];(B/'v246-private-premium.js').write_text(s[:start]+json.dumps(data,separators=(',',':'))+s[start+n:]);cfg.update(approved=False,productionIntegrated=False,scope='WAIST ROOT PROPOSALS only, not source/anatomy acceptance. 11newmanual actualsurface axes,3explicit occluded authored estimates; all automaticcentroids need native semanticreview. ONE ownupright sourceoffset, unchanged physicalunit/ground/verifiedgait+idle/prone. Not internalpelvis labels.',frontWaistAnchors=list(anchors.values()),guardTranslations=shifts,guardProof=guardproof,waistRootProposals=roots);(B/'v246-private-banks.json').write_text(json.dumps(cfg,indent=2)+'\n');print('Built new48nonloc root proposals with explicit actualsurface/occluded semantics; notapproved. No product/source pixels changed.')
