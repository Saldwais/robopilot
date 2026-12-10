# 20,000 training steps. My robot still hasn’t paired two socks on its own.

**Saleh Aldwais · SO-101 + LeRobot ACT · Work in progress**

**My main project is RoboPilot, a complete, moving curbside-bin robot prototype.** I built it to move residential bins to and from the curb. This public field note is a separate research project, not a release of the bin robot’s training. I’m keeping that training data and those checkpoints private because RoboPilot is an active startup project. [RoboPilot repository](https://github.com/Saldwais/robopilot)

I worked on one deceptively simple household task: teaching an SO-101 arm to pick up and sort socks. The robot didn’t work reliably when I changed the scene. Moving an object in the background or shifting a piece of furniture changed what the cameras saw. So did a different floor, changing the room lights, sunlight coming in, or running in dim or dark conditions. The sock itself could be a different color, lie at a different angle, or be folded differently. It was the same task to me. It wasn’t the same input to the robot.

**What I can show today:** I recorded leader–follower demonstrations, merged 20 episodes, trained an ACT policy on my laptop CPU, and compared the 5,000- and 20,000-step checkpoints offline. Five of six action channels had lower prediction error on the recorded frames. Wrist roll got worse. The later hardware rollout ran into serial and camera issues, so I still can’t report a verified autonomous pickup or pairing rate.

## What the analysis exposed in ACT and VLM-guided control

- **ACT sock experiment:** The offline progress was substantial. Elbow error fell from 17.969 to 4.967 and five of six action channels improved. Wrist-roll error increased, and predictions on recorded frames didn’t establish reliable pickup under changes in shadows, camera views, or sock poses. I logged serial and camera-mapping faults separately from policy errors.
- **Separate VLM-guided bottle-handoff experiment:** We saw the arm take and return a bottle, but changing hand position and adding visible hands exposed weaknesses in choosing the receiving hand and following the one-arm instruction. Release timing also broke down on one attempt. These are observations of the system in that setup, not a measured error rate or a claim about all VLMs. [Bottle-handoff field notes](https://github.com/Saldwais/maker-arm-bottle-handoff/blob/main/README.md)

The tests are ongoing. I’m publishing the failures alongside the progress so the next experiments can test which problems come from perception, instructions, low-level control, or hardware setup.

## The task and the setup

- **First skill:** Pick up a sock and place it in a marked area.
- **Full task:** Find matching socks and group them in four taped zones on the right. Put unmatched socks in the left area. Pairing is the goal, not a demonstrated result.
- **Hardware:** SO-101 leader and follower arms. On Windows, the leader was COM3 and the follower was COM5.
- **Two cameras, no third camera:** One overhead and one mounted at the gripper. The merged data used both 640 × 480 RGB streams at 15 FPS and six action/state channels.

### What reconnecting the cameras exposed

I had to reconnect the cameras before runs and check which physical view the computer had assigned to OpenCV device index 0, 1, or 2. A device index is what the operating system uses to open a camera. A name like `camera0` is the model’s observation key. They do not have to match.

| Expected model input | Physical view | Device index in my final setup |
| --- | --- | --- |
| `observation.images.camera0` | Gripper-side view | 2 |
| `observation.images.camera1` | Overhead view | 0 |

Earlier recording attempts used other indices. The policy trained on the two correctly mapped feeds. Reconnecting cameras, finding the correct feed, and setting the mapping were manual pieces of the deployment setup, not capabilities the policy learned. On my later rollout, getting the camera mapping right was still a blocker even after the model loaded.

| SO-101 hardware reference | Camera mount detail |
| --- | --- |
| ![Cropped SO-101 arm and work mat](media/so101-arm-reference.jpg) | ![Cropped close-up of the camera mount](media/so101-camera-mount.jpg) |

*These are earlier photos of my SO-101 hardware, not frames from the sock trials. Original sock-trial footage is not included in this update.*

## What I ran on my laptop

I used Astron as an assistant to organize and troubleshoot the local training. LeRobot ran ACT on my laptop CPU. I did not use a GPU or cloud training.

My recording folders show **45 saved sock episode entries, or 46 with a camera-test episode**. That includes 22 in `socks-training-20`, 20 across the two sessions I merged for this ACT run, and three earlier single-episode recordings. I haven’t deduplicated entries across folders. The run described below used the merged **20-episode** dataset, not all saved episodes.

| Stage | What the records show |
| --- | --- |
| Capture and merge | Two recorded sessions merged into `local/socks-act-merged-20`: 20 episodes, 35,974 frames, two cameras. |
| CPU smoke test | 20 ACT optimization steps, batch size 2, PyAV video decoding. The last-checkpoint symlink hit a Windows privilege error. |
| Longer CPU training | A 5,000-step checkpoint was saved. A later continuation resumed at 17,000 steps and saved the 20,000-step checkpoint. The final logged training loss was 0.223. |
| Offline comparison | Each checkpoint predicted one action on the same 20 evenly spaced recorded frames, resetting the policy for each frame. The frames came from the same merged dataset used for training. |
| Physical rollout | The 20,000-step model loaded, but the rollout hit a follower-port problem and then a camera-mapping error. No verified autonomous pickup or pairing was recorded in that attempt. |

[Full results and per-joint errors](RESULTS.md) · [Dataset metadata](dataset_summary.json) · [Trial log template](trials-template.csv)

## What worked

- The two-camera setup recorded a gripper view and an overhead view without a third device. I could train the ACT checkpoints entirely on my laptop CPU, with Astron assisting the setup and troubleshooting. No GPU or cloud training service was used.
- The offline checkpoint comparison was repeatable on the same sampled frames and showed a mixed result. Five channels improved, while wrist roll got worse.
- I can reuse the published tools for recording, merging, training, offline comparison, and logging the next physical trials.

## What didn’t

- **Ordinary changes in the room were enough to make the setup unreliable in my trials.** I saw problems as objects or furniture moved, the floor changed, and lighting shifted between room lights, sunlight, and dim or dark conditions. Sock color, angle, and fold changed too. These changes sometimes happened together, so I haven’t measured how much each one contributed.
- Every run involved reconnecting both cameras and checking the device indices. The policy expected the same two named views it trained on. Camera reconnection, device identification, and remapping were manual parts of my deployment workflow, not capabilities ACT was trained to perform. A missing or swapped feed is a setup failure, not evidence that the policy couldn’t grasp a sock.
- The later physical rollout hit COM5 and camera-mapping issues. It didn’t produce a verified autonomous pickup or pairing result.
- The offline comparison used 20 frames from the training dataset. It measured action prediction under familiar inputs, not the ability to recover from a missed grasp, complete a sequence, or generalize to a different background, color, or fold.

## What it still needs

1. **A camera preflight.** Identify cameras by a stable device or physical port when available. Confirm the overhead and gripper views with a live preview, check frame size and rate against the checkpoint’s configuration, and don’t start the arm if a feed is missing or swapped.
2. **A repeatable pickup-and-place baseline.** Keep the checkpoint, camera mounting, and table layout fixed. Log approach, grasp, lift, and placement separately before adding the matching task.
3. **Held-out physical trials.** Test one factor at a time: background objects or furniture, floor, room lighting or sunlight, color with the sock otherwise matched as closely as possible, or starting pose and fold. Hold out complete episodes and sock examples rather than random frames. Use the [trial log](trials-template.csv) to report successes out of attempts and list setup aborts separately from policy failures.
4. **Missed-grasp recovery and pair matching.** After measuring where pickup fails, test a way to detect a miss, stop safely, and retry within a fixed limit. Once single-sock pickup and placement are repeatable, test whether the robot selects the matching sock and places both in the right zone without help.

I’m still working on this. I’ll turn the repeated hardware trials into a case study with representative footage when it’s available.

## Reuse the code

To use the 20,000-step checkpoint without training again, see the [SO-101 inference guide](INFERENCE.md). The checkpoint download is pending.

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
