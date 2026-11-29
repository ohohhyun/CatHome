#!/usr/bin/env python3
"""Import native sprite pixel density without fitting a body to facial appearance.

Unchanged raw source pixels retain the established physical scale. Newly authored
neutral/combat/jump/dash sources use actual upright eye-to-boot measurements.
Unreferenced new sources require an explicit, reviewed physical-density record.
Head shape/size checks remain independent and can reject any of these sources.
"""
from pathlib import Path
import argparse, json, statistics, subprocess, hashlib
ROOT=Path(__file__).resolve().parents[1]
SNAPSHOT=ROOT/'art-source/anatomy2206-physical-density.json'
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def state():
    a=ROOT/'app/src/main/assets';f=a/'actors.js';text=f.read_text();start=text.index('const DATA=')+len('const DATA=');d,n=json.JSONDecoder().raw_decode(text[start:]);pf=a/'premium-art-data.js';prefix,payload=pf.read_text().split('window.DungeonPremiumArtData=',1)
    return f,text,start,n,d,pf,prefix,json.loads(payload.strip().removesuffix(';'))
def banks(d,p,id,look):return d['heroes'][look['cls']]if '-'not in id else p['costumes'][id]['banks']
def kind(bank):return 'locomotion'if bank in ['walk','run']else'movement'if bank in ['reaction','jump','dash']else'combat'
def scale_map(manifest,id,bank):return {q['sha256']:q.get('uniformResolutionScale',1)for q in manifest[id+'-'+kind(bank)]['rawGeneratorSources']}
def snapshot():
    if SNAPSHOT.exists():raise ValueError('Existing physical-density baseline is immutable; do not silently replace it')
    _,_,_,_,d,_,_,p=state();v=read(ROOT/'art-source/anatomy2206-review.json');m={q.get('id'):q for q in read(ROOT/'generated-art-sources.json')['assets']};rows=[]
    for id,look in v['looks'].items():
        b=banks(d,p,id,look)
        for name,points in look['banks'].items():
            scales=scale_map(m,id,name)
            for sha in {q['rawSha256']for q in points}:
                refs={b[name]['frames'][q['frame']][-1]for q in points if q['rawSha256']==sha};assert len(refs)==1
                rows.append(dict(look=id,bank=name,rawSha256=sha,uniformResolutionScale=scales[sha],reference=refs.pop()))
    strides=[{name:d['heroes'][cls][name]['stride']for name in ['walk','run']}for cls in range(6)]
    source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    tracked_sources=['app/src/main/assets/actors.js','app/src/main/assets/premium-art-data.js','generated-art-sources.json','art-source/anatomy2206-review.json']
    if subprocess.run(['git','diff','--quiet','HEAD','--',*tracked_sources],cwd=ROOT).returncode:raise ValueError('Commit source banks and landmark evidence before creating the immutable physical-density baseline')
    write(SNAPSHOT,dict(version=1,anatomyApproved=False,sourceCommit=source_commit,purpose='Preserve established world units when neutral art changes; this does not approve old head/body artwork or bypass independent anatomy checks.',strides=strides,entries=rows));print('Saved',len(rows),'physical source-density records')
def verified_override(look_id, bank, raw_sha, record, model, eye_ratio):
    if not record.get('reviewed') or not isinstance(record.get('standingReferenceEvidence'), dict):
        raise ValueError(f'{look_id}/{bank}: a reviewed upright source record is required')
    evidence = record['standingReferenceEvidence']
    path = (ROOT / evidence['file']).resolve()
    if not path.is_relative_to((ROOT/'art-source/anatomy2206-calibration-probes').resolve()):
        raise ValueError('Standing calibration must use its recorded source probe')
    if evidence.get('rawSha256') != raw_sha or hashlib.sha256(path.read_bytes()).hexdigest() != evidence['sha256']:
        raise ValueError('Standing calibration does not match its actual source PNG')
    if evidence['rawIndex'] not in (model.get('standingProbeIndices') or []):
        raise ValueError('The source has no explicit upright calibration frame')
    boot_record = read(ROOT/'art-source/anatomy2206-boot-regions.json')['sources'].get(raw_sha, {})
    if boot_record.get('id') != look_id or boot_record.get('bank') != bank:
        raise ValueError('Standing calibration belongs to a different source look/bank')
    boot = boot_record.get('frames', {}).get(str(evidence['rawIndex']), {})
    if not boot.get('reviewed') or boot.get('sourceCellPixelSha256') != evidence['sourceCellPixelSha256'] or boot.get('sole') != evidence['sole']:
        raise ValueError('Standing calibration needs matching actual boot-pixel evidence')
    probe = next((point for point in model.get('probes', []) if point['index'] == evidence['rawIndex']), None)
    if not probe or probe['sole'] != evidence['sole'] or len(probe['eye']) != 2 or len(evidence['eye']) != 2 or any(abs(a-b) > .000001 for a,b in zip(probe['eye'], evidence['eye'])):
        raise ValueError('Standing calibration does not match the recorded source landmarks')
    reference = round((evidence['sole'] - evidence['eye'][1]) / eye_ratio, 6)
    if reference <= 80 or abs(reference - record['reference']) > .000001:
        raise ValueError('Standing reference is inconsistent with the measured eye-to-boot span')
    return reference

def normalize(apply,check=False):
    f,text,start,n,d,pf,prefix,p=state();v=read(ROOT/'art-source/anatomy2206-review.json');m={q.get('id'):q for q in read(ROOT/'generated-art-sources.json')['assets']};s=read(SNAPSHOT);frozen={(q['look'],q['bank'],q['rawSha256']):q for q in s['entries']};overrides=read(ROOT/'art-source/anatomy2206-density-overrides.json')if(ROOT/'art-source/anatomy2206-density-overrides.json').exists()else{};results=[];changes=[]
    for id,look in v['looks'].items():
        b=banks(d,p,id,look);out=[]
        for name,points in look['banks'].items():
            scales=scale_map(m,id,name)
            for sha in {q['rawSha256']for q in points}:
                original=v['models'][sha]['reference'];old=frozen.get((id,name,sha));subset=[q for q in points if q['rawSha256']==sha];retained=old is not None
                if retained:
                    reference=round(old['reference']*scales[sha]/old['uniformResolutionScale'],6);policy='retained-native-source-density'
                elif overrides.get(id,{}).get(name,{}).get(sha):
                    reference=verified_override(id,name,sha,overrides[id][name][sha],v['models'][sha],v['commonEyeRatio']);policy='reviewed-standing-source-reference'
                elif name=='reaction'and any(q['frame']==0 and q.get('eye')for q in subset):
                    neutral=next(q for q in subset if q['frame']==0);reference=round((neutral['sole']-neutral['eye'][1])/v['commonEyeRatio'],6);policy='upright-neutral-eye-to-boot'
                elif name.startswith('combo')or name=='cast'or name in ['jump','dash']:
                    endpoints=[q for q in subset if q['frame']in[0,len(points)-1]and q.get('eye')]
                    if len(endpoints)!=2:raise ValueError(f'{id}/{name}: new source needs both upright guards or an explicit reviewed physical reference')
                    reference=round(statistics.median(q['sole']-q['eye'][1]for q in endpoints)/v['commonEyeRatio'],6);policy='upright-source-guard-eye-to-boot'
                else:
                    q=overrides.get(id,{}).get(name,{}).get(sha)
                    if not q or not q.get('reviewed')or not q.get('standingReferenceEvidence'):raise ValueError(f'{id}/{name}: new non-standing source needs reviewed native-density evidence; do not infer it from a crouched height')
                    reference=verified_override(id,name,sha,q,v['models'][sha],v['commonEyeRatio']);policy='reviewed-standing-source-reference'
                for point in subset:
                    r=b[name]['frames'][point['frame']]
                    if r[-1]!=reference:changes.append([id,name,point['frame'],r[-1],reference])
                    r[-1]=reference;point['reference']=reference
                out.append(dict(bank=name,rawSha256=sha,originalReference=original,reference=reference,factor=reference/original,retainedPhysicalReference=retained,densityPolicy=policy,sourceUniformResolutionScale=scales[sha],facePixelScaleDiagnostic=None,standingPhysicalHeight=name.startswith('combo')or name=='cast',samples=0,medianCorrelation=None,requiresVisualReview=not retained,method='Physical source density is independent of appearance matching; no facial fitting or per-frame size changes.'))
            b[name]['reference']=b[name]['frames'][0][-1]
        for name in ['walk','run']:b[name]['stride']=s['strides'][look['cls']][name]
        look['clipCalibration']=out;results.append(dict(id=id,calibration=out))
    v['physicalDensityVersion']=3;v['scaleMethod']='Unchanged native source pixels retain their physical reference. New upright sources use actual eye-to-boot height; head matching is diagnostic only and never rescales the body. Class gait cadence is retained.'
    if check and changes:raise ValueError(f'Physical-density mismatch in {len(changes)} frames: {changes[:8]}')
    if apply:
        f.write_text(text[:start]+json.dumps(d,separators=(',',':'))+text[start+n:]);pf.write_text(prefix+'window.DungeonPremiumArtData='+json.dumps(p,separators=(',',':'))+';\n');write(ROOT/'art-source/anatomy2206-review.json',v);write(ROOT/'art-source/anatomy2206-head-calibration.json',dict(version='2.20.6',physicalDensityVersion=3,method=v['scaleMethod'],looks=results,gaits=v.get('gaits',[])))
    print(('Applied'if apply else'Read-only check:'),len(changes),'reference changes;',len(results),'looks; no head fitting')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--snapshot',action='store_true');p.add_argument('--apply',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();snapshot()if a.snapshot else normalize(a.apply,a.check)
