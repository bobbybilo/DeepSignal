# DeepSignal — Acoustic Spectrum Analyzer

An AI-assisted educational signal-processing project that detects a dominant acoustic tone in noisy synthetic hydrophone data.

## What it demonstrates

- Deterministic signal synthesis with multiple tones and Gaussian noise
- DC removal and a Hann window to reduce spectral leakage
- Direct discrete Fourier transform over a configurable frequency band
- Single-sided amplitude estimation, dominant-peak selection and an approximate peak-to-floor statistic
- CSV export for plotting and reproducible analysis

```mermaid
flowchart LR
  A[Synthetic samples] --> B[Remove DC]
  B --> C[Hann window]
  C --> D[Frequency scan]
  D --> E[Peak and CSV]
```

## Run and test

Python 3.10+, standard library only.

```sh
python main.py --noise 0.4 --csv spectrum.csv
python -m unittest -v
```

Default experiment: a 120 Hz tone of amplitude 1, a weaker 185 Hz tone, and seeded noise at a 1 kHz sample rate. The tests check recovery across five deterministic noise realizations, amplitude calibration, DC rejection and invalid frequencies.

## Engineering notes

Each requested frequency is evaluated by summing its in-phase and quadrature components. The Hann window lowers leakage, at the expense of a wider main lobe. Complexity is O(NF) for N samples and F trial frequencies; an FFT would be faster for large uniformly spaced scans.

The peak-to-floor value is a diagnostic amplitude ratio, not a calibrated physical SNR. Data are synthetic, not measured ocean recordings. The estimator returns a peak even in noise-only input, so it is not a validated detection or classification system.

## Next experiment

Compare rectangular and Hann windows using off-bin tones; then evaluate precision and recall on labeled, real hydrophone recordings.
