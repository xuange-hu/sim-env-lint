# sim-env-lint

Audit **embodied-AI simulation environment configs** (Gazebo worlds, Isaac Sim
USD/JSON configs) for the privacy issues that matter once robots train in
silicon: camera/LiDAR recordings kept forever with no retention policy, a
physics engine bound to all network interfaces, and world files that fetch
resources from remote URLs at load time.

Simulation is where the robot's training data lives. Audit it before it ships.

## Install

```bash
pip install sim-env-lint
```

## Quick start (中文)

```bash
# 审计一个仿真环境配置（YAML/JSON 或 Gazebo SDF/URDF XML）
sim-env-lint scan worlds/factory.world.yaml

# 传感器录制留存暴露时门禁失败
sim-env-lint scan worlds/ --fail-on high

# 列出规则
sim-env-lint rules
```

退出码：0 干净 · 1 有发现 · 2 用法/解析错误。

## Usage (English)

```bash
# audit one simulation environment config
sim-env-lint scan worlds/factory.world.yaml

# fail the gate on high findings
sim-env-lint scan worlds/ --fail-on high

# list the rule set
sim-env-lint rules
```

Exit codes: 0 clean · 1 findings · 2 usage/parse error.

## Config formats

```yaml
# worlds/factory.world.yaml
recording:
  camera_dir: /data/sim/camera
  lidar_dir: /data/sim/lidar
  retention_days: 0          # SE001: recordings kept forever
  size_cap_gb: 0             # SE005: unbounded storage
storage:
  access_control: false      # SE004
physics:
  host: 0.0.0.0              # SE002: engine bound to every interface
  port: 11345
resources:
  - https://example.com/meshes/factory.stl   # SE003: fetched at load time
```

## Rules

| ID | Severity | What it catches |
|----|----------|-----------------|
| SE001 | critical | Camera/LiDAR recordings retained with no retention policy (training data = personal data) |
| SE002 | high | Physics/simulation engine bound to 0.0.0.0 (exposed on the network) |
| SE003 | high | World file fetches resources from remote URLs at load time (supply chain) |
| SE004 | medium | Sim data assets readable without access control |
| SE005 | medium | Recording storage is unbounded (no size cap) |

## Example

```text
$ sim-env-lint scan worlds/factory.world.yaml
SE001  critical  camera/lidar recordings are retained with no retention policy
        fix: set retention_days to a finite value and add a purge job
SE002  high     physics engine is bound to 0.0.0.0 (network-exposed)
        fix: bind to 127.0.0.1 or a private interface
SE003  high     world fetches a remote resource at load time: https://example.com/meshes/factory.stl
        fix: vendor the resource into the repo (pinned by hash) instead of fetching it
SE004  medium   sim data assets are readable without access control
        fix: enable access_control on the storage (or move data off shared mounts)
SE005  medium   recording storage is unbounded (size_cap_gb: 0)
        fix: set a size cap and enforce it in the sim pipeline
5 findings (2 medium, 2 high, 1 critical)  max high
```

## Test

```bash
python -m pytest -q
```

## Known limits

- Audits the *config*, not the running sim: it cannot see what an engine
  writes at runtime.
- SDF/URDF parsing covers the common `<plugin>`/`<sensor>`/`<include>` patterns;
  exotic custom tags may need a mapping file (planned).
