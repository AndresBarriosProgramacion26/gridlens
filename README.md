# GridLens

[![PyPI](https://img.shields.io/pypi/v/gridlens)](https://pypi.org/project/gridlens/)
[![CI](https://github.com/bhuvi-777/gridlens/actions/workflows/tests.yml/badge.svg)](https://github.com/bhuvi-777/gridlens/actions/workflows/tests.yml)
[![License](https://img.shields.io/github/license/bhuvi-777/gridlens)](LICENSE)

![GridLens HTML compliance report screenshot](https://raw.githubusercontent.com/bhuvi-777/gridlens/main/docs/images/report-preview.png)

Vendor-neutral Python power-quality analysis, standards checks, and reports from waveform files.

## Quickstart

Install from PyPI and try the demo:

```bash
pip install gridlens
gridlens generate demo.csv --duration 60 --harmonic 5=0.04
gridlens analyze demo.csv --interval 10 --report report.html
```

For COMTRADE files, install the optional extra with `pip install "gridlens[comtrade]"`.

The generated report is indicative for this short demo recording. For a full
assessment, use an appropriately long recording and verify results against the
official standard and certified instruments.

## Why GridLens?

Power-quality tools are often tied to a particular instrument. GridLens aims
to provide a free, scriptable layer for analyzing waveform data from multiple
sources, with reusable metrics, event detection, standards checks, and reports.

## Python example

```python
from gridlens.generator import sine_wave
from gridlens.metrics import power_factor, rms, thd

t, v = sine_wave(rms=230, harmonics={5: 0.08})   # 230 V with 8 % 5th harmonic
_, i = sine_wave(rms=10, phase=-0.5)             # 10 A, lagging

print(f"Voltage RMS:  {rms(v):.1f} V")
print(f"Voltage THD:  {thd(v, fs=10_000):.2%}")
print(f"Power factor: {power_factor(v, i):.3f}")
```

For three-phase voltage unbalance, use line-to-line RMS magnitudes for
NEMA or fundamental phasors in ABC order for the voltage unbalance factor
(VUF). Both functions return ratios. Only the phasor calculation accounts
for phase angles.

```python
from cmath import rect
from math import tau
from gridlens.metrics import voltage_unbalance_nema, voltage_unbalance_vuf

print(f"{voltage_unbalance_nema(460, 470, 450):.2%}")  # 2.17%
b = rect(230, -tau / 3)
c = rect(230, tau / 3)
print(f"{voltage_unbalance_vuf(230, b, c):.2%}")  # 0.00%
```

Load your own data:

```python
from gridlens.loaders import load_csv

wave = load_csv("capture.csv", voltage_col="v", current_col="i", fs=10_000)
```

## Analyze a file

```bash
gridlens analyze capture.csv --standard en50160 --nominal 230 --freq 50
gridlens analyze capture.csv --standard ieee519 --bus-kv 11 --report report.html
```

The HTML RMS chart scales the EN 50160 +/-10% reference band to `--nominal`.
IEEE 519 reports distortion limits and therefore do not show an RMS voltage band.

## Standards supported

| Standard | Status |
| --- | --- |
| EN 50160 | Implemented for LV voltage, frequency, THD and harmonics |
| IEEE 519-2014/2022 | Voltage distortion implemented; current TDD planned |
| India CEA/grid code | Planned; limits are not implemented |

> Engineering guidance only. Compliance claims must be verified against the
> official standard text and edition, applicable system scope, and certified instruments.

## Roadmap

- [x] Synthetic waveform generator
- [x] RMS, THD, active/reactive/apparent power, power factor
- [x] CSV loader
- [x] Sag, swell and interruption detection
- [x] EN 50160 and IEEE 519 voltage compliance checks
- [ ] IEEE 519 current distortion (TDD)
- [ ] Indian grid code limits
- [x] COMTRADE loading (optional `comtrade`)
- [x] HTML compliance reports
- [x] Command-line tool
- [ ] PDF report and web UI

## Development

To work on GridLens itself, install it from a clone in editable mode:

```bash
git clone https://github.com/bhuvi-777/gridlens.git
cd gridlens
pip install -e ".[dev]"
pytest
```

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md)
for setup and contribution steps. Pull requests must pass CI before merging.

## License

MIT
