from __future__ import annotations

import argparse
import csv
import json
import wave
from pathlib import Path

import numpy as np


def read_wav(path: Path):
    with wave.open(str(path), "rb") as wav:
        channels = wav.getnchannels()
        width = wav.getsampwidth()
        rate = wav.getframerate()
        frames = wav.getnframes()
        raw = wav.readframes(frames)
    data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    data = data.reshape(-1, channels)
    return data, channels, width, rate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root")
    parser.add_argument("--json", required=True)
    args = parser.parse_args()
    root = Path(args.root)

    with (root / "Audio_Catalog.csv").open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    listed = {row["File"] for row in rows}
    wavs = {path.relative_to(root).as_posix() for path in root.rglob("*.wav")}
    errors: list[str] = []
    warnings: list[str] = []
    files = []

    if len(listed) != len(rows):
        errors.append("Catalog contains duplicate file names")
    if listed != wavs:
        errors.append(f"Catalog mismatch missing={sorted(listed-wavs)} unlisted={sorted(wavs-listed)}")

    for row in rows:
        path = root / row["File"]
        data, channels, width, rate = read_wav(path)
        duration = len(data) / rate
        peak = float(np.max(np.abs(data)))
        rms = float(np.sqrt(np.mean(data * data)))
        boundary_jump = float(np.max(np.abs(data[0] - data[-1])))
        clipped = int(np.count_nonzero(np.abs(data) >= 0.9999))
        loop = row["Loop"] == "Yes"

        if channels != 2 or width != 2 or rate != 48000:
            errors.append(f"{row['File']}: format {channels}ch/{width*8}bit/{rate}Hz")
        if duration < 0.04:
            errors.append(f"{row['File']}: duration too short {duration:.3f}s")
        if peak < 0.05 or rms < 0.001:
            errors.append(f"{row['File']}: effectively silent peak={peak:.4f} rms={rms:.4f}")
        if clipped:
            errors.append(f"{row['File']}: clipped_samples={clipped}")
        if loop and boundary_jump > 0.12:
            warnings.append(f"{row['File']}: loop boundary jump={boundary_jump:.4f}")

        files.append({
            "file": row["File"],
            "duration_seconds": round(duration, 3),
            "peak": round(peak, 4),
            "rms": round(rms, 4),
            "loop": loop,
            "boundary_jump": round(boundary_jump, 4),
            "bytes": path.stat().st_size,
        })

    report = {
        "root": str(root.resolve()),
        "catalog_count": len(rows),
        "wav_count": len(wavs),
        "total_duration_seconds": round(sum(item["duration_seconds"] for item in files), 3),
        "total_bytes": sum(item["bytes"] for item in files),
        "errors": errors,
        "warnings": warnings,
        "files": files,
    }
    Path(args.json).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("catalog_count", "wav_count", "total_duration_seconds", "total_bytes", "errors", "warnings")}, ensure_ascii=False, indent=2))
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()
