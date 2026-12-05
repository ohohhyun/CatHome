from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,sys
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=B/'v218-limb-review';D.mkdir(exist_ok=True);sys.path.insert(0,str(R/'tools'));from anatomy_gait_pixels import contact
j=json.load(open(B/'v212-full-source-audit.json'));m=json.load(open(B/'v212-full-models.json'))['models']['locomotion'];im=Image.open(m['source']).convert('RGBA')
rois={
'walk':[
[[210,390,267,457],[6,370,82,457]],[[110,395,187,458],[5,345,63,433]],[[8,395,90,459],[125,375,230,449]],[[5,375,73,466],[170,390,272,466]],
[[5,350,73,453],[200,390,288,453]],[[5,340,66,434],[125,390,210,454]],[[130,375,220,440],[5,390,96,452]],[[200,390,287,457],[4,360,76,457]]],
'run':[
[[350,360,444,439],[20,320,87,439]],[[195,355,300,434],[70,260,142,360]],[[30,310,112,423],[285,280,375,380]],[[70,260,144,360],[365,365,458,439]],
[[15,340,90,445],[355,365,448,445]],[[65,270,145,370],[205,370,315,451]],[[280,285,365,385],[40,340,122,450]],[[350,375,448,456],[75,280,147,374]]]
};rows=[]
for bank in ['walk','run']:
 for q,pair in zip(j['banks'][bank],rois[bank]):
  f=m['frames'][q['sourceFrame']];x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));digest=hashlib.sha256(z.tobytes()).hexdigest();p=D/f'{bank}-{q["frame"]}.png';z.save(p);assert all(0<=l<r<=w and 0<=t<b<=h for l,t,r,b in pair),(bank,q['frame'],w,h,pair)
  proof=dict(reviewed=False,legIdentityReviewed=False,phase=q['frame'],rawSha256=q['rawSha256'],rawIndex=q['rawIndex'],width=w,height=h,reference=round(q['reference'],6),sourceCellPixelSha256=digest,nearBootRegions=[pair[0]],farBootRegions=[pair[1]],note='MANUAL PROPOSAL: trace persistent brighter camera-near right armoured leg and cooler/shadowed farleft leg through visible hip/thigh crossings. Whole16 native figures/current144video frames already viewed; these exact toe/heel ROIs still need specific review. Not inferred from which silhouette leads; not stride/anatomy/sourceapproval.')
  sample=dict(kind=bank,phase=q['frame'],rawSha256=q['rawSha256'],rawIndex=q['rawIndex'],width=w,height=h,reference=round(q['reference'],6),file=str(p),pngSha256=hashlib.sha256(p.read_bytes()).hexdigest(),review=proof);test=dict(sample,review=dict(proof,reviewed=True,legIdentityReviewed=True));sample['proposedContact']=contact(z.tobytes(),test);rows.append(sample)
for n in range(4):
 subset=rows[n*4:n*4+4];tw=max(r['width']for r in subset);top=min(min(v[1]for side in ['nearBootRegions','farBootRegions']for v in r['review'][side])for r in subset);th=max(r['height']for r in subset)-top;cv=Image.new('RGB',(tw*4,th+65),'#203345');d=ImageDraw.Draw(cv)
 for i,r in enumerate(subset):
  z=Image.open(r['file']).convert('RGBA');c=z.crop((0,top,z.width,z.height));xx=i*tw;cv.paste(c,(xx,65),c);d.text((xx+3,3),f'{r["kind"]}/{r["phase"]} NEARgreen FARorange',fill='white');d.text((xx+3,19),f'sourceROI PROPOSED; sourceunit{r["reference"]}',fill='white');d.text((xx+3,36),str({k:round(v,1)for k,v in r['proposedContact'].items()if isinstance(v,(int,float))}),fill='white')
  for side,col in [('nearBootRegions','lime'),('farBootRegions','orange')]:
   for l,t,rr,b in r['review'][side]:d.rectangle((xx+l,65+t-top,xx+rr-1,65+b-top-1),outline=col,width=1)
 cv.save(D/f'limb-rois-{n}.png')
(B/'v218-limb-proposals.json').write_text(json.dumps(dict(approved=False,rows=rows,scope='16 source-bound near/far boot region proposals. Manual exactpixel inspection required before canonical limb predicate; whole anatomy/stride/root approval separate.'),indent=2)+'\n');print('Prepared16exactnative limb regions; notapproved,4pages need inspection.')
