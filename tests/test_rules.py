from sim_env_lint.model import Config, Physics, Recording
from sim_env_lint.rules import RULES, check_config


def _cfg(**kw):
    base = dict(path="w.yaml")
    base.update(kw)
    return Config(**base)


def test_clean_config_is_silent():
    cfg = _cfg(
        recording=Recording(camera_dir="/data/cam", retention_days=30, size_cap_gb=100),
        storage_access_control=True,
        physics=Physics(host="127.0.0.1", port=11345),
    )
    assert check_config(cfg) == []


def test_se001_no_retention():
    cfg = _cfg(recording=Recording(camera_dir="/data/cam", retention_days=0))
    assert any(i.rule == "SE001" for i in check_config(cfg))


def test_se001_silent_with_retention():
    cfg = _cfg(recording=Recording(camera_dir="/data/cam", retention_days=30))
    assert all(i.rule != "SE001" for i in check_config(cfg))


def test_se002_all_interfaces():
    cfg = _cfg(physics=Physics(host="0.0.0.0"))
    assert any(i.rule == "SE002" for i in check_config(cfg))


def test_se002_silent_local():
    cfg = _cfg(physics=Physics(host="127.0.0.1"))
    assert all(i.rule != "SE002" for i in check_config(cfg))


def test_se003_remote_resource():
    cfg = _cfg(remote_resources=["https://example.com/meshes/factory.stl"])
    assert any(i.rule == "SE003" for i in check_config(cfg))


def test_se004_no_access_control():
    cfg = _cfg(
        recording=Recording(camera_dir="/data/cam", retention_days=30),
        storage_access_control=False,
    )
    assert any(i.rule == "SE004" for i in check_config(cfg))


def test_se004_silent_with_control():
    cfg = _cfg(
        recording=Recording(camera_dir="/data/cam", retention_days=30),
        storage_access_control=True,
    )
    assert all(i.rule != "SE004" for i in check_config(cfg))


def test_se005_unbounded_storage():
    cfg = _cfg(recording=Recording(camera_dir="/data/cam", retention_days=30, size_cap_gb=0))
    assert any(i.rule == "SE005" for i in check_config(cfg))


def test_rules_table_complete():
    ids = {r[0] for r in RULES}
    assert {"SE001", "SE002", "SE003", "SE004", "SE005"} == ids
