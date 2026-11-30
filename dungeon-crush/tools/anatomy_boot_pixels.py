"""Select actual boot pixels; reviewed regions keep narrow forward heels valid.

No image resampling or anatomy changes. The standard-library CLI accepts raw
RGBA bytes on stdin so source regression tests do not need image dependencies.
"""
import argparse
import hashlib
import json
import sys


def source_review(pixels, width, height, frames, raw_index=None):
    """Bind reviews to generator cells, never to a bank-local animation index.

    Older manifests did not export rawIndex: resolve those by exact RGBA bytes.
    A known source with stale/missing cell evidence must not fall back silently.
    """
    if not frames:
        return None
    if len(pixels) != width * height * 4:
        raise ValueError('Expected complete native RGBA cell bytes')
    digest = hashlib.sha256(pixels).hexdigest()
    if raw_index is not None:
        review = frames.get(str(raw_index))
        if review is None:
            raise ValueError('Missing reviewed generator cell index')
        # select_boot also checks review status, dimensions and complete pixels.
        select_boot(pixels, width, height, review)
        return review
    matches = [q for q in frames.values()
               if q.get('sourceCellPixelSha256') == digest
               and (q.get('width'), q.get('height')) == (width, height)]
    if not matches:
        raise ValueError('No boot review matches these exact generator cell pixels')
    contacts = {select_boot(pixels, width, height, q)[:2] for q in matches}
    if len(contacts) != 1:
        raise ValueError('Conflicting boot reviews for identical generator pixels')
    return matches[0]


def segments(pixels, width, row, left=0, right=None):
    right = width if right is None else right
    start = None
    output = []
    for x in range(left, right):
        opaque = pixels[(row * width + x) * 4 + 3] > 200
        if opaque and start is None:
            start = x
        elif not opaque and start is not None:
            output.append((start, x))
            start = None
    if start is not None:
        output.append((start, right))
    return output


def select_boot(pixels, width, height, review=None):
    if len(pixels) != width * height * 4:
        raise ValueError('Expected complete native RGBA cell bytes')
    if review is not None:
        if not review.get('reviewed'):
            raise ValueError('A new boot region needs explicit semantic source review')
        if (review['width'], review['height']) != (width, height):
            raise ValueError('Boot review cell dimensions changed')
        if hashlib.sha256(pixels).hexdigest() != review['sourceCellPixelSha256']:
            raise ValueError('Boot review does not match these exact source pixels')
        candidates = []
        for left, top, right, bottom in review['bootRegions']:
            if not (0 <= left < right <= width and 0 <= top < bottom <= height):
                raise ValueError('Boot region is outside the native cell')
            for row in range(bottom - 1, top - 1, -1):
                spans = segments(pixels, width, row, left, right)
                if spans:
                    l, r = max(spans, key=lambda item: item[1] - item[0])
                    candidates.append((row, r - l, (l + r - 1) / 2))
                    break
        if not candidates:
            raise ValueError('Reviewed boot regions contain no opaque foot pixels')
        row, _, x = max(candidates)
        return row, x, 'Source-bound, visually reviewed boot regions; deepest opaque boot segment, including narrow forward heels'
    minimum = max(5, round(height * .02))
    for row in range(height - 1, int(height * .55), -1):
        spans = [span for span in segments(pixels, width, row) if span[1] - span[0] >= minimum]
        if spans:
            left, right = max(spans, key=lambda item: item[1] - item[0])
            return row, (left + right - 1) / 2, 'Legacy source: lowest wide opaque segment; existing semantic source review retained'
    raise ValueError('No supported opaque foot row')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--width', type=int, required=True)
    parser.add_argument('--height', type=int, required=True)
    parser.add_argument('--review')
    args = parser.parse_args()
    sole, x, method = select_boot(sys.stdin.buffer.read(), args.width, args.height, json.loads(args.review) if args.review else None)
    print(json.dumps(dict(sole=sole, x=x, method=method)))
