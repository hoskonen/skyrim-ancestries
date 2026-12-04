"""Where the game writes its logs. Each path can be overridden with an environment variable.

(Named logpaths, not config, so it does not clash with tools/esp/config.py when both are imported.)
"""
import os

MY_GAMES = os.environ.get("LOGS_MY_GAMES", os.path.join(os.path.expanduser("~"), "Documents", "My Games"))

# Most SKSE plugins and Crash Logger write here.
SKSE_DIR = os.environ.get("LOGS_SKSE_DIR", os.path.join(MY_GAMES, "Skyrim Special Edition", "SKSE"))
# Older CommonLibSSE-NG builds resolve the folder from the INI name and write here instead.
SKSE_INI_DIR = os.environ.get("LOGS_SKSE_INI_DIR", os.path.join(MY_GAMES, "Skyrim.INI", "SKSE"))
SKSE_DIRS = [SKSE_DIR, SKSE_INI_DIR]

PAPYRUS_DIR = os.environ.get("LOGS_PAPYRUS_DIR", os.path.join(MY_GAMES, "Skyrim Special Edition", "Logs", "Script"))
PAPYRUS_USER_DIR = os.path.join(PAPYRUS_DIR, "User")

SKSE_LOADER_LOG = os.path.join(SKSE_DIR, "skse64.log")
CRASH_GLOBS = ("crash-*.log",)
