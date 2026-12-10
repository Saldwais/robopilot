# SO-101 sock ACT — evidence log

## Recording and training

- Early recording attempts encountered robot-type, PowerShell quoting, and camera capture issues.
- On November 24, the two sent-action sessions `socks-sent-actions-20261122-213531-301002` and `socks-sent-actions-20261122-223119-755593` merged to 20 episodes and 35,974 frames. A local sample check found six values per action/state and two RGB camera images of size 640 × 480.
- The CPU smoke test reached 20 optimization steps, then Windows rejected creation of the `last` checkpoint symlink (WinError 1314). The numeric checkpoint directory and checkpoint pointer are separate. PyAV was used because torchcodec was not available in that environment.
- I saved a 5,000-step checkpoint, continued training, and resumed the final 3,000-step segment from step 17,000. The console reports a checkpoint at step 20,000 and a final logged training loss of 0.223. These are training records, not a physical success metric.

## Recorded-frame checkpoint comparison

The original Python comparison used 20 evenly spaced frame indices from the merged training dataset. For each frame it reset the policy, preprocessed the two images and robot state, predicted an action, postprocessed it, and compared it against the recorded action. The table reports mean absolute error on the dataset’s per-channel action scale, with the percentage change relative to step 5,000. Smaller is better. These frames were not a held-out test set. This is not a multi-step rollout or evidence of robustness to a new background or sock.

| Action channel | 5,000 steps | 20,000 steps | Change in error |
| --- | ---: | ---: | ---: |
| Shoulder pan | 5.980 | 4.541 | −24.1% |
| Shoulder lift | 8.362 | 4.254 | −49.1% |
| Elbow flex | 17.969 | 4.967 | −72.4% |
| Wrist flex | 10.534 | 7.109 | −32.5% |
| Wrist roll | 10.240 | 11.009 | +7.5% |
| Gripper | 2.546 | 2.124 | −16.6% |

## Hardware attempts and next measurements

Earlier short supervised runs were reported with safety clamping and a return-to-home behavior. Sock pickup and pairing were not confirmed. The later 20,000-step rollout loaded the model but hit serial-port and camera-mapping errors. No completion rate can be calculated from the available records.

Use [trials-template.csv](trials-template.csv) for repeated tests. Keep checkpoint and setup fixed across matched comparisons, vary one condition at a time, record the trial count, retain aborted trials with the reason, and report success by stage. Score an entire trial successful only when the assigned sock ends in the correct destination without manual assistance. A reported pairing success also requires selecting the correct matching sock, not just placing items in the same area.

Raw dataset, original calibration, weights, and sock-trial video are not included in this update.
