"""Offline diagnostics for the Colab driving simulation. Standard library only."""
import argparse
import csv
import json
import math
from collections import Counter
from contextlib import contextmanager

FIELDS = ("frame", "state", "target_kph", "speed_kph", "steering_deg")


@contextmanager
def record(path):
    """Yield a per-frame callback and close the log even on interruption."""
    with open(path, "w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        yield lambda *values: writer.writerow(values)


def summarize(stream):
    rows = csv.DictReader(stream)
    if rows.fieldnames != list(FIELDS):
        raise ValueError("Expected header " + ",".join(FIELDS))
    counts = Counter()
    changes = []
    previous = None
    moving = 0
    error = peak = 0.0
    for row in rows:
        try:
            frame = int(row["frame"])
            state = row["state"]
            target, speed, angle = (float(row[key]) for key in FIELDS[2:])
            if None in row or state not in ("DRIVE", "FOLLOW", "STOP"):
                raise ValueError
            if not all(map(math.isfinite, (target, speed, angle))):
                raise ValueError
            if min(frame, target, speed) < 0 or (previous and frame <= previous[0]):
                raise ValueError
        except (ValueError, TypeError) as exc:
            raise ValueError(f"Invalid telemetry at line {rows.line_num}") from exc
        if previous:
            if previous[1] != state:
                changes.append(dict(frame=frame, before=previous[1], after=state))
            peak = max(peak, abs(angle - previous[2]))
        previous = frame, state, angle
        counts[state] += 1
        moving += int(state == "STOP" and speed > 0)
        error += abs(target - speed)
    total = sum(counts.values())
    if not total:
        raise ValueError("No frames recorded")
    return dict(frames=total, frames_by_state=dict(counts), transitions=changes,
                moving_stop_frames=moving, mean_absolute_speed_error_kph=round(error / total, 3),
                max_steering_step_deg=round(peak, 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    args = parser.parse_args()
    try:
        with open(args.csv_file, newline="", encoding="utf-8-sig") as log:
            print(json.dumps(summarize(log), indent=2))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
