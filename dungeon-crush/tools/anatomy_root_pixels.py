"""Validate a reviewed pelvis root against its native source cell.

Pose models can place an opaque point on hair or equipment. Explicit semantic
regions and the exact RGBA digest are required; this never estimates a root.
"""
import argparse
import hashlib
import json
import math
import sys


def reviewed_root(pixels, width, height, review, raw_sha, raw_index):
    if len(pixels) != width * height * 4:
        raise ValueError('Expected complete native RGBA cell bytes')
    if not review.get('reviewed'):
        raise ValueError('Root requires explicit semantic pelvis review')
    if review.get('rawSha256') != raw_sha or review.get('rawIndex') != raw_index:
        raise ValueError('Root evidence belongs to a different source pose')
    if (review['width'], review['height']) != (width, height):
        raise ValueError('Root evidence cell dimensions changed')
    if hashlib.sha256(pixels).hexdigest() != review['sourceCellPixelSha256']:
        raise ValueError('Root evidence does not match these exact source pixels')
    x, y = review['root']
    if not (math.isfinite(x) and math.isfinite(y)):
        raise ValueError('Root coordinates must be finite')
    regions = review['pelvisRegions']
    if not regions or any(not (0 <= l < r <= width and 0 <= t < b <= height)
                          for l, t, r, b in regions):
        raise ValueError('Pelvis region is outside the native cell')
    if not any(l <= x < r and t <= y < b for l, t, r, b in regions):
        raise ValueError('Root lies outside the reviewed pelvis region')
    ix, iy = round(x), round(y)
    if not (0 <= ix < width and 0 <= iy < height) or pixels[(iy * width + ix) * 4 + 3] <= 200:
        raise ValueError('Root does not lie on opaque pelvic artwork')
    return [x, y]


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--width', type=int, required=True)
    parser.add_argument('--height', type=int, required=True)
    parser.add_argument('--raw-sha', required=True)
    parser.add_argument('--raw-index', type=int, required=True)
    parser.add_argument('--review', required=True)
    args = parser.parse_args()
    print(json.dumps(reviewed_root(sys.stdin.buffer.read(), args.width, args.height,
                                  json.loads(args.review), args.raw_sha, args.raw_index)))
