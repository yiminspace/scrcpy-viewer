# scrcpy-viewer

- Build: `swift build`
- Release: `./scripts/build-app.sh`, `./scripts/package-release.sh`
- Checks: `python3 scripts/check_invariants.py`, `python3 -m unittest discover -s scripts -p test_invariants.py`, `python3 -m unittest discover -s scripts -p test_wireless_boot.py` (`swift test` requires full Xcode)
