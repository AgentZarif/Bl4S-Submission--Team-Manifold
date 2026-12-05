import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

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
                stl_path = 'none'
            else:
                run_dir = root / 'targets' / group / f'seed-{seed}'
                stl_path = f'/tmp/{campaign.EXPECTED_STL_BASENAMES[geometry]}'
            run_dir.mkdir(parents=True, exist_ok=True)
            metadata = dict(campaign.EXPECTED_METADATA)
            metadata.update({
                'geometry': geometry, 'seed': seed, 'stl_path': stl_path,
                'material_radiation_length_mm': 315.423,
                'pla_model': 'C3H4O2 repeat unit', 'pla_density_g_cm3': 1.24,
            })
            (run_dir / 'run_metadata.json').write_text(json.dumps(metadata), encoding='utf-8')
            completion = f'Wrote {hit_name} for 20000 requested primary events'
            (run_dir / 'run.log').write_text('synthetic completed run log\n' + completion + '\n', encoding='utf-8')
            rows = ['event,plane,x_mm,y_mm,target_path_mm']
            rows.extend(f'1,{plane},0.0,0.0,999' for plane in range(6))
            (run_dir / hit_name).write_text('\n'.join(rows) + '\n', encoding='utf-8')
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
            self.assertEqual(len(result['hit_csv_audits']), 5)
            self.assertEqual(result['hit_csv_audits']['empty/seed-202600001/hits_empty.csv']['plane_hit_counts'], [1, 1, 1, 1, 1, 1])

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

    def test_partition_audit_rejects_wrong_stl_even_when_geometry_label_matches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seed = self.make_partition(root)
            metadata_path = root / 'targets' / 'sheet4' / f'seed-{seed}' / 'run_metadata.json'
            metadata = json.loads(metadata_path.read_text())
            metadata['stl_path'] = '/tmp/network_8mm_submission_centered.stl'
            metadata_path.write_text(json.dumps(metadata))
            with self.assertRaisesRegex(ValueError, 'STL basename'):
                campaign.verify_partition(root, (seed,))

    def test_partition_audit_rejects_duplicate_or_invalid_tracker_hits(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seed = self.make_partition(root)
            hit_path = root / 'targets' / 'sheet4' / f'seed-{seed}' / 'hits_target.csv'
            with hit_path.open('a', encoding='utf-8') as stream:
                stream.write('1,0,0.0,0.0,0\n')
            with self.assertRaisesRegex(ValueError, 'duplicate event/plane'):
                campaign.verify_partition(root, (seed,))

    def test_partition_audit_requires_geant4_completion_marker(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            seed = self.make_partition(root)
            log_path = root / 'targets' / 'network4' / f'seed-{seed}' / 'run.log'
            log_path.write_text('incomplete simulation output', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'completion marker'):
                campaign.verify_partition(root, (seed,))


    def test_runtime_versions_locks_geant4_and_native_build_toolchain(self):
        package_versions = {'numpy': '2.2.4', 'pandas': '2.2.3', 'vtk': '9.4.2'}
        command_outputs = [
            '11.4.3\n',
            'cmake version 3.31.5\n',
            '1.12.1\n',
            'c++ (GCC) 13.3.0\n',
        ]
        with (
            patch.object(campaign.platform, 'python_version', return_value='3.12.8'),
            patch.object(campaign.importlib.metadata, 'version', side_effect=package_versions.__getitem__),
            patch.object(campaign.shutil, 'which', side_effect=lambda name: f'/mock/bin/{name}'),
            patch.object(
                campaign.subprocess,
                'run',
                side_effect=[SimpleNamespace(stdout=value, stderr='') for value in command_outputs],
            ) as run,
        ):
            with patch.object(campaign, 'conda_package_fingerprint', return_value=[
                {'name': 'geant4', 'version': '11.4.3', 'build': 'noqt_abc_0'}
            ]):
                versions = campaign.runtime_versions()

        self.assertEqual(versions['geant4'], '11.4.3')
        self.assertEqual(versions['cmake'], 'cmake version 3.31.5')
        self.assertEqual(versions['ninja'], '1.12.1')
        self.assertEqual(versions['cxx_compiler'], 'c++ (GCC) 13.3.0')
        self.assertEqual(
            versions['conda_packages'],
            [{'name': 'geant4', 'version': '11.4.3', 'build': 'noqt_abc_0'}],
        )
        self.assertEqual(run.call_count, 4)

    def test_runtime_versions_rejects_missing_geant4_toolchain_command(self):
        package_versions = {'numpy': '2.2.4', 'pandas': '2.2.3', 'vtk': '9.4.2'}
        with (
            patch.object(campaign.platform, 'python_version', return_value='3.12.8'),
            patch.object(campaign.importlib.metadata, 'version', side_effect=package_versions.__getitem__),
            patch.object(campaign.shutil, 'which', return_value=None),
        ):
            with self.assertRaisesRegex(RuntimeError, 'command is missing: geant4-config'):
                campaign.runtime_versions()

    def test_runtime_versions_rejects_wrong_geant4_version(self):
        package_versions = {'numpy': '2.2.4', 'pandas': '2.2.3', 'vtk': '9.4.2'}
        with (
            patch.object(campaign.platform, 'python_version', return_value='3.12.8'),
            patch.object(campaign.importlib.metadata, 'version', side_effect=package_versions.__getitem__),
            patch.object(campaign.shutil, 'which', side_effect=lambda name: f'/mock/bin/{name}'),
            patch.object(
                campaign.subprocess,
                'run',
                return_value=SimpleNamespace(stdout='11.4.2\n', stderr=''),
            ),
        ):
            with self.assertRaisesRegex(RuntimeError, 'requires Geant4 11.4.3'):
                campaign.runtime_versions()


    def test_conda_package_fingerprint_captures_complete_sorted_build_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            prefix = Path(directory)
            metadata_dir = prefix / 'conda-meta'
            metadata_dir.mkdir()
            (metadata_dir / 'zlib-record.json').write_text(json.dumps({
                'name': 'zlib', 'version': '1.3.1', 'build': 'h4ab18f5_1',
                'build_number': 1, 'subdir': 'linux-64', 'channel': 'conda-forge',
                'url': 'https://example.invalid/zlib.conda', 'sha256': 'zlib-digest',
            }))
            (metadata_dir / 'geant4-record.json').write_text(json.dumps({
                'name': 'geant4', 'version': '11.4.3', 'build': 'noqt_abc_0',
                'build_number': 0, 'subdir': 'linux-64', 'channel': 'conda-forge',
                'url': 'https://example.invalid/geant4.conda', 'sha256': 'geant4-digest',
            }))
            with patch.object(campaign.sys, 'prefix', str(prefix)):
                records = campaign.conda_package_fingerprint()

        self.assertEqual([item['name'] for item in records], ['geant4', 'zlib'])
        self.assertEqual(records[0]['sha256'], 'geant4-digest')
        self.assertEqual(records[0]['build'], 'noqt_abc_0')

    def test_conda_package_fingerprint_fails_outside_prepared_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(campaign.sys, 'prefix', directory):
                with self.assertRaisesRegex(RuntimeError, 'must run in the prepared conda environment'):
                    campaign.conda_package_fingerprint()


    def test_training_bank_file_digest_is_order_independent(self):
        first = {'b/run.log': 'b' * 64, 'a/hits.csv': 'a' * 64}
        second = {'a/hits.csv': 'a' * 64, 'b/run.log': 'b' * 64}
        self.assertEqual(
            campaign.training_bank_file_hash_digest(first),
            campaign.training_bank_file_hash_digest(second),
        )

    def test_verify_pinned_training_bank_accepts_exact_hash_map(self):
        audit = {'per_file_sha256': {'a/file': 'a' * 64}, 'verified_data_products': 1}
        digest = campaign.training_bank_file_hash_digest(audit['per_file_sha256'])
        with (
            patch.object(campaign, 'verify_partition', return_value=audit),
            patch.object(campaign, 'EXPECTED_TRAINING_BANK_FILES_SHA256', digest),
        ):
            result = campaign.verify_pinned_training_bank(Path('/unused'))
        self.assertEqual(result, audit)

    def test_verify_pinned_training_bank_rejects_changed_file_bytes(self):
        audit = {'per_file_sha256': {'a/file': 'b' * 64}, 'verified_data_products': 1}
        with (
            patch.object(campaign, 'verify_partition', return_value=audit),
            patch.object(campaign, 'EXPECTED_TRAINING_BANK_FILES_SHA256', '0' * 64),
        ):
            with self.assertRaisesRegex(ValueError, 'differs from the original Stage-B source'):
                campaign.verify_pinned_training_bank(Path('/unused'))


if __name__ == '__main__':
    unittest.main()
