from pathlib import Path
from PIL import Image,ImageDraw
import json,hashlib,sys,copy
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');D=Path('/dev/shm/dungeon-crush-2206/v252-run-limbs');D.mkdir(parents=True,exist_ok=True);old=json.load(open(B/'v218-limb-identity-reviewed.json'));a=json.load(open(B/'v244-full-source-audit.json'));m=json.load(open(B/'v243-full-models.json'))['models']['locomotion'];im=Image.open(m['source']).convert('RGBA');rows=[];sys.path.insert(0,str(R/'tools'));from anatomy_gait_pixels import contact
for i,q in enumerate(a['banks']['run']):
 f=m['frames'][q['sourceFrame']];x,y,w,h=f['rect'];z=im.crop((x,y,x+w,y+h));p=D/f'run-{i}.png';z.save(p);before=next(r for r in old['samples']if r['kind']=='run'and r['phase']==i);proof=copy.deepcopy(before['review']);proof.update(reviewed=False,legIdentityReviewed=False,sourceCellPixelSha256=hashlib.sha256(z.tobytes()).hexdigest(),rawSha256=q['rawSha256'],rawIndex=q['rawIndex'],width=w,height=h,reference=round(q['reference'],6),note='New source: only proposed QA selection ROIs mapped from older outline size; not a source landmark or body edit. Actual brightnear/darkfar leg must be retraced and toe/heel extents reviewed.')
 for key in ['nearBootRegions','farBootRegions']:proof[key]=[[max(0,round(l*w/before['width'])),max(0,round(t*h/before['height'])),min(w,round(r*w/before['width'])),min(h,round(b*h/before['height']))]for l,t,r,b in before['review'][key]]
 if i==5:proof['farBootRegions'][0][2]=w-3
 row=dict(kind='run',phase=i,rawSha256=q['rawSha256'],rawIndex=q['rawIndex'],width=w,height=h,reference=round(q['reference'],6),file=str(p),pngSha256=hashlib.sha256(p.read_bytes()).hexdigest(),review=proof);rows.append(row);test=copy.deepcopy(row);test['review'].update(reviewed=True,legIdentityReviewed=True)
 try:row['contactProposal']=contact(z.tobytes(),test)
 except ValueError as e:row['proposalError']=str(e)
for k in range(2):
 subset=rows[k*4:k*4+4];tw=max(q['width']for q in subset);top=min(min(t for l,t,r,b in q['review'][side])for q in subset for side in ['nearBootRegions','farBootRegions']);th=max(q['height']for q in subset)-top;cv=Image.new('RGB',(tw*4,th+85),'#203345');dr=ImageDraw.Draw(cv)
 for j,q in enumerate(subset):
  z=Image.open(q['file']).convert('RGBA');xx=j*tw;cv.paste(z.crop((0,top,z.width,z.height)),(xx,85),z.crop((0,top,z.width,z.height)));dr.text((xx+3,3),f'run{q["phase"]} NEARgreen FARorange proposal',fill='white');dr.text((xx+3,20),str(q.get('contactProposal',q.get('proposalError')))[:65],fill='white');dr.text((xx+3,37),f'native{q["width"]}x{q["height"]} top{top}',fill='white')
  for side,col in [('nearBootRegions','lime'),('farBootRegions','orange')]:
   for l,t,r,b in q['review'][side]:dr.rectangle((xx+l,85+t-top,xx+r-1,85+b-top-1),outline=col,width=1)
 cv.save(D/f'boot-page-{k}.png')
(B/'v252-run-limb-proposals.json').write_text(json.dumps(dict(approved=False,rows=rows),indent=2)+'\n');print('New source8limb proposals only; actual nativeROI/identity review required.')
