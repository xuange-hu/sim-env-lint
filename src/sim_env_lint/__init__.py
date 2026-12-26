"""sim-env-lint — embodied-AI simulation environment config auditor."""
__version__ = "0.1.0"

from sim_env_lint.model import Config, ConfigError, Physics, Recording, load
from sim_env_lint.rules import RULES, check_config
from sim_env_lint.engine import Report, exit_code, scan_file, scan_paths, summary_line

__all__ = [
    "Config", "ConfigError", "Physics", "Recording", "load",
    "RULES", "check_config",
    "Report", "exit_code", "scan_file", "scan_paths", "summary_line",
]
