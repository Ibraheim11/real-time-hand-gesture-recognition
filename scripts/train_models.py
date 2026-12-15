"""M4/M5 entry point. No final-test loading occurs during training."""

import argparse

from src.training.experiments import setup, train

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["verify", "train", "freeze", "evaluate"])
    stage = parser.parse_args().stage
    if stage == "verify":
        _, report, _, fingerprint = setup()
        print(
            {
                "integrity": "PASS",
                "fingerprint": fingerprint,
                "samples": report["split_sizes"],
                "test_feature_values_loaded": False,
            }
        )
    elif stage == "train":
        train()
    elif stage == "freeze":
        from src.training.finalization import freeze

        freeze()
    else:
        from src.evaluation.final_test import evaluate

        evaluate()
