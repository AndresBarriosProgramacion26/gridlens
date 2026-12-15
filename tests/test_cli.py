from gridlens.cli import main
from gridlens.reports import html_report


def test_generate_and_analyze_clean(tmp_path, capsys):
    csv_path = tmp_path / "clean.csv"
    assert main(["generate", str(csv_path), "--duration", "1", "--fs", "10000"]) == 0
    assert main([
        "analyze", str(csv_path), "--interval", "1",
        "--report", str(tmp_path / "report.html"),
        "--json", str(tmp_path / "result.json"),
    ]) == 0
    output = capsys.readouterr().out
    assert "EN 50160" in output
    assert (tmp_path / "report.html").exists()
    assert (tmp_path / "result.json").exists()


def test_generate_distorted_and_bad_file(tmp_path):
    csv_path = tmp_path / "distorted.csv"
    assert main([
        "generate", str(csv_path), "--duration", "1", "--fs", "10000",
        "--harmonic", "5=0.12",
    ]) == 0
    assert main(["analyze", str(csv_path), "--interval", "1"]) == 1
    assert main(["analyze", str(tmp_path / "missing.csv")]) == 2


def test_analyze_recording_shorter_than_one_window(tmp_path, capsys):
    csv_path = tmp_path / "short.csv"
    assert main([
        "generate", str(csv_path), "--duration", "0.1", "--fs", "10000",
    ]) == 0
    for standard in (["en50160"], ["ieee519", "--bus-kv", "0.4"]):
        code = main(["analyze", str(csv_path), "--standard", *standard])
        assert code == 2
        assert "too short" in capsys.readouterr().err


def test_analyze_report_uses_custom_nominal_voltage(tmp_path, monkeypatch):
    csv_path = tmp_path / "120v.csv"
    report_path = tmp_path / "report.html"
    assert main([
        "generate", str(csv_path), "--duration", "1", "--fs", "10000",
        "--rms", "120",
    ]) == 0

    captured_limits = []

    def capture_figure(figure):
        axis = figure.axes[0]
        if axis.get_ylabel() == "RMS voltage (V)" and axis.patches:
            patch = axis.patches[0]
            captured_limits.append(
                (patch.get_y(), round(patch.get_y() + patch.get_height(), 8))
            )
        html_report.plt.close(figure)
        return ""

    monkeypatch.setattr(html_report, "_figure_png", capture_figure)

    assert main([
        "analyze", str(csv_path), "--nominal", "120", "--interval", "1",
        "--report", str(report_path),
    ]) == 0

    assert report_path.exists()
    assert captured_limits == [(108.0, 132.0)]


def test_ieee519_report_does_not_show_rms_voltage_tolerance_band(
    tmp_path, monkeypatch
):
    csv_path = tmp_path / "120v.csv"
    report_path = tmp_path / "report.html"
    assert main([
        "generate", str(csv_path), "--duration", "1", "--fs", "10000",
        "--rms", "120",
    ]) == 0

    rms_patch_counts = []

    def capture_figure(figure):
        axis = figure.axes[0]
        if axis.get_ylabel() == "RMS voltage (V)":
            rms_patch_counts.append(len(axis.patches))
        html_report.plt.close(figure)
        return ""

    monkeypatch.setattr(html_report, "_figure_png", capture_figure)

    assert main([
        "analyze", str(csv_path), "--standard", "ieee519", "--bus-kv", "0.4",
        "--report", str(report_path),
    ]) == 0

    assert rms_patch_counts == [0]
