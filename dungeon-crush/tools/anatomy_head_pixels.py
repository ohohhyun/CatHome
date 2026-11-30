"""Keep actual head regions distinct from opaque armor mistaken for a face."""
import argparse
import hashlib
import json
import sys


def reviewed_face(pixels, width, height, review, face):
    if not review.get('reviewed'):
        raise ValueError('Head region requires explicit semantic review')
    if len(pixels) != width * height * 4 or (width, height) != (review['width'], review['height']):
        raise ValueError('Head review cell dimensions changed')
    if hashlib.sha256(pixels).hexdigest() != review['sourceCellPixelSha256']:
        raise ValueError('Head review does not match these exact source pixels')
    regions = review['headRegions']
    if not regions or any(not (0 <= l < r <= width and 0 <= t < b <= height) for l,t,r,b in regions):
        raise ValueError('Head region lies outside the native cell')
    if face is not None:
        for x,y in [face['eye'], face['mouth']]:
            if not any(l <= x < r and t <= y < b for l,t,r,b in regions):
                raise ValueError('Face label lies outside the actual reviewed head region')
    if review.get('occludedEyes'):
        if review.get('bank') != 'reaction' or review.get('rawIndex') != 7:
            raise ValueError('This occlusion proof is restricted to the reviewed down-state source')
        if face is not None:
            raise ValueError('Occluded eyes must remain unknown; do not invent facial landmarks')
    elif face is None:
        raise ValueError('A visible face cannot be discarded by an occlusion proof')
    return face


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--width',type=int,required=True)
    parser.add_argument('--height',type=int,required=True)
    parser.add_argument('--review',required=True)
    parser.add_argument('--face',required=True)
    args=parser.parse_args()
    print(json.dumps(reviewed_face(sys.stdin.buffer.read(),args.width,args.height,json.loads(args.review),json.loads(args.face))))
