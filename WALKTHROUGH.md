# Reading a simulated drive

Use [example.csv](example.csv) to trace how the planner’s target and the simulated vehicle speed change across four frames. These values are synthetic. You can reproduce the report without a camera, video download or trained model.

From the repository root, run

```sh
python telemetry.py example.csv
```

Compare the result with [example-report.json](example-report.json).

| Frame | Planner state | Target (km/h) | Simulated speed (km/h) | Steering (°) |
| ---: | --- | ---: | ---: | ---: |
| 0 | DRIVE | 40 | 36 | 1 |
| 1 | FOLLOW | 20 | 30 | −3 |
| 2 | STOP | 0 | 12 | −1 |
| 3 | STOP | 0 | 0 | 0 |

## What the report tells you

The planner changes state twice. At frame 1 the target falls to 20 km/h. At frame 2 the planner requests a stop while simulated speed is still 12 km/h. Speed reaches zero at frame 3, so only one frame counts toward `moving_stop_frames`.

The absolute speed errors are 4, 10, 12 and 0 km/h. Their average is **6.5 km/h**. The largest steering change is **4°**, from 1° to −3° between frames 0 and 1.

## Try a different stop

Copy the CSV and change only the final row to `3,STOP,0,2,0`. Run the same command with your copy. The moving STOP count should rise to two and the mean absolute speed error should rise to 7 km/h. The transition list should stay the same.

The CSV contains no timestamps. Frame counts alone cannot establish stopping time or distance. See the [recording instructions](README.md#record-a-simulation) for collecting samples from a runnable notebook.
