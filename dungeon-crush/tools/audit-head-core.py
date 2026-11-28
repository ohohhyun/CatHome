#!/usr/bin/env python3
"""Source-pixel diagnostic for actual head size, with anchored masked matching.

Requires Pillow, numpy and opencv-python-headless. No source/runtimes are changed.
Low-confidence/estimated anchors require visual review, never automatic approval.
Use --controls to reproduce the actual valid/reported-defect/body-growth fixtures.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import cv2,numpy as np,json,statistics,concurrent.futures,argparse,hashlib,math
cv2.setNumThreads(1)
R=Path(__file__).resolve().parents[1];O=R/'build/previews/head-core';O.mkdir(parents=True,exist_ok=True)
V=json.load(open(R/'art-source/anatomy2206-review.json'));M={q.get('id'):q for q in json.load(open(R/'generated-art-sources.json'))['assets']}
MODE='all'
POLY=[[-18,-18],[-4,-18],[8,-12],[12,-2],[9,9],[1,17],[-9,18],[-20,11],[-25,0],[-24,-10]]
def check(id):
 l=V['looks'][id];ims={};sources={}
 fingerprint=hashlib.sha256(json.dumps(dict(mode=MODE,polygon=POLY,normalizedPaddingWorld=32,poses=[(name,[(q['sourceFrame'],q['reference'],q.get('eye'),q.get('face',{}).get('mouth')if q.get('face')else None)for q in ps])for name,ps in l['banks'].items()]),sort_keys=True).encode()).hexdigest()
 for kind in ['movement','locomotion','combat']:
  m=M[id+'-'+kind];p=R/m['originalFile'];assert hashlib.sha256(p.read_bytes()).hexdigest()==m['originalSha256'];ims[kind]=Image.open(p).convert('RGBA');sources[kind]=m['originalSha256']
 def cel(kind,q):
  x,y,w,h=M[id+'-'+kind]['cells'][q['sourceFrame']];im=ims[kind].crop((x,y,x+w,y+h));k=400/q['reference'];raw=np.array(im.resize((round(w*k),round(h*k)),Image.Resampling.LANCZOS));border=round(32*400/260);a=np.zeros((raw.shape[0]+border*2,raw.shape[1]+border*2,4),np.uint8);a[border:border+raw.shape[0],border:border+raw.shape[1]]=raw;rgb=a[:,:,:3].copy();rgb[a[:,:,3]<180]=96;return cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY),a,rgb,k,border
 q=l['banks']['reaction'][0];g,a,rgb,k,border=cel('movement',q);eye=np.array(q['eye'])*k+border;world=400/260;left=int(round(eye[0]-25*world));top=int(round(eye[1]-18*world));ww=round(37*world);hh=round(36*world);template=g[top:top+hh,left:left+ww];mask=np.zeros((hh,ww),np.uint8);points=np.round((np.array(POLY)+[25,18])*world).astype(np.int32);cv2.fillPoly(mask,[points],255);mask[a[top:top+hh,left:left+ww,3]<200]=0
 preview=rgb[top:top+hh,left:left+ww].copy();preview[mask==0]=[34,52,65];Image.fromarray(preview).resize((ww*6,hh*6)).save(O/(id+'-template.png'))
 eyeInTemplate=eye-np.array([left,top]);templates={};neutralFace=q['face'];nv=np.array(neutralFace['mouth'])-neutralFace['eye'];neutralAngle=math.degrees(math.atan2(nv[0],nv[1]));pad=max(ww,hh);padded=np.full((hh+pad*2,ww+pad*2),96,np.uint8);padded[pad:pad+hh,pad:pad+ww]=template;mp=np.zeros_like(padded);mp[pad:pad+hh,pad:pad+ww]=mask
 for angle in range(-180,180,15):
  templates[angle]=[]
  mat=cv2.getRotationMatrix2D((padded.shape[1]/2,padded.shape[0]/2),angle,1);tt=cv2.warpAffine(padded,mat,(padded.shape[1],padded.shape[0]),borderValue=96);mm=cv2.warpAffine(mp,mat,(padded.shape[1],padded.shape[0]),flags=cv2.INTER_NEAREST);ys,xs=np.nonzero(mm);x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1;tt=tt[y0:y1,x0:x1];mm=mm[y0:y1,x0:x1]
  anchor=mat[:,:2]@(eyeInTemplate+[pad,pad])+mat[:,2]-[x0,y0]
  for factor in np.arange(.7,1.401,.025):
   size=(round(tt.shape[1]*factor),round(tt.shape[0]*factor));templates[angle].append((float(factor),angle,cv2.resize(tt,size),cv2.resize(mm,size,interpolation=cv2.INTER_NEAREST),anchor*np.array(size)/[tt.shape[1],tt.shape[0]]))
 rows=[]
 for name,points in l['banks'].items():
  if MODE=='guards'and name not in ['combo0','combo1','combo2','cast']:continue
  for n in ([0,7]if MODE=='guards'else range(len(points))):
   q=l['banks'][name][n];kind='movement'if name in ['reaction','jump','dash']else'locomotion'if name in ['walk','run']else'combat';g,a,rgb,k,border=cel(kind,q);best=(-1,None,None,None,None);estimated=False;eye=q.get('eye')
   if not eye:
    estimated=True;h,w=a.shape[:2]
    if q.get('pose')and q['pose'][0][1]*k<(h-border*2)*.4:eye=q['pose'][0][:2]
    else:eye=[(a.shape[1]-border*2)/k*.5,(a.shape[0]-border*2)/k*.18]
   e=np.array(eye)*k+border;tolerance=(12 if estimated else 4)*world
   if q.get('face'):
    fv=np.array(q['face']['mouth'])-q['face']['eye'];angle=math.degrees(math.atan2(fv[0],fv[1]))-neutralAngle;center=round(angle/15)*15;angles=[int((center+delta+180)%360-180)for delta in [-45,-30,-15,0,15,30,45]]
   else:angles=[-45,-30,-15,0,15,30,45]
   candidates=[t for angle in angles for t in templates[angle]]
   for scale,angle,tt,mm,anchor in candidates:
    expected=e-anchor;x0=max(0,math.ceil(expected[0]-tolerance));y0=max(0,math.ceil(expected[1]-tolerance));right=min(g.shape[1]-tt.shape[1],math.floor(expected[0]+tolerance));bottom=min(g.shape[0]-tt.shape[0],math.floor(expected[1]+tolerance))
    if right<x0 or bottom<y0:continue
    roi=g[y0:bottom+tt.shape[0],x0:right+tt.shape[1]]
    match=cv2.matchTemplate(roi,tt,cv2.TM_CCOEFF_NORMED,mask=mm);values=np.nan_to_num(match,nan=-1,posinf=-1,neginf=-1);yy,xx=np.ogrid[:values.shape[0],:values.shape[1]];errors=np.hypot(xx+x0+anchor[0]-e[0],yy+y0+anchor[1]-e[1]);values[errors>tolerance]=-1;score=float(values.max())
    if score>best[0]:
     yy,xx=np.unravel_index(values.argmax(),values.shape);best=(score,scale,angle,[int(xx+x0),int(yy+y0),int(tt.shape[1]),int(tt.shape[0])],float(errors[yy,xx]/world))
   rows.append(dict(bank=name,frame=n,score=round(best[0],4),scale=round(best[1],4)if best[1]else None,angle=best[2],estimatedAnchor=estimated,reference=q['reference'],match=best[3],anchorErrorWorld=round(best[4],4)if best[4]is not None else None,maxAnchorErrorWorld=12 if estimated else 4,needsReview=estimated or best[0]<.75 or best[1]is None or not(.9<=round(best[1],4)<=1.1)))
 out=dict(id=id,version=3,mode=MODE,normalizedPaddingWorld=32,fingerprint=fingerprint,sourceSha256=sources,headCorePolygonWorld=POLY,method='Physical body stature held fixed; masked opaque head-core pixel comparison including close hair/helmet and face, excluding floating ornaments, 24 available rotations and 29 sizes; matching eye anchors must agree within four physical world pixels; estimated anchors require manual review. Eye-to-mouth distance is not a skull-size metric.',rows=rows);(O/(id+'.json')).write_text(json.dumps(out,indent=2));print(id,'review',sum(q['needsReview']for q in rows),'of',len(rows),'guards',[(q['bank'],q['frame'],q['scale'],q['score'])for q in rows if q['bank'].startswith('combo')or q['bank']=='cast'if q['frame']in [0,7]],flush=True);return out
def controls():
 cases=json.load(open(R/'tests/fixtures/anatomy2206/head-core-controls.json'))['controls'];results=[]
 for case in cases:
  id='control-'+case['id'];canon=case['canonical'];candidate=case['candidate']
  for kind,source in [('movement',canon),('locomotion',canon),('combat',candidate)]:
   im=Image.open(R/source['file']);M[id+'-'+kind]=dict(originalFile=source['file'],originalSha256=source['sha256'],cells=[[0,0,im.width,im.height]])
  def point(q):return dict(sourceFrame=0,reference=q['reference'],eye=q['eye'],face=dict(eye=q['eye'],mouth=q['mouth']))
  V['looks'][id]=dict(banks=dict(reaction=[point(canon)],combo0=[point(candidate)]));report=check(id);row=next(q for q in report['rows']if q['bank']=='combo0');headAccept=not row['needsReview'];bodyRatio=((candidate['sole']-candidate['eye'][1])/candidate['reference'])/((canon['sole']-canon['eye'][1])/canon['reference']);bodyAccept=.97<=bodyRatio<=1.03;accepted=headAccept and bodyAccept
  result=dict(id=case['id'],sourceSha256=report['sourceSha256'],head=row,bodyRatio=bodyRatio,headAccept=headAccept,bodyAccept=bodyAccept,accepted=accepted,expectedAccepted=case['expectedAccept']);results.append(result);assert headAccept==case['expectedHeadAccept'],result;assert bodyAccept==case['expectedBodyAccept'],result;assert accepted==case['expectedAccept'],result
 (O/'control-results.json').write_text(json.dumps(dict(passed=True,toolSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),cases=results),indent=2));print('PASS:',len(cases),'real source-pixel controls: valid head, reported big-head, whole-body growth, measured guard head growth, and complete heads near crop edges')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('looks',nargs='*');p.add_argument('--guards-only',action='store_true');p.add_argument('--controls',action='store_true');p.add_argument('--output',type=Path,default=O);args=p.parse_args();O=args.output;O.mkdir(parents=True,exist_ok=True);MODE='guards'if args.guards_only else'all'
 if args.controls:
  MODE='all';controls()
 else:
  ids=args.looks or list(V['looks'])
  with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:out=list(pool.map(check,ids))
  (O/'last-results.json').write_text(json.dumps(out,indent=2))
  print('Diagnostic only:',sum(r['needsReview']for q in out for r in q['rows']),'poses need source-pixel/manual review; this is not a release approval.')
