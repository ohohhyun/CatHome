from pathlib import Path
from PIL import Image, ImageDraw
import hashlib
import json

B = Path('/workspace/work/polish2206')
all_rows = []
for role, indices in [(r,range(8,16)) for r in ['kael-aurora']]:
    model = json.load(open(B / 'packed-v4' / f'{role}-locomotion.json'))
    annotations = json.load(open(B / 'annotations-v4' / f'{role}-locomotion.json'))
    assert not model['requiresReview']
    assert model['sha256'] == annotations['sourceSha256']
    atlas = Image.open(model['source']).convert('RGBA')
    folder = B / f'v128-{role}-run-native'
    folder.mkdir(exist_ok=True)
    rows = []
    raw_sources = set()
    for index in indices:
        frame = model['frames'][index]
        point = annotations['frames'][index]
        x, y, w, h = frame['rect']
        path = folder / f'run-{index - 8}.png'
        atlas.crop((x, y, x + w, y + h)).save(path)
        rows.append(dict(role=role, kind='run', index=index - 8,
                         rawSha256=frame['rawSha256'], rawIndex=frame['rawIndex'],
                         path=str(path), q=point, reviewed=False))
        raw_sources.add(frame['rawSha256'])
    for source in model['models']:
        if source['rawSha256'] not in raw_sources:
            continue
        for probe in source['probes']:
            path = Path(probe['path'])
            point = json.load(open(B / 'annotations-v4' / f'probe-{path.stem}.json'))
            assert point['sourceSha256'] == hashlib.sha256(path.read_bytes()).hexdigest()
            rows.append(dict(role=role, kind='guard', rawSha256=source['rawSha256'],
                             rawIndex=probe['index'], path=str(path), q=point,
                             reviewed=False))
    for batch in range((len(rows) + 5) // 6):
        canvas = Image.new('RGB', (1536, 1250), '#233a4c')
        draw = ImageDraw.Draw(canvas)
        for position, row in enumerate(rows[batch * 6:batch * 6 + 6]):
            path = Path(row['path'])
            image = Image.open(path).convert('RGBA')
            x, y = position % 3 * 512, position // 3 * 625
            canvas.paste(image, (x + 5, y + 28), image)
            label = row.get('index', row['rawIndex'])
            draw.text((x + 5, y + 3), f'{role} {row["kind"]}{label} {image.width}x{image.height}', fill='white')
            draw.text((x + 5, y + 15), f'auto sole{row["q"]["sole"]}/alpha{row["q"]["alphaBottom"]}', fill='grey')
            row.update(width=image.width, height=image.height,
                       sourceCellPixelSha256=hashlib.sha256(image.tobytes()).hexdigest(),
                       sourceCellPngSha256=hashlib.sha256(path.read_bytes()).hexdigest())
        canvas.save(B / f'v128-{role}-run-native-{batch}.png')
    all_rows.extend(rows)

(B / 'v128-running-native-proposals.json').write_text(json.dumps(all_rows, indent=2) + '\n')
print('Created native source views:', len(all_rows), 'unapproved runtime/guard cells.')
