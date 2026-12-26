import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from cdtn.data import Dataset
from cdtn.demo import predict
from cdtn.prepare import DAY, prepare
from cdtn.ranking import evaluate_days, metrics
from cdtn.run import build, main, parser, sample
from tools.chuyende import SPECIALIZATION_MODELS, make_fixture


class ProjectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root = Path(cls.tmp.name)
        prepare(make_fixture(cls.root / 'sample.csv'), cls.root / 'data', 0)
        cls.data = Dataset(cls.root / 'data', 24)
        cls.data.load('test')

    def model(self):
        cfg = parser().parse_args(['a', 'b', '--dim', '8'])
        cfg.model = 'M0'
        return build(self.data, cfg)

    def test_split_mapping_and_oov(self):
        d = self.data
        self.assertEqual(d.manifest['sample'], {'train': 289, 'validation': 50, 'test': 96})
        self.assertEqual(d.manifest['raw'] - sum(d.manifest['full'].values()), 4)
        self.assertEqual(len(d.items), 36)
        self.assertNotIn(50, d.users)
        self.assertEqual(d.labels(6)[(1, 0)][999], -1)
        self.assertEqual(d.windows[6][:, 3].min().item(), 6 * DAY)

    def test_attention_and_snapshot_boundary(self):
        model = self.model()
        model.eval()
        model.reset()
        with self.assertRaisesRegex(ValueError, 'Snapshot leakage'):
            model.advance(self.data.edges(0), 0, 1)
        with torch.no_grad():
            model.advance(self.data.edges(0), 0, DAY)
        users, items = model.vectors()
        self.assertEqual((users.shape, items.shape), ((12, 8), (36, 8)))
        self.assertAlmostEqual(sum(model.stats[-1]['beta']), 1., places=5)
        self.assertTrue(0 < model.stats[-1]['gate'] < 1)

    def test_bpr_negatives_exclude_positives(self):
        edges = self.data.edges(0)
        positives, negatives = sample(edges, len(self.data.items), torch.Generator().manual_seed(13), 2)
        for row, negative in zip(positives, negatives, strict=True):
            user = row[0]
            self.assertNotIn(negative.item(), edges[edges[:, 0] == user, 1].tolist())

    def test_metrics_and_no_same_day_replay(self):
        result = metrics([3, 5, 8], {5, -1}, 3)
        self.assertEqual((result['Recall@3'], result['HR@3']), (.5, 1.))
        model = self.model()
        first = next(evaluate_days(model, self.data, 6, 9))[0]
        self.assertEqual([row['end'] for row in model.stats], list(range(DAY, 7 * DAY, DAY)))
        self.assertEqual(first['targets'] - first['known'], 1)

    def test_four_models_checkpoint_resume_and_demo(self):
        data_path, output = self.root / 'data', self.root / 'runs'
        args = [str(data_path), str(output), '--models', *SPECIALIZATION_MODELS,
                '--dim', '8', '--epochs', '1', '--seeds', '13', '--test']
        main(args)
        main([*args, '--resume'])
        for model in SPECIALIZATION_MODELS:
            with self.subTest(model=model):
                report_path = output / f'{model}_13' / 'report.json'
                report = json.loads(report_path.read_text())
                self.assertEqual([row['day'] for row in report['test']], [7, 8])
                self.assertEqual(report['best_epoch'], 1)
        folder = output / 'M0_13'
        warm, cold = [predict(folder, data_path, user, 10, 6) for user in (1, 50)]
        self.assertFalse(warm['fallback'])
        self.assertTrue(cold['fallback'])
        self.assertEqual(len(warm['items']), 10)
        self.assertEqual(warm['cutoff'], '2017-12-01T00:00:00+08:00')
        self.assertTrue(all(row['day'] < 6 for row in warm['history']))
