"""Recorded-frame ACT checkpoint comparison adapted from the original console run.

No robot connection. Results describe the supplied dataset, not rollout success.
"""
import argparse
from pathlib import Path

JOINTS = (
    "shoulder_pan", "shoulder_lift", "elbow_flex",
    "wrist_flex", "wrist_roll", "gripper",
)
KEYS = ("observation.state", "observation.images.camera0", "observation.images.camera1")


def compare(dataset, checkpoints, count, torch, np, policy_class, processors):
    if not 1 <= count <= len(dataset):
        raise ValueError("Choose a positive sample count no larger than the dataset")
    indices = np.linspace(0, len(dataset) - 1, count, dtype=int)
    results = []
    for model in checkpoints:
        policy = policy_class.from_pretrained(str(model))
        policy.to("cpu")
        policy.eval()
        preprocess, postprocess = processors(policy.config, pretrained_path=str(model))
        errors = []
        with torch.inference_mode():
            for i in indices:
                sample = dataset[int(i)]
                policy.reset()
                batch = preprocess({key: sample[key] for key in KEYS})
                prediction = postprocess(policy.select_action(batch)).cpu().numpy().reshape(-1)
                target = sample["action"].cpu().numpy().reshape(-1)
                if prediction.shape != (len(JOINTS),) or target.shape != prediction.shape:
                    raise ValueError(f"Unexpected action shape at frame {i}")
                if not (np.isfinite(prediction).all() and np.isfinite(target).all()):
                    raise ValueError(f"Non-finite action at frame {i}")
                errors.append(np.abs(prediction - target))
        results.append(np.mean(errors, axis=0))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--repo-id", default="local/socks-act-merged-20")
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--later", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=20)
    args = parser.parse_args()
    if args.samples <= 0:
        parser.error("--samples must be positive")
    if not (args.dataset / "meta" / "info.json").is_file():
        parser.error("Local dataset meta/info.json not found")
    for path in (args.baseline, args.later):
        if not (path / "model.safetensors").is_file():
            parser.error(f"Local model.safetensors not found in {path}")

    import numpy as np
    import torch
    from lerobot.datasets.lerobot_dataset import LeRobotDataset
    from lerobot.policies.act.modeling_act import ACTPolicy
    from lerobot.policies.factory import make_pre_post_processors

    dataset = LeRobotDataset(repo_id=args.repo_id, root=args.dataset, video_backend="pyav")
    baseline, later = compare(
        dataset, (args.baseline, args.later), args.samples, torch, np,
        ACTPolicy, make_pre_post_processors,
    )
    print(f"Recorded-frame MAE ({args.samples} frames). This is not a rollout score.")
    for joint, old, new in zip(JOINTS, baseline, later):
        change = f"{100 * (new - old) / old:+.1f}%" if old else "n/a"
        print(f"{joint:16} {old:8.3f} -> {new:8.3f} ({change})")


if __name__ == "__main__":
    main()
