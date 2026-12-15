import numpy as np
import pandas as pd

from gridlens.reports import build_report, html_report, write_report
from gridlens.standards.base import Check, ComplianceResult
from gridlens.waveform import Waveform


def test_html_report_escape_and_write(tmp_path):
    result = ComplianceResult(
        "Test",
        [Check("Voltage", "Check", "230", "230", "V", True)],
        {},
    )
    html = build_report(result, title="<script>alert('x')</script>")
    assert "<script>" not in html
    assert "PASS" in html
    output = tmp_path / "report.html"
    write_report(output, result, intervals=None)
    assert output.read_text(encoding="utf-8").startswith("<!doctype html>")


def test_html_report_with_intervals(tmp_path):
    result = ComplianceResult(
        "Test",
        [Check("Voltage", "Check", "230", "250", "V", False)],
        {},
    )
    intervals = pd.DataFrame({
        "start": [0.0, 600.0],
        "urms": [230.0, 231.0],
        "freq": [50.0, 50.0],
        "thd": [1.0, 1.0],
        "h2": [0.1, 0.1],
    })
    html = build_report(result, intervals=intervals)
    assert "FAIL" in html


def test_rms_chart_limits_follow_nominal_voltage(monkeypatch):
    result = ComplianceResult("Test", [], {})
    intervals = pd.DataFrame({"start": [0.0], "urms": [120.0]})
    captured_limits = []

    def capture_figure(figure):
        axis = figure.axes[0]
        if axis.patches:
            patch = axis.patches[0]
            captured_limits.append(
                (patch.get_y(), round(patch.get_y() + patch.get_height(), 8))
            )
        html_report.plt.close(figure)
        return ""

    monkeypatch.setattr(html_report, "_figure_png", capture_figure)

    default_html = build_report(result, intervals=intervals)
    custom_html = build_report(
        result, intervals=intervals, nominal_voltage=120.0
    )

    assert '<img alt="RMS trend"' in default_html
    assert '<img alt="RMS trend"' in custom_html
    assert captured_limits == [(207.0, 253.0), (108.0, 132.0)]


def test_waveform_figure_zooms_into_first_0_2_seconds(monkeypatch):
    t = np.arange(600_000) / 10_000
    wave = Waveform(t=t, voltage=np.sin(2 * np.pi * 50 * t))
    captured = {}

    def capture_figure(figure):
        captured["time"] = figure.axes[0].lines[0].get_xdata()
        captured["xlabel"] = figure.axes[0].get_xlabel()
        html_report.plt.close(figure)
        return ""

    monkeypatch.setattr(html_report, "_figure_png", capture_figure)

    html_report._wave_figure(wave)

    assert captured["time"][0] == 0
    assert captured["time"][-1] <= 0.2
    assert captured["time"][-1] > 0.19
    assert captured["xlabel"] == "Time (s), first 0.2 s"
