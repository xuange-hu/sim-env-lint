"""Rules: SE001 recording retention, SE002 engine network exposure,
SE003 remote resource fetch, SE004 storage access control, SE005 unbounded storage."""
from __future__ import annotations

from dataclasses import dataclass

from .model import Config


@dataclass
class Issue:
    rule: str
    severity: str
    message: str
    fix: str
    where: str = ""


def check_config(cfg: Config) -> list[Issue]:
    out: list[Issue] = []

    # SE001 — sensor recordings retained with no retention policy
    has_recordings = bool(cfg.recording.camera_dir or cfg.recording.lidar_dir)
    if has_recordings and cfg.recording.retention_days == 0:
        out.append(Issue(
            "SE001", "critical",
            "camera/lidar recordings are retained with no retention policy",
            "set retention_days to a finite value and add a purge job",
            cfg.path,
        ))

    # SE002 — physics engine bound to all interfaces
    if cfg.physics.host in ("0.0.0.0", "::", "*"):
        out.append(Issue(
            "SE002", "high",
            f"physics engine is bound to {cfg.physics.host} (network-exposed)",
            "bind to 127.0.0.1 or a private interface",
            cfg.path,
        ))

    # SE003 — remote resource fetched at load time
    for res in cfg.remote_resources:
        out.append(Issue(
            "SE003", "high",
            f"world fetches a remote resource at load time: {res}",
            "vendor the resource into the repo (pinned by hash) instead of fetching it",
            cfg.path,
        ))

    # SE004 — storage without access control
    if has_recordings and not cfg.storage_access_control:
        out.append(Issue(
            "SE004", "medium",
            "sim data assets are readable without access control",
            "enable access_control on the storage (or move data off shared mounts)",
            cfg.path,
        ))

    # SE005 — unbounded recording storage
    if has_recordings and cfg.recording.size_cap_gb == 0:
        out.append(Issue(
            "SE005", "medium",
            "recording storage is unbounded (size_cap_gb: 0)",
            "set a size cap and enforce it in the sim pipeline",
            cfg.path,
        ))

    return out


RULES = [
    ("SE001", "critical", "sensor recordings retained with no retention policy"),
    ("SE002", "high", "physics engine bound to all network interfaces"),
    ("SE003", "high", "world fetches remote resources at load time"),
    ("SE004", "medium", "sim data assets readable without access control"),
    ("SE005", "medium", "recording storage is unbounded"),
]
