"""Synthetic hydrophone tone analysis using a windowed direct DFT."""
from dataclasses import dataclass
import argparse
import csv
import math
import random
from pathlib import Path


@dataclass(frozen=True)
class Peak:
    frequency_hz: float
    amplitude: float


def spectrum(samples, rate, frequencies):
    """Return single-sided amplitude estimates at requested positive frequencies."""
    samples = list(samples)
    frequencies = list(frequencies)
    if len(samples) < 3 or not math.isfinite(rate) or rate <= 0:
        raise ValueError("Need at least three samples and a positive sampling rate")
    if not all(math.isfinite(x) for x in samples):
        raise ValueError("Samples must be finite")
    if not frequencies or any(not 0 < f < rate / 2 for f in frequencies):
        raise ValueError("Frequencies must be strictly between zero and Nyquist")
    mean = sum(samples) / len(samples)
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (len(samples) - 1))
              for i in range(len(samples))]
    signal = [(x - mean) * w for x, w in zip(samples, window)]
    scale = 2 / sum(window)
    peaks = []
    for f in frequencies:
        real = sum(x * math.cos(2 * math.pi * f * i / rate) for i, x in enumerate(signal))
        imag = sum(x * math.sin(2 * math.pi * f * i / rate) for i, x in enumerate(signal))
        peaks.append(Peak(f, scale * math.hypot(real, imag)))
    return peaks


def detect(samples, rate, frequencies):
    """Compatibility interface: return the strongest tested frequency."""
    return max(spectrum(samples, rate, frequencies), key=lambda p: p.amplitude).frequency_hz


def synthesize(rate=1000, seconds=1.0, tones=((120, 1.0), (185, 0.35)),
               noise=0.4, seed=42):
    if rate <= 0 or seconds <= 0 or noise < 0:
        raise ValueError("Invalid sample parameters")
    rng = random.Random(seed)
    return [sum(a * math.sin(2 * math.pi * f * i / rate) for f, a in tones)
            + rng.gauss(0, noise) for i in range(round(rate * seconds))]


def analyze(samples, rate, low=80, high=220):
    if low > high:
        raise ValueError("low must not exceed high")
    peaks = spectrum(samples, rate, range(low, high + 1))
    best = max(peaks, key=lambda p: p.amplitude)
    # Exclude the dominant lobe when estimating the typical off-peak floor.
    width = 2 * rate / len(samples)
    off_peak = sorted(p.amplitude for p in peaks if abs(p.frequency_hz - best.frequency_hz) > width)
    floor = off_peak[len(off_peak) // 2] if off_peak else 0
    ratio_db = 20 * math.log10(max(best.amplitude, 1e-12) / max(floor, 1e-12))
    return best, ratio_db, peaks


def demo():
    best, ratio, _ = analyze(synthesize(), 1000)
    print(f"Detected tone: {best.frequency_hz:.0f} Hz | amplitude: {best.amplitude:.3f} | peak/floor: {ratio:.1f} dB")
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rate", type=int, default=1000)
    parser.add_argument("--seconds", type=float, default=1)
    parser.add_argument("--noise", type=float, default=0.4)
    parser.add_argument("--low", type=int, default=80)
    parser.add_argument("--high", type=int, default=220)
    parser.add_argument("--csv", type=Path, help="Write frequency/amplitude spectrum")
    args = parser.parse_args()
    try:
        signal = synthesize(args.rate, args.seconds, noise=args.noise)
        best, ratio, peaks = analyze(signal, args.rate, args.low, args.high)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"{best.frequency_hz:.0f} Hz, amplitude={best.amplitude:.3f}, peak/floor={ratio:.1f} dB")
    if args.csv:
        with args.csv.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["frequency_hz", "amplitude"])
            writer.writerows((p.frequency_hz, p.amplitude) for p in peaks)


if __name__ == "__main__":
    main()
