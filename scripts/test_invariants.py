#!/usr/bin/env python3
"""Unit tests for scripts/check_invariants.py (runs offline without Xcode or Android)."""

from __future__ import annotations

from pathlib import Path
import shutil
import tempfile
import unittest

import check_invariants


REPO_ROOT = Path(__file__).resolve().parents[1]


class InvariantCheckTests(unittest.TestCase):
    def copy_repo(self) -> Path:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        dst = Path(temp.name) / "repo"
        shutil.copytree(
            REPO_ROOT,
            dst,
            ignore=shutil.ignore_patterns(".git", ".build", "dist", "__pycache__"),
        )
        return dst

    def test_baseline_repository_passes_all_invariants(self) -> None:
        self.assertEqual(check_invariants.run_all_checks(REPO_ROOT), [])

    def test_rejects_ui_import_in_viewercore(self) -> None:
        repo = self.copy_repo()
        target = repo / "Sources/ViewerCore/Models.swift"
        target.write_text("import SwiftUI\n" + target.read_text(encoding="utf-8"), encoding="utf-8")
        errors = check_invariants.run_all_checks(repo)
        self.assertTrue(any("SwiftUI or AppKit" in e for e in errors), errors)

    def test_rejects_forbidden_scrcpy_control_message_type(self) -> None:
        repo = self.copy_repo()
        target = repo / "Sources/ViewerCore/ScrcpyControlProtocol.swift"
        txt = target.read_text(encoding="utf-8")
        txt = txt.replace("static func requestClipboard", "static func powerOff() -> Data { Data([10, 0]) }\n    static func requestClipboard")
        target.write_text(txt, encoding="utf-8")
        errors = check_invariants.run_all_checks(repo)
        self.assertTrue(any("forbidden control message type 10" in e for e in errors), errors)

    def test_rejects_control_method_bypassing_ready_control_channel(self) -> None:
        repo = self.copy_repo()
        target = repo / "Sources/ViewerCore/ScrcpyStream.swift"
        txt = target.read_text(encoding="utf-8")
        txt = txt.replace(
            "public func requestClipboard(",
            "public func sendBypass(_ data: Data) -> Bool { controlChannel?.send(data) ?? false }\n"
            "    public func pressDelegated() -> Bool { pressKey(keyCode: 4) }\n"
            "    public func requestClipboard(",
        )
        target.write_text(txt, encoding="utf-8")
        errors = check_invariants.run_all_checks(repo)
        self.assertTrue(any("sendBypass must guard on readyControlChannel" in e for e in errors), errors)
        self.assertFalse(any("pressDelegated must guard on readyControlChannel" in e for e in errors), errors)

    def test_rejects_noncanonical_exclusion_in_saved_recording(self) -> None:
        repo = self.copy_repo()
        saved = repo / "Sources/ViewerCore/SavedRecording.swift"
        saved.write_text(saved.read_text(encoding="utf-8").replace("resolvingSymlinksInPath", "standardizedFileURL"), encoding="utf-8")
        errors = check_invariants.run_all_checks(repo)
        self.assertTrue(any("SavedRecording.swift" in e and "resolvingSymlinksInPath" in e for e in errors), errors)

    def test_rejects_adb_kill_server_and_server_hash_drift(self) -> None:
        repo = self.copy_repo()
        (repo / "scripts/run.sh").write_text("#!/bin/sh\nadb kill-server\n", encoding="utf-8")
        setup = repo / "scripts/setup-dependencies.sh"
        setup.write_text(setup.read_text(encoding="utf-8").replace("server_version='3.3.3'", "server_version='3.4.0'"), encoding="utf-8")
        errors = check_invariants.run_all_checks(repo)
        self.assertTrue(any("kill-server" in e for e in errors), errors)
        self.assertTrue(any("version mismatch" in e for e in errors), errors)

    def test_rejects_vendor_specialization_and_override_display_info(self) -> None:
        repo = self.copy_repo()
        parser = repo / "Sources/ViewerCore/DisplayParser.swift"
        txt = parser.read_text(encoding="utf-8").replace(' && !line.contains("mOverrideDisplayInfo=")', "")
        txt += '\nprivate let vendor = "com.vendor.specialapp"\n'
        parser.write_text(txt, encoding="utf-8")
        errors = check_invariants.run_all_checks(repo)
        self.assertTrue(any("mOverrideDisplayInfo=" in e for e in errors), errors)
        self.assertTrue(any("com.vendor.specialapp" in e for e in errors), errors)

    def test_rejects_broken_markdown_link_and_missing_attribution_packaging(self) -> None:
        repo = self.copy_repo()
        (repo / "docs/install.md").unlink()
        pkg = repo / "scripts/package-release.sh"
        pkg.write_text(pkg.read_text(encoding="utf-8").replace("THIRD_PARTY_NOTICES.md ", ""), encoding="utf-8")
        errors = check_invariants.run_all_checks(repo)
        self.assertTrue(any("broken relative link" in e and "install.md" in e for e in errors), errors)
        self.assertTrue(any("THIRD_PARTY_NOTICES.md" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
