from pathlib import Path
from PIL import Image
import json,hashlib,sys,copy
B=Path('/workspace/work/polish2206');R=Path('/workspace/work/CatHome/dungeon-crush');sys.path.insert(0,str(R/'tools'));from anatomy_gait_pixels import contact,opposite_contacts,running_cycle
j=json.load(open(B/'v218-limb-proposals.json'));rows=j['rows'];out={};proofs=[]
for row in rows:
 z=Image.open(row['file']).convert('RGBA');assert (z.width,z.height)==(row['width'],row['height']);assert hashlib.sha256(z.tobytes()).hexdigest()==row['review']['sourceCellPixelSha256'];q=copy.deepcopy(row);q['review'].update(reviewed=True,legIdentityReviewed=True,note='Viewed all16 complete native figures, current144 actual video frames, all4 final exact boot-ROI pages. Persistent bright camera-near right armour vs cooler farleft armour traced through hip/thigh overlaps; source identities near0/1front2..5rear6/7front. Corrected manualphase3 ROI label typo after direct native brightrear/darkfront inspection; prior falseproposal preserved and rejected by same canonical predicate. This accepts limb identity/boot labels only, not stride, torso/head anatomy, roots, or release.');pt=contact(z.tobytes(),q);out.setdefault(q['kind'],[]).append(pt);proofs.append(q)
for bank in ['walk','run']:
 opposite_contacts([out[bank][0],out[bank][4]])
 # Same limb order/load conditions are checked for both; this does not assert walking flight.
 running_cycle(out[bank])
wrong=json.load(open(B/'v218-limb-before-phase3-label-correction.json'));bad=[]
for row in wrong['rows']:
 if row['kind']!='run':continue
 z=Image.open(row['file']).convert('RGBA');q=copy.deepcopy(row);q['review'].update(reviewed=True,legIdentityReviewed=True);bad.append(contact(z.tobytes(),q))
try:running_cycle(bad)
except ValueError as e:assert 'out of phase' in str(e);negative=str(e)
else:raise AssertionError('Actual wrong manual phase3 near/far assignment must fail')
for row in proofs:
 z=Image.open(row['file']).convert('RGBA');q=copy.deepcopy(row);q['review']['sourceCellPixelSha256']='0'*64
 try:contact(z.tobytes(),q)
 except ValueError as e:assert 'exact source pixels' in str(e)
 else:raise AssertionError('Stale source accepted')
report=dict(passed=True,sourceAnatomyApproved=False,releaseApproved=False,scope='Source-bound near/far limb identity and actual foot-pixel labels only, all16 current walk/run poses. Existing predicate unmodified; oneconstant independent upright unit per raw, rounded6 for native evidence. Does NOT approve stride/body geometry/head/roots/wholeanimation.',fourFinalRoiPagesViewed=True,all16NativeFiguresViewed=True,current144NativeVideoFramesViewed=True,walkAndRunOppositeContacts=True,eightPhaseOrderAndLoadPassed=True,negativeActualWrongPhase3LabelRejected=negative,staleSourceLabelsRejected=True,samples=proofs,contacts=out)
(B/'v218-limb-identity-reviewed.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS16 real source limb identities/loads/chronology, both oppositecontacts; actual mislabelled phase3 and stale source evidence rejected. Not whole-art approval.')
