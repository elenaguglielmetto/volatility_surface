#!/bin/sh
# Local T1 interface: double-click (macOS) or run ./Start_T1_UI.command; keep the Terminal window open while using it.
cd "$(dirname "$0")"
"${PYTHON:-python3}" -m t1_system.ui
