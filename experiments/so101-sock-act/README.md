# 20,000 training steps. My robot still hasn’t paired two socks on its own.

**Saleh Aldwais · SO-101 + LeRobot ACT · Work in progress**

I spent five days working on one deceptively simple household task: teaching an SO-101 arm to pick up and sort socks. Every day the setup looked a little different. The background shifted. A sock lay sideways or folded differently. A different color changed what the camera saw. To me, it was the same task. To the robot, those were different inputs.

**What I can show today:** I recorded leader–follower demonstrations, merged 20 episodes, trained an ACT policy on my laptop CPU, and compared the 5,000- and 20,000-step checkpoints offline. Five of six action channels had lower prediction error on the recorded frames. Wrist roll got worse. The later hardware rollout ran into serial and camera issues, so I still can’t report a verified autonomous pickup or pairing rate.

## The task and the setup

- **First skill:** Pick up a sock and place it in a marked area.
- **Full task:** Find matching socks and group them in four taped zones on the right. Put unmatched socks in the left area. Pairing is the goal, not a demonstrated result.
- **Hardware:** SO-101 leader and follower arms. The Windows setup used COM3 and COM5. The merged data used two 640 × 480 RGB cameras at 15 FPS and six action/state channels. Earlier camera tests used different settings. Verify camera identities against the training configuration before rollouts.

| SO-101 hardware reference | Camera mount detail |
| --- | --- |
| ![Cropped SO-101 arm and work mat](media/so101-arm-reference.jpg) | ![Cropped close-up of the camera mount](media/so101-camera-mount.jpg) |

*These are earlier photos of my SO-101 hardware, not frames from the sock trials. Original sock-trial footage is not included in this update.*

## What I ran on my laptop

| Stage | What the records show |
| --- | --- |
| Capture and merge | Two recorded sessions merged into `local/socks-act-merged-20`: 20 episodes, 35,974 frames, two cameras. |
| CPU smoke test | 20 ACT optimization steps, batch size 2, PyAV video decoding. The last-checkpoint symlink hit a Windows privilege error. |
| Longer CPU training | A 5,000-step checkpoint was saved. A later continuation resumed at 17,000 steps and saved the 20,000-step checkpoint. The final logged training loss was 0.223. |
| Offline comparison | Each checkpoint predicted one action on the same 20 evenly spaced recorded frames, resetting the policy for each frame. The frames came from the same merged dataset used for training. |
| Physical rollout | The 20,000-step model loaded, but the rollout hit a follower-port problem and then a camera-mapping error. No verified autonomous pickup or pairing was recorded in that attempt. |

[Full results and per-joint errors](RESULTS.md) · [Dataset metadata](dataset_summary.json) · [Trial log template](trials-template.csv)

## What I’m testing next

My working question is how much of the failure comes from the policy relying on the appearance of the scene, and how much comes from the sock changing shape or becoming harder to grasp. My five-day notes are observations, not a controlled comparison.

I’ll start with a fixed camera mapping and a repeatable baseline. Then I’ll change one factor at a time: background, sock color with material and shape matched as closely as possible, or starting pose and fold. I’ll score grasp, lift, placement, and matching separately. Port and camera faults will be logged as setup failures, not counted as model-policy failures. Once I have repeated trials across held-out days and socks, I plan to write this up as a case study.

## Reuse the code

- [record_baseline.py](record_baseline.py) is the reconstructed earlier pick-and-place recorder, not the original sent-action capture script. It requires matching calibration before it will run.
- [merge_sessions.py](merge_sessions.py) recreates the documented merge using local recordings.
- [train_act.py](train_act.py) adapts the CPU smoke-test settings. The exact historical environment and full long-run configuration are not pinned.
- [evaluate_offline.py](evaluate_offline.py) adapts the saved checkpoint-comparison code and runs without moving the robot. It needs the local dataset and checkpoints, which aren’t bundled.

Use a LeRobot environment compatible with the installed dataset and policy APIs. From this directory, run:

```text
python merge_sessions.py --recordings "/path/to/recordings"
python train_act.py --dataset "/path/to/recordings/socks-act-merged-20" --output "/path/to/new-smoke-test"
python evaluate_offline.py --dataset "/path/to/recordings/socks-act-merged-20" --baseline "/path/to/checkpoints/005000/pretrained_model" --later "/path/to/checkpoints/020000/pretrained_model"
```

Skip merging if you already have the merged dataset. The launchers do not upload training data. For physical runs, use verified calibration, a clear workspace, a reachable physical motor-power cutoff, and an operator present. The code is covered by the [RoboPilot MIT license](../../LICENSE). ACT is from [Zhao et al.](https://arxiv.org/abs/2304.13705) and the implementation used here is from [Hugging Face LeRobot](https://huggingface.co/docs/lerobot/en/act).
