from pathlib import Path
from PIL import Image
import json, hashlib, shutil
from datetime import datetime, timezone

B=Path('/workspace/work/polish2206')
R=Path('/workspace/work/CatHome/dungeon-crush')
P=Path('/dev/shm/dungeon-crush-2206/previews/aria-dash-v292')
Q=Path('/dev/shm/dungeon-crush-2206/aria-promotion-v301')
E=R/'art-source/anatomy2206-aria-v288-evidence'
RAM=Path('/dev/shm/dungeon-crush-2206')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def keep(source,name=None):
    source=Path(source);target=E/(name or source.name)
    if target.exists():assert sha(source)==sha(target),(source,target)
    else:shutil.copyfile(source,target)
    return str(target.relative_to(R))
def raster(source,name):
    im=Image.open(source).convert('RGBA');target=E/name
    assert not target.exists()
    im.save(target,'WEBP',lossless=True,exact=True,method=4)
    assert Image.open(target).convert('RGBA').tobytes()==im.tobytes()
    return dict(file=str(target.relative_to(R)),sha256=sha(target),width=im.width,height=im.height,rgbaSha256=hashlib.sha256(im.tobytes()).hexdigest(),sourcePNG=str(source),sourcePNGSha256=sha(source),losslessNativePixels=True)

assert 'all544 cache tiles preserve native source dimensions' in (B/'v305-aria-native-render.log').read_text()
for name in ['v304-premium-rendering.log','v304-stability-final.log','v304-generated.log','v308-display-quality-integrated.log']:
    assert 'PASS' in (B/name).read_text(),name
assert '0 reference changes; 36 looks' in (B/'v304-density.log').read_text()
assert 'PASS real native hero cell retention' in (B/'v308-display-quality-integrated.log').read_text()
assert 'rin/combo2/7 actual skull pixels' in (B/'v307-global-anatomy.log').read_text()
for name in ['v300-render.log','v304-movement.log','v304-premium-art.log','v304-premium-rendering.log','v304-display-quality.log','v304-display-quality-final.log','v304-native-cache.log','v304-generated.log','v304-stability.log','v304-stability-final.log','v304-density.log','v305-aria-native-render.log','v307-global-anatomy.log','v308-display-quality-integrated.log','v305-source-hash-verification.json','v305-source-records.json','v303-cache-patch.json','prepare-aria-promotion-v301.py','patch-native-cache-v303.py','verify-aria-native-v305.cjs','verify-aria-dash-native-v300.cjs','verify-source-records-v305.py','review-aria-videos-v298.py','review-aria-heads-v299.py','v292-aria-movement-model.json','v292-aria-movement-annotations.json']:
    keep(B/name)
keep(RAM/'v305-aria-native-render/audit.json','native-render-544-audit.json')
keep(RAM/'v300-aria-dash-native/audit.json','unclipped-dash-8-audit.json')
keep(P/'build/previews/native-hero-cache-audit.json','native-hero-cache-audit.json')
keep(P/'build/previews/display-density-audit.json','display-density-audit.json')
keep(RAM/'v298-aria-video-review/index.json','manual-video-review-index.json')
keep(RAM/'v299-aria-head-pairs/index.json','manual-head-review-index.json')
crop=RAM/'v306-aria-live-crops/index.json';j=json.load(open(crop));j.update(reviewed=True,scope='All45 actual normal-engine captured crops viewed at native resolution, four pages; posture, costume, boots/staff/head/body consistency. Distinct poses, not45 continuous movie frames. Continuous walk/run/dodge reviewed separately. No other-look or release approval.');crop.write_text(json.dumps(j,indent=2)+'\n');keep(crop,'manual-action-crop-index.json')
boards=[]
for i in range(3):boards.append(raster(RAM/f'v299-aria-head-pairs/head-pairs-{i}.png',f'current-head-pairs-{i}.webp'))
for i in range(4):boards.append(raster(RAM/f'v306-aria-live-crops/board-{i}.png',f'actual-action-crops-{i}.webp'))
boards.append(raster(RAM/'v300-aria-dash-native/dash-desktop-dpr2.png','unclipped-dash-dpr2.webp'))
core=json.load(open(E/'corrected-head-core.json'));flags=[x for x in core['rows']if x['needsReview']];assert len(flags)==27
manifest=json.load(open(Q/'generated-art-sources.json'));sources=[q for q in manifest['assets']if q.get('id')in ['aria-movement','aria-locomotion','aria-combat']];assert len(sources)==3
look=json.load(open(Q/'art-source/anatomy2206-review.json'))['looks']['aria'];assert sum(map(len,look['banks'].values()))==68
plan=json.load(open(B/'v301-promotion-plan.json'))
for q in plan['preparedFiles']:assert sha(Q/q['file'])==q['sha256']
for q in plan['assets']+plan['probes']:assert sha(P/q['file'])==q['sha256']
report=dict(version=1,updatedAt=datetime.now(timezone.utc).isoformat(),approvedSelectedAriaSourceParts=True,productionIntegrated=False,releaseApproved=False,scope='Only basicAria68 gameplay source poses and their independent upright source units are accepted. Actual original figures, fixed-physical head pairs, native boots/weapon support and continuous input reviewed. Shared bounded cache improvement is separately tested. Other33 whole-look source quality, selection art, full final suite/native/hardware/release remain unapproved.',heightCm=160,sourceBindings=sources,clipCalibration=look['clipCalibration'],manualHeadDispositions=[dict(**x,manualDisposition='Accepted for the selected source pose after native full figure and fixed physical head comparison. Low-correlation expression/angle/hair uncertainty retained; no replacement numeric score or automatic pass.',evidence='manual-head-review-index.json')for x in flags],sourceReview=dict(nativeFigures=68,priorCompleteFiguresReviewRetained=True,currentChangedDash4PlusUnusedGuardsReviewed=True,authoredRootSemantics='Source pose anchors are authored registration axes, not hidden internal pelvis measurements. Dash keeps prior raw-canvas X axes under exact relayout; independently reviewed actual boot Y and unused upright8 density.',strictScopedAnatomy='v294-scoped-anatomy.log',originalFailurePreserved='v287-scoped-anatomy.log',thresholdsUnchanged=True),rendering=dict(currentExactNativeDraws=544,profiles=4,directions=2,poses=68,allNativeCacheTiles=True,oneBodyUniformPhysicalScaleImmutableActor=True,evidence='native-render-544-audit.json',unclippedDashEvidence='unclipped-dash-8-audit.json'),normalInputs=dict(actualActionsSamples=140,actualCapturedPoses=45,allCapturedPosesViewed=True,walkSamples=363,runSamples=343,dodgeSamples=307,dodgeAll4BothDirections=True,walkMeans=json.load(open(E/'walk-audit.json'))['means'],runMeans=json.load(open(E/'run-audit.json'))['means'],nativeContinuousFramesReviewed=172,videoReview='manual-video-review-index.json',notes='Actual UI and joystick/keyboard engine controls. Action skill scenario alone uses level100 and a far enemy fixture; no direct pose/progress injection. Walking feet sometimes hidden behind town foreground; native source/alpha tests provide independent support evidence. No audio/hardware claim.'),cache=dict(geometrySourceSaveTimingUnchanged=True,basicAndPaidHeroOnly=True,normalNativeAnd32MiBReductionRecovery=True,fourBasicAndFourPaidBudgetPass=True,existingDisplayQualityCIIncludesNewRegression=True,evidence='native-hero-cache-audit.json',first64MiBFixtureFailurePreserved='v304-display-quality.log',fixtureCorrection='Constrained80MiB fits six pinned neutral sources plus high-quality active banks; still caps initial combat to exercise unchanged delayed/rapid atomic reload assertions. Product memory budgets and assertion thresholds unchanged.'),globalBlockers=dict(anatomy='Unchanged Rin basic combo2/7 scale0.9 confidence0.7468 still fails original whole-roster assertion.',gaitFailedRows=6,gaitScope='RinLunar walk/run both directions; ElianAurora run both directions. This is a gait audit, not total game defect count.',otherWholeLookSources=33,remainingPaidHDSelection=24,nativeAndPhysicalHardwarePending=True,newAPK=False),boards=boards)
output=R/'art-source/anatomy2206-aria-source-approval-v301.json';assert not output.exists();output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
plan.update(approvedForProduction=True,releaseApproved=False,scope='Qualified scoped patch only: basicAria68 native gameplay poses plus bounded basic/paid hero pixel cache. Other35 runtime bank data unchanged; other33 whole-look source quality and final release remain unapproved.')
plan['sharedCachePolicy']['validated']=True
(B/'v301-promotion-plan.json').write_text(json.dumps(plan,indent=2)+'\n');keep(B/'v301-promotion-plan.json','qualified-promotion-plan.json')
index=dict(approvedSelectedSources=True,productionIntegrated=False,releaseApproved=False,scope='Selected Aria68 source approval and bounded shared cache tests only. Historical failed attempts retained; whole game remains blocked.',boards=boards,evidence=[dict(file=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size)for p in sorted(E.iterdir())if p.name!='retention-index.json'])
(E/'retention-index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n');print('Retained current sources/audits/manual evidence and scoped approval; not yet promoted, release blocked.')
