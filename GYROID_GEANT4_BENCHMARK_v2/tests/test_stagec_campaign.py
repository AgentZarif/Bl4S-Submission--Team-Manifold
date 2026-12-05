import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

REPORTS_DIR = Path(__file__).resolve().parents[1] / 'reports'
spec = importlib.util.spec_from_file_location('stagec_campaign', REPORTS_DIR / 'stagec_campaign.py')
campaign = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(campaign)


class StageCCampaignIntegrityTests(unittest.TestCase):
    def make_partition(self, root, seed=202600001):
        run_specs = [('empty', 'empty', 'hits_empty.csv')]
        run_specs.extend((geometry, geometry, 'hits_target.csv') for geometry in campaign.GEOMETRIES)
        for group, geometry, hit_name in run_specs:
            if group == 'empty':
                run_dir = root / 'empty' / f'seed-{seed}'
            else:
                run_dir = root / 'targets' / group / f'seed-{seed}'
            run_dir.mkdir(parents=True, exist_ok=True)
            metadata = dict(campaign.EXPECTED_METADATA)
            metadata.update({
                'geometry': geometry, 'seed': seed,
                'material_radiation_length_mm': 315.423,
            })
            (run_dir / 'run_metadata.json').write_text(json.dumps(metadata), encoding='utf-8')
            (run_dir / 'run.log').write_text('synthetic completed run log\n', encoding='utf-8')
            (run_dir / hit_name).write_text(
                'event,plane,x_mm,y_mm,target_path_mm\n1,0,0.0,0.0,999\n', encoding='utf-8'
            )
        return seed

    def test_partition_audit_checks_five_runs_and_hashes_every_product(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seed = self.make_partition(root)
            result = campaign.verify_partition(root, (seed,))
            self.assertEqual(result['expected_runs'], 5)
            self.assertEqual(result['verified_metadata_files'], 5)
            self.assertEqual(result['verified_data_products'], 15)
            self.assertEqual(len(result['per_file_sha256']), 15)

    def test_partition_audit_rejects_configuration_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seed = self.make_partition(root)
            metadata_path = root / 'targets' / 'sheet4' / f'seed-{seed}' / 'run_metadata.json'
            metadata = json.loads(metadata_path.read_text())
            metadata['beam_sigma_x_mm'] = 5.0
            metadata_path.write_text(json.dumps(metadata))
            with self.assertRaisesRegex(ValueError, 'beam_sigma_x_mm'):
                campaign.verify_partition(root, (seed,))


if __name__ == '__main__':
    unittest.main()
