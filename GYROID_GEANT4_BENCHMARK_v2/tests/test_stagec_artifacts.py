from __future__ import annotations

import unittest

from reports.stagec_artifacts import (
    ORIGINAL_ARTIFACT_ID,
    combine_artifact_pages,
    select_training_artifact,
)


def artifact(
    artifact_id: int,
    name: str,
    *,
    created_at: str,
    expired: bool = False,
) -> dict:
    return {
        "id": artifact_id,
        "name": name,
        "created_at": created_at,
        "expired": expired,
    }


class ArtifactPaginationTests(unittest.TestCase):
    def test_combine_pages_preserves_all_artifacts_and_orders_newest_first(self) -> None:
        pages = [
            {
                "total_count": 3,
                "artifacts": [
                    artifact(3, "new", created_at="2026-12-03"),
                    artifact(2, "middle", created_at="2026-12-02"),
                ],
            },
            {
                "total_count": 3,
                "artifacts": [artifact(1, "old", created_at="2026-12-01")],
            },
        ]
        merged = combine_artifact_pages(pages)
        self.assertEqual(merged["total_count"], 3)
        self.assertEqual([row["id"] for row in merged["artifacts"]], [3, 2, 1])

    def test_combine_pages_rejects_incomplete_pagination(self) -> None:
        pages = [
            {
                "total_count": 3,
                "artifacts": [artifact(1, "one", created_at="2026-12-01")],
            }
        ]
        with self.assertRaisesRegex(ValueError, "pagination incomplete"):
            combine_artifact_pages(pages)

    def test_combine_pages_rejects_inconsistent_total_counts(self) -> None:
        pages = [
            {"total_count": 2, "artifacts": [artifact(1, "one", created_at="a")]},
            {"total_count": 3, "artifacts": [artifact(2, "two", created_at="b")]},
        ]
        with self.assertRaisesRegex(ValueError, "inconsistent total_count"):
            combine_artifact_pages(pages)

    def test_combine_pages_deduplicates_identical_records_but_rejects_conflicts(self) -> None:
        row = artifact(1, "one", created_at="2026-12-01")
        merged = combine_artifact_pages(
            [
                {"total_count": 1, "artifacts": [row]},
                {"total_count": 1, "artifacts": [dict(row)]},
            ]
        )
        self.assertEqual(len(merged["artifacts"]), 1)

        conflicting = dict(row)
        conflicting["name"] = "changed"
        with self.assertRaisesRegex(ValueError, "conflicting metadata"):
            combine_artifact_pages(
                [
                    {"total_count": 1, "artifacts": [row]},
                    {"total_count": 1, "artifacts": [conflicting]},
                ]
            )


class ArtifactSelectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.original = artifact(
            ORIGINAL_ARTIFACT_ID,
            "stageb-fit-validation",
            created_at="2026-12-02T17:05:13Z",
        )
        self.mirror_old = artifact(
            16070000000,
            "stagec-pinned-training-bank",
            created_at="2026-12-06T10:00:00Z",
        )
        self.mirror_new = artifact(
            16076355246,
            "stagec-pinned-training-bank",
            created_at="2026-12-07T15:32:01Z",
        )

    def test_preflight_prefers_newest_valid_mirror(self) -> None:
        selected, kind = select_training_artifact(
            [self.original, self.mirror_old, self.mirror_new],
            mode="preflight",
        )
        self.assertEqual(selected["id"], 16076355246)
        self.assertEqual(kind, "mirror")

    def test_preflight_falls_back_to_original(self) -> None:
        selected, kind = select_training_artifact(
            [self.original],
            mode="preflight",
        )
        self.assertEqual(selected["id"], ORIGINAL_ARTIFACT_ID)
        self.assertEqual(kind, "original")

    def test_mirror_refresh_prefers_original_canonical_archive(self) -> None:
        selected, kind = select_training_artifact(
            [self.original, self.mirror_new],
            mode="mirror",
        )
        self.assertEqual(selected["id"], ORIGINAL_ARTIFACT_ID)
        self.assertEqual(kind, "original")

    def test_mirror_refresh_falls_back_to_newest_valid_mirror(self) -> None:
        expired_original = dict(self.original, expired=True)
        selected, kind = select_training_artifact(
            [expired_original, self.mirror_old, self.mirror_new],
            mode="mirror",
        )
        self.assertEqual(selected["id"], 16076355246)
        self.assertEqual(kind, "mirror")

    def test_expired_mirrors_are_ignored(self) -> None:
        expired_mirror = dict(self.mirror_new, expired=True)
        selected, kind = select_training_artifact(
            [expired_mirror, self.original],
            mode="preflight",
        )
        self.assertEqual(selected["id"], ORIGINAL_ARTIFACT_ID)
        self.assertEqual(kind, "original")

    def test_no_valid_source_fails_loudly(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "No valid Stage-C"):
            select_training_artifact(
                [dict(self.original, expired=True), dict(self.mirror_new, expired=True)],
                mode="preflight",
            )

    def test_unknown_selection_mode_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "mode must"):
            select_training_artifact([self.original], mode="other")


if __name__ == "__main__":
    unittest.main()
