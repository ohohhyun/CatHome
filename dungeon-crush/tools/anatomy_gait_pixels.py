"""Check contact and running swing phases using reviewed native limb identities.

Changing leg pixels and stable heads do not establish alternating steps. These
checks require explicit near/far boot labels bound to complete source RGBA.
Passing two contacts alone never approves the intermediate poses or animation.
"""
import argparse
import hashlib
import json
import math
import sys

from anatomy_boot_pixels import select_boot


def contact(pixels, sample):
    width, height = sample['width'], sample['height']
    review = sample['review']
    if not review.get('reviewed') or not review.get('legIdentityReviewed'):
        raise ValueError('Contact requires explicit semantic near/far leg review')
    for key in ['rawSha256', 'rawIndex', 'phase', 'reference']:
        if review.get(key) != sample[key]:
            raise ValueError('Leg evidence belongs to a different source pose or density')
    if (review['width'], review['height']) != (width, height):
        raise ValueError('Leg evidence cell dimensions changed')
    if hashlib.sha256(pixels).hexdigest() != review['sourceCellPixelSha256']:
        raise ValueError('Leg evidence does not match these exact source pixels')
    reference = sample['reference']
    if not math.isfinite(reference) or reference <= 0:
        raise ValueError('Physical reference must be positive and finite')
    feet = {}
    for side in ['near', 'far']:
        proof = dict(review, bootRegions=review[side + 'BootRegions'])
        sole, x, _ = select_boot(pixels, width, height, proof)
        feet[side] = dict(x=x, sole=sole)
    if any(a < d and c < b and t < v and u < s
           for a, t, b, s in review['nearBootRegions']
           for c, u, d, v in review['farBootRegions']):
        raise ValueError('Near/far boot regions must identify separate limbs')
    return dict(phase=sample['phase'], feet=feet,
                soleDifferenceWorld=(feet['near']['sole'] - feet['far']['sole']) * 260 / reference,
                leadWorld=(feet['near']['x'] - feet['far']['x']) * 260 / reference)


def opposite_contacts(samples):
    if len(samples) != 2 or {s['phase'] for s in samples} != {0, 4}:
        raise ValueError('Expected both actual opposite-foot contact phases 0 and 4')
    leads = [s['leadWorld'] for s in samples]
    if any(not math.isfinite(x) or abs(x) < 20 for x in leads):
        raise ValueError('Contact leg separation is ambiguous at fixed body stature')
    if leads[0] * leads[1] >= 0:
        raise ValueError('The same leading leg repeats at opposite contacts')
    # These sole segments identify which reviewed limb leads. Their x values
    # can land on a toe in one pose and a heel in another; they must never be
    # used to infer stride length or rescale an animation.
    return samples


def running_cycle(samples):
    """Require both leg exchanges, including the two airborne swing poses.

    The reviewed first contact defines the near leg's leading side. The near
    leg supports that contact, trails while the far leg swings and supports,
    then recovers forward. This checks limb order, never stride or anatomy.
    """
    if len(samples) != 8 or [s['phase'] for s in samples] != list(range(8)):
        raise ValueError('Expected all eight running phases in chronological order')
    opposite_contacts([samples[0], samples[4]])
    sign = 1 if samples[0]['leadWorld'] > 0 else -1
    # Leading boot order alone misses a tucked leading calf while the wrong
    # leg bears weight. Check the actual two native soles in both load poses.
    for phase, support_sign in [(1, sign), (5, -sign)]:
        difference = samples[phase]['soleDifferenceWorld'] * support_sign
        if not math.isfinite(difference) or difference < 6:
            raise ValueError('Running support pose uses the recovering leg as ground support')
    expected = [sign, sign, -sign, -sign, -sign, -sign, sign, sign]
    for sample, direction in zip(samples, expected):
        lead = sample['leadWorld']
        if not math.isfinite(lead) or abs(lead) < 20:
            raise ValueError('Running limb separation is ambiguous at fixed body stature')
        if lead * direction <= 0:
            raise ValueError('Running support/swing leg identity is out of phase')
    return samples


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--samples', required=True)
    parser.add_argument('--mode', choices=['contacts', 'running-cycle'], default='contacts')
    args = parser.parse_args()
    data = sys.stdin.buffer.read()
    records = json.loads(args.samples)
    expected = sum(q['width'] * q['height'] * 4 for q in records)
    if len(data) != expected:
        raise ValueError('Expected complete native RGBA bytes for every reviewed phase')
    points, offset = [], 0
    for sample in records:
        size = sample['width'] * sample['height'] * 4
        points.append(contact(data[offset:offset + size], sample))
        offset += size
    print(json.dumps(running_cycle(points) if args.mode == 'running-cycle'
                     else opposite_contacts(points)))
