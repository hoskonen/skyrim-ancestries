"""Paths for the esp toolkit. Each can be overridden with an environment variable."""
import os

MO2_BASE = os.environ.get("ESP_MO2_BASE", r"F:\Modding\Skyrim\Ancestries")
MO2_PROFILE = os.environ.get("ESP_MO2_PROFILE", "Ancestries")
GAME_DATA = os.environ.get("ESP_GAME_DATA", r"F:\SteamLibrary\steamapps\common\Skyrim Special Edition\Data")
# The index is a rebuildable cache, so it lives on the temp drive, not in the repo.
INDEX_DIR = os.environ.get("ESP_INDEX_DIR", r"F:\ClaudeTemp\esp-index")

MODS_DIR = os.path.join(MO2_BASE, "mods")
OVERWRITE_DIR = os.path.join(MO2_BASE, "overwrite")


def profile_dir(profile=None):
    return os.path.join(MO2_BASE, "profiles", profile or MO2_PROFILE)

# Plugins generated from the load order (re-run, not patched); `esp near --plugin` ignores their edits.
GENERATED_PLUGINS = ["Synthesis.esp", "DynDOLOD.esm", "DynDOLOD.esp", "Occlusion.esp", "Bashed Patch, 0.esp"]
