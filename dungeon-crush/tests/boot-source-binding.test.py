"""Real paid-art run cells use raw8..15 although bank-local frames are0..7."""
from pathlib import Path
import hashlib
import json
import sys
import unittest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from anatomy_boot_pixels import source_review, select_boot


class GeneratorCellBinding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        manifest = {q.get('id'): q for q in json.loads(
            (ROOT / 'generated-art-sources.json').read_text())['assets']}
        entry = manifest['rin-lunar-locomotion']
        path = ROOT / entry['originalFile']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['originalSha256']
        cls.image = Image.open(path).convert('RGBA')
        cls.cells = {}
        cls.reviews = {}
        # Test evidence uses the actual full opaque cells only to distinguish
        # generator indices. It is not semantic boot approval for this artwork.
        for raw_index in [0, 8, 9]:
            x, y, width, height = entry['cells'][raw_index]
            cell = cls.image.crop((x, y, x + width, y + height))
            cls.cells[raw_index] = cell
            cls.reviews[str(raw_index)] = dict(
                reviewed=True, rawIndex=raw_index, width=width, height=height,
                sourceCellPixelSha256=hashlib.sha256(cell.tobytes()).hexdigest(),
                bootRegions=[[0, 0, width, height]])

    def locate(self, index, reviews=None, raw_index=None):
        cell = self.cells[index]
        return source_review(cell.tobytes(), *cell.size,
                             self.reviews if reviews is None else reviews, raw_index)

    def test_legacy_bank_frame_zero_resolves_actual_raw_eight(self):
        self.assertEqual(self.locate(8)['rawIndex'], 8)
        self.assertEqual(self.locate(0)['rawIndex'], 0)

    def test_explicit_raw_index_cannot_silently_match_another_pose(self):
        self.assertEqual(self.locate(8, raw_index=8)['rawIndex'], 8)
        with self.assertRaisesRegex(ValueError, 'dimensions changed|exact source pixels'):
            self.locate(8, raw_index=0)

    def test_missing_review_does_not_use_legacy_boot_fallback(self):
        with self.assertRaisesRegex(ValueError, 'exact generator cell pixels'):
            self.locate(9, {k: v for k, v in self.reviews.items() if k != '9'})
        with self.assertRaisesRegex(ValueError, 'generator cell index'):
            self.locate(9, raw_index=16)

    def test_reviewed_pixels_and_contact_must_stay_bound(self):
        cell = self.cells[8]
        review = self.locate(8)
        result = select_boot(cell.tobytes(), *cell.size, review)
        self.assertTrue(0 <= result[0] < cell.height)
        corrupt = dict(review, sourceCellPixelSha256='0' * 64)
        with self.assertRaisesRegex(ValueError, 'exact generator cell pixels'):
            self.locate(8, {'8': corrupt})


if __name__ == '__main__':
    unittest.main()
