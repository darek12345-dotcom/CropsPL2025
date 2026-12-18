import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from inputs import EXPECTED, validate, ROOT


class StudyTests(unittest.TestCase):
    def test_allowed_formats(self):
        for name in EXPECTED:
            self.assertIn(Path(name).suffix, {'.csv', '.json'})
            self.assertIn(ROOT, (ROOT / name).resolve().parents)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            validate(next(iter(EXPECTED)), b'wrong file')

    @unittest.skipUnless(ROOT.is_dir(), 'Requires the Mendeley inputs')
    def test_study(self):
        from analysis_tables import load, compute
        tables = compute(load())
        self.assertEqual(len(tables), 35)
        scores = tables['T2_performance'].set_index('variant')
        self.assertEqual(scores.loc[['M1','M2','M3','M4','M5'],'correct'].tolist(),
                         [3158,3680,4117,4166,4039])
        self.assertTrue((scores.n == 6323).all())
        self.assertEqual(tables['S24_matrices_pct'].shape, (18, 12))
        self.assertEqual(len(tables['S20_cells']), 14)
