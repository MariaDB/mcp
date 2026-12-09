#!/usr/bin/env python3
"""Launcher for the mariadb MCP server.

src/config.py calls load_dotenv() with no arguments, and python-dotenv
resolves the default search path from config.py's *own* file location
(walking upward from there), not from the process's cwd. So chdir alone
does not select which .env file gets loaded — it would always find the
same one relative to src/config.py regardless of profile.

Instead, explicitly load the profile's env file into os.environ before
config.py ever runs. load_dotenv() does not override variables already
present in the environment, so this wins regardless of frame resolution.
We still chdir into envs/<profile>/ so relative log paths land per-profile.

Usage: launch.py <profile>   (profile = dev | prod-ro | prod-write)
"""
import os
import runpy
import sys

from dotenv import dotenv_values

if len(sys.argv) != 2:
    sys.exit("usage: launch.py <profile>")

profile = sys.argv[1]
root = os.path.dirname(os.path.abspath(__file__))
env_dir = os.path.join(root, "envs", profile)
env_file = os.path.join(env_dir, ".env")

if not os.path.isfile(env_file):
    sys.exit(f"no .env found for profile '{profile}' at {env_dir}")

for key, value in dotenv_values(env_file).items():
    if value is not None:
        os.environ[key] = value

os.chdir(env_dir)
sys.argv = [os.path.join(root, "src", "server.py")]
runpy.run_path(sys.argv[0], run_name="__main__")
