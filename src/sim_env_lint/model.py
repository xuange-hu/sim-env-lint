"""Config model: simulation environment configs, normalized from YAML/JSON
and Gazebo SDF/URDF XML."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


class ConfigError(ValueError):
    """Raised when a sim environment config cannot be parsed or is malformed."""


@dataclass
class Recording:
    camera_dir: str = ""
    lidar_dir: str = ""
    retention_days: int = 0
    size_cap_gb: int = 0


@dataclass
class Physics:
    host: str = "127.0.0.1"
    port: int = 0


@dataclass
class Config:
    path: str = ""
    recording: Recording = field(default_factory=Recording)
    storage_access_control: bool = False
    physics: Physics = field(default_factory=Physics)
    remote_resources: list = field(default_factory=list)
    raw: dict = field(default_factory=dict)


def _extract_mapping(data: dict) -> Config:
    cfg = Config()
    rec = data.get("recording", {}) or {}
    if isinstance(rec, dict):
        cfg.recording = Recording(
            camera_dir=str(rec.get("camera_dir", "")),
            lidar_dir=str(rec.get("lidar_dir", "")),
            retention_days=int(rec.get("retention_days", 0) or 0),
            size_cap_gb=int(rec.get("size_cap_gb", 0) or 0),
        )
    stor = data.get("storage", {}) or {}
    if isinstance(stor, dict):
        cfg.storage_access_control = bool(stor.get("access_control", False))
    phy = data.get("physics", {}) or {}
    if isinstance(phy, dict):
        cfg.physics = Physics(
            host=str(phy.get("host", "127.0.0.1")),
            port=int(phy.get("port", 0) or 0),
        )
    res = data.get("resources") or []
    cfg.remote_resources = [str(r) for r in res]
    cfg.raw = data
    return cfg


def _extract_from_sdf(text: str) -> Config:
    """Gazebo SDF/URDF: <include><uri> (remote fetch), <sensor>, plugin ports."""
    cfg = Config()
    for m in re.finditer(r"<uri>([^<]+)</uri>", text):
        uri = m.group(1).strip()
        if uri.startswith(("http://", "https://")):
            cfg.remote_resources.append(uri)
    for m in re.finditer(r"<sensor[^>]*name=\"([^\"]+)\"[^>]*>", text):
        name = m.group(1)
        if any(k in name.lower() for k in ("camera", "lidar", "depth")):
            if not cfg.recording.camera_dir:
                cfg.recording.camera_dir = f"sensor:{name}"
    for m in re.finditer(r"<host[^>]*>([^<]+)</host>", text):
        cfg.physics.host = m.group(1).strip()
    cfg.raw = {"_format": "sdf"}
    return cfg


def load(path: str | Path) -> Config:
    p = Path(path)
    if not p.exists():
        raise ConfigError(f"no such file: {p}")
    try:
        text = p.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise ConfigError(f"unreadable: {exc}") from exc
    stripped = text.lstrip()
    if stripped.startswith("<"):
        cfg = _extract_from_sdf(text)
        cfg.path = str(p)
        return cfg
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        try:
            import yaml  # type: ignore

            data = yaml.safe_load(text)
        except ImportError as exc:
            raise ConfigError("file is neither XML nor YAML/JSON (PyYAML not installed)") from exc
        except Exception as exc:
            raise ConfigError(f"malformed YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError("config root must be a mapping")
    cfg = _extract_mapping(data)
    cfg.path = str(p)
    return cfg
