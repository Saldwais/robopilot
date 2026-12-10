# Run the 20,000-step sock ACT policy on an SO-101

**Release status:** The checkpoint ZIP is not attached yet. This guide describes inference after the original checkpoint is available. The public repository currently has code and results, not downloadable weights.

This is an experimental pick-and-place policy for an SO-101 follower. Once you have the checkpoint and its saved processors, you can try inference without collecting demonstrations or retraining. The hardware test did not establish reliable sock pickup or autonomous pair matching. The task string is a label for this ACT workflow, not a way to teach a new task.

## 1. Keep the checkpoint together

Extract the release archive and point LeRobot at the `pretrained_model` directory for step `020000`. Keep `model.safetensors`, `config.json`, and the saved preprocessor/postprocessor JSON and any processor state files together. The saved processors contain the observation and action normalization used by the training run. A weights file by itself is not the release bundle. You do not need the original videos, dataset, successful training run, optimizer state, or leader arm for inference.

The original run used an approximately 52-million-parameter ACT policy trained on a laptop CPU with 20 demonstration episodes and 35,974 frames. The exact original LeRobot version is not confirmed in the public record. The example below uses the current documented `lerobot-rollout` CLI. Check `lerobot-rollout --help` in your installed environment before proceeding. If the loaders cannot read the saved config and processors, use a LeRobot version compatible with the checkpoint rather than editing its feature keys or discarding the saved normalization.

## 2. Set up your follower and cameras

1. Connect and [calibrate your own SO-101 follower](https://huggingface.co/docs/lerobot/main/en/so101#calibrate). Note its local serial port and calibration ID. Use that ID again for inference. Do not copy someone else's motor calibration.
2. Mount the two cameras so that they show the same views as the training setup. Set up a single sock in a clear, low-risk workspace. Keep a physical power cutoff reachable and supervise the arm throughout.
3. Preview both streams before moving the arm. Numeric indices can change after a reconnect. For each camera, select the physical view first and then assign the input name below. Do not add a third camera or swap the two inputs.

| Model input | Required view | Example device index from the original Windows setup |
| --- | --- | ---: |
| `camera0` | Gripper-side view | 2 |
| `camera1` | Overhead view | 0 |

Training used two 640 × 480 RGB views at 15 FPS. Keep the camera layout, starting pose, and work area as close as you can to the experiment. A new floor, lighting condition, sock pose, or camera mount can change the result.

## 3. Run a short local test

The example is for Bash. Replace the checkpoint path, robot port, calibration ID, and camera indices with the ones you verified. `--duration=5` requests a short supervised trial. Stop immediately if the arm behaves unexpectedly.

```bash
CHECKPOINT="/path/to/020000/pretrained_model"
SO101_PORT="/dev/ttyACM0"
SO101_ID="my_calibrated_follower"
SO101_CAMERAS='{"camera0":{"type":"opencv","index_or_path":2,"width":640,"height":480,"fps":15},"camera1":{"type":"opencv","index_or_path":0,"width":640,"height":480,"fps":15}}'

lerobot-rollout \
  --strategy.type=base \
  --policy.path="$CHECKPOINT" \
  --device=cpu \
  --robot.type=so101_follower \
  --robot.port="$SO101_PORT" \
  --robot.id="$SO101_ID" \
  --robot.cameras="$SO101_CAMERAS" \
  --fps=15 \
  --task="Pick up a sock and place it on the left side" \
  --duration=5
```

On Windows, use your follower's `COM` port and a local checkpoint path. Camera indices are not COM port numbers. If a serial port is busy or missing, close any other program that has the device open and locate your follower before retrying. If either camera is missing, is in the wrong slot, or cannot deliver the expected stream, stop and fix it before enabling motion. If CPU inference cannot keep up with the requested control rate, do not assume the trajectory will behave like the training run.

[LeRobot rollout documentation](https://huggingface.co/docs/lerobot/main/inference) · [Field note and experimental results](README.md)
