from sim_env_lint.cli import main


def _write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


VULN = (
    "recording:\n"
    "  camera_dir: /data/cam\n"
    "  retention_days: 0\n"
    "  size_cap_gb: 0\n"
    "storage:\n"
    "  access_control: false\n"
    "physics:\n"
    "  host: 0.0.0.0\n"
    "  port: 11345\n"
    "resources:\n"
    "  - https://example.com/meshes/factory.stl\n"
)


def test_scan_reports_and_exit_code(tmp_path, capsys):
    p = _write(tmp_path, "w.yaml", VULN)
    assert main(["scan", str(p)]) == 1
    out = capsys.readouterr().out
    assert "SE001" in out and "SE002" in out and "SE003" in out


def test_scan_clean_exit_zero(tmp_path, capsys):
    p = _write(tmp_path, "w.yaml", (
        "recording:\n"
        "  camera_dir: /data/cam\n"
        "  retention_days: 30\n"
        "  size_cap_gb: 100\n"
        "storage:\n"
        "  access_control: true\n"
        "physics:\n"
        "  host: 127.0.0.1\n"
        "  port: 11345\n"
    ))
    assert main(["scan", str(p)]) == 0
    assert "no findings" in capsys.readouterr().out


def test_missing_path_exit_two(tmp_path, capsys):
    assert main(["scan", str(tmp_path / "gone.yaml")]) == 2
    assert "no such file" in capsys.readouterr().err


def test_rules_subcommand(tmp_path, capsys):
    assert main(["rules"]) == 0
    out = capsys.readouterr().out
    assert "SE001" in out and "SE005" in out


def test_no_command_is_usage_error(capsys):
    import pytest

    with pytest.raises(SystemExit):
        main([])


def test_output_file(tmp_path):
    p = _write(tmp_path, "w.yaml", VULN)
    out = tmp_path / "report.txt"
    assert main(["scan", str(p), "-o", str(out)]) == 1
    assert "SE001" in out.read_text(encoding="utf-8")
