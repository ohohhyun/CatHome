#!/usr/bin/env python3
"""Report intrinsic atlas sampling separately from display/cache resampling.

This diagnostic never upscales source images or alters anatomy/height metadata.
A sharper canvas cannot restore detail absent from an authored image.
"""
from pathlib import Path
import argparse, hashlib, json
ROOT = Path(__file__).resolve().parents[1]
PROFILES = [
    dict(name='desktop-retina', width=1920, height=960, dpr=2),
    dict(name='tablet-retina', width=1280, height=800, dpr=2),
    dict(name='desktop-qhd', width=2560, height=1440, dpr=1),
    dict(name='phone', width=640, height=296, dpr=2),
    dict(name='tablet', width=1024, height=768, dpr=1),
]
def audit():
    review = json.loads((ROOT/'art-source/anatomy2206-review.json').read_text())
    assets = {a.get('id'): a for a in json.loads((ROOT/'generated-art-sources.json').read_text())['assets']}
    for look in review['looks']:
        for kind in ['movement', 'combat', 'locomotion']:
            asset = assets[look+'-'+kind]
            assert hashlib.sha256((ROOT/asset['originalFile']).read_bytes()).hexdigest() == asset['originalSha256']
    profiles = []
    for p in PROFILES:
        physical = max(p['width']/1600, p['height']/800)*p['dpr']
        density = min(2.56, max(.5, physical))
        tier = 2 if density > 1.75 else 1 if density > 1.05 else 0
        limit = [320, 512, 768][tier]
        rows = []
        for id, look in review['looks'].items():
            cm = list(review['heightCm'].values())[look['cls']]
            world_height = 260*cm/185
            for bank, poses in look['banks'].items():
                kind = 'locomotion' if bank in ['walk','run'] else 'movement' if bank in ['reaction','jump','dash'] else 'combat'
                asset = assets[id+'-'+kind]
                refs = [q['reference'] for q in poses]
                source = min(refs)
                cache = min(source, limit)
                rows.append(dict(look=id, bank=bank, source=asset['originalFile'], sourceSha256=asset['originalSha256'], frames=len(poses),
                    minimumSourceReference=round(source,3), worldReferenceHeight=round(world_height,3),
                    intrinsicUpscale=round(world_height*physical/source,3), cachedUpscale=round(world_height*physical/cache,3),
                    sourceReviewRequired=world_height*physical/source>1.5))
        profiles.append(dict(**p, physicalPixelsPerWorldUnit=physical, backingPixelsPerWorldUnit=density, heroCacheLimit=limit,
            sourceReviewBanks=sum(r['sourceReviewRequired'] for r in rows), banks=rows))
    return dict(version=1, physicalHardware=False, passed=False,
        note='Diagnostic, not a quality pass. More than 1.5 physical display pixels per source pixel requires visual/source review. No source detail is invented. Display geometry and class heights are unchanged.',
        looks=len(review['looks']), activePoseCount=sum(len(b) for l in review['looks'].values() for b in l['banks'].values()), profiles=profiles)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'build/previews/raster-density-audit.json');args=parser.parse_args()
    result=audit();args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    for p in result['profiles']:print(p['name'],p['sourceReviewBanks'],'of',len(p['banks']),'banks need intrinsic source review')
