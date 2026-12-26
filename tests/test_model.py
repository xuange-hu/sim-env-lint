from sim_env_lint.model import Config, ConfigError, load


def test_load_yaml(tmp_path):
    p = tmp_path / "w.yaml"
    p.write_text(
        "recording:\n"
        "  camera_dir: /data/cam\n"
        "  retention_days: 0\n"
        "physics:\n"
        "  host: 0.0.0.0\n"
        "  port: 11345\n"
        "resources:\n"
        "  - https://example.com/meshes/factory.stl\n",
        encoding="utf-8",
    )
    cfg = load(p)
    assert isinstance(cfg, Config)
    assert cfg.recording.camera_dir == "/data/cam"
    assert cfg.recording.retention_days == 0
    assert cfg.physics.host == "0.0.0.0"
    assert cfg.remote_resources == ["https://example.com/meshes/factory.stl"]


def test_load_json(tmp_path):
    import json

    p = tmp_path / "w.json"
    p.write_text(json.dumps({
        "recording": {"lidar_dir": "/data/lidar", "retention_days": 30, "size_cap_gb": 100},
        "storage": {"access_control": True},
    }), encoding="utf-8")
    cfg = load(p)
    assert cfg.recording.lidar_dir == "/data/lidar"
    assert cfg.recording.retention_days == 30
    assert cfg.storage_access_control is True


def test_load_sdf_xml(tmp_path):
    p = tmp_path / "w.world"
    p.write_text(
        '<sdf version="1.8">\n'
        '  <include>\n'
        '    <uri>https://example.com/worlds/factory.world</uri>\n'
        "  </include>\n"
        '  <sensor name="camera" type="camera">\n'
        "  </sensor>\n"
        "</sdf>\n",
        encoding="utf-8",
    )
    cfg = load(p)
    assert cfg.remote_resources == ["https://example.com/worlds/factory.world"]
    assert cfg.recording.camera_dir == "sensor:camera"


def test_missing_file(tmp_path):
    import pytest

    with pytest.raises(ConfigError):
        load(tmp_path / "gone.yaml")


def test_malformed_root(tmp_path):
    import json

    p = tmp_path / "bad.json"
    p.write_text("[]", encoding="utf-8")
    import pytest

    with pytest.raises(ConfigError):
        load(p)
