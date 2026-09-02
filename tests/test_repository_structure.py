"""Architectural guardrails for the current DRM project plan."""

import importlib
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


class RepositoryStructureTests(unittest.TestCase):
    def test_scientific_modules_are_importable(self) -> None:
        modules = (
            "similarity.common",
            "similarity.association",
            "similarity.lsa",
            "similarity.static_embeddings",
            "similarity.transformer_embeddings",
            "similarity.phonological",
            "similarity.orthographic",
            "models.global_matching",
            "models.weighting",
            "eval.metrics",
            "eval.cross_validation",
            "eval.bootstrap",
            "eval.error_analysis",
            "experiments.human_recall",
            "experiments.human_recognition",
            "experiments.weighting_feasibility",
            "experiments.transformer_comparison",
        )
        for module in modules:
            with self.subTest(module=module):
                importlib.import_module(module)

    def test_obsolete_classification_skeleton_is_absent(self) -> None:
        self.assertFalse((ROOT / "classifier").exists())
        self.assertFalse((ROOT / "encoders").exists())
        self.assertFalse((ROOT / "eval" / "predict_drm.py").exists())

    def test_plan_documents_primary_equation_and_boundaries(self) -> None:
        plan = (ROOT / "docs" / "project_plan.md").read_text(encoding="utf-8")
        for required_text in (
            "55 DRM lists",
            "false_recall",
            "false_recognition",
            "This formula is proposed, not approved",
            "calibration, including the decision",
            "RMSE",
            "MAE",
            "Pearson correlation",
            "Spearman correlation",
            "An MLP is neither required nor planned",
        ):
            with self.subTest(required_text=required_text):
                self.assertIn(required_text, plan)


if __name__ == "__main__":
    unittest.main()
