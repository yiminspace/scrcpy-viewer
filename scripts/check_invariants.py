#!/usr/bin/env python3
"""Static architecture, security, packaging, and hygiene invariant checks.

Runs offline without Xcode or a physical Android device.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import sys


ALLOWED_CONTROL_MESSAGE_TYPES = frozenset({0, 1, 2, 3, 8, 9})
ALLOWED_PACKAGE_IDS = frozenset({
    "com.android.shell",
    "com.genymobile.scrcpy.Server",
    "space.yimin.scrcpy-viewer",
})
ALLOWED_TEST_PACKAGE_PREFIXES = ("com.example.",)
ALLOWED_SOURCE_IPV4 = frozenset({"127.0.0.1"})
FORBIDDEN_BINARY_EXTENSIONS = frozenset({".jar", ".apk", ".dex", ".ipa", ".dmg"})
MACHO_MAGICS = (
    b"\xfe\xed\xfa\xce",
    b"\xce\xfa\xed\xfe",
    b"\xfe\xed\xfa\xcf",
    b"\xcf\xfa\xed\xfe",
    b"\xca\xfe\xba\xbe",
)
SECRET_PATTERNS = (
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
)
PACKAGE_ID_RE = re.compile(r"\b(?:com|org|net|io|cn|space)\.[a-z0-9_]+(?:\.[A-Za-z0-9_]+)+\b")
IPV4_RE = re.compile(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b")
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


def _iter_repo_files(root: Path) -> list[Path]:
    """Return tracked files when inside a Git repo, otherwise walk source trees."""
    if (root / ".git").exists():
        try:
            out = subprocess.check_output(["git", "-C", str(root), "ls-files"], text=True)
            files = [root / line for line in out.splitlines() if line]
            # Include newly created files in working tree that may not yet be staged.
            untracked = subprocess.check_output(
                ["git", "-C", str(root), "ls-files", "--others", "--exclude-standard"], text=True
            )
            seen = set(files)
            for line in untracked.splitlines():
                if line:
                    p = root / line
                    if p not in seen:
                        files.append(p)
                        seen.add(p)
            return sorted(p for p in files if p.is_file())
        except subprocess.CalledProcessError:
            pass
    results: list[Path] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if any(part in {".git", ".build", "dist", "__pycache__"} for part in rel.parts):
            continue
        results.append(p)
    return sorted(results)


def _swift_files(root: Path, subdir: str) -> list[Path]:
    base = root / subdir
    if not base.is_dir():
        return []
    return sorted(base.rglob("*.swift"))


def check_viewercore_purity(root: Path) -> list[str]:
    errors: list[str] = []
    for path in _swift_files(root, "Sources/ViewerCore"):
        text = path.read_text(encoding="utf-8", errors="replace")
        if re.search(r"^\s*import\s+(SwiftUI|AppKit)\b", text, flags=re.MULTILINE):
            errors.append(f"{path.relative_to(root)}: ViewerCore must not import SwiftUI or AppKit")
    return errors


def check_scrcpy_server_pinning_and_downloads(root: Path, repo_files: list[Path]) -> list[str]:
    errors: list[str] = []
    resolver_path = root / "Sources/ViewerCore/DependencyResolver.swift"
    setup_path = root / "scripts/setup-dependencies.sh"
    smoke_path = root / "scripts/smoke-release.py"
    stream_path = root / "Sources/ViewerCore/ScrcpyStream.swift"

    versions: dict[str, str] = {}
    hashes: dict[str, str] = {}

    if resolver_path.is_file():
        txt = resolver_path.read_text(encoding="utf-8")
        m_ver = re.search(r'supportedServerVersion\s*=\s*"([^"]+)"', txt)
        m_sha = re.search(r'supportedServerSHA256\s*=\s*"([a-f0-9]{64})"', txt)
        if m_ver:
            versions["DependencyResolver.swift"] = m_ver.group(1)
        else:
            errors.append("DependencyResolver.swift: missing supportedServerVersion")
        if m_sha:
            hashes["DependencyResolver.swift"] = m_sha.group(1)
        else:
            errors.append("DependencyResolver.swift: missing supportedServerSHA256")
    else:
        errors.append("Missing Sources/ViewerCore/DependencyResolver.swift")

    if setup_path.is_file():
        txt = setup_path.read_text(encoding="utf-8")
        m_ver = re.search(r"server_version='([^']+)'", txt)
        m_sha = re.search(r"server_sha256='([a-f0-9]{64})'", txt)
        if m_ver:
            versions["setup-dependencies.sh"] = m_ver.group(1)
        else:
            errors.append("scripts/setup-dependencies.sh: missing server_version")
        if m_sha:
            hashes["setup-dependencies.sh"] = m_sha.group(1)
        else:
            errors.append("scripts/setup-dependencies.sh: missing server_sha256")
    else:
        errors.append("Missing scripts/setup-dependencies.sh")

    if smoke_path.is_file():
        txt = smoke_path.read_text(encoding="utf-8")
        m_sha = re.search(r'expected_hash\s*=\s*"([a-f0-9]{64})"', txt)
        if m_sha:
            hashes["smoke-release.py"] = m_sha.group(1)
        else:
            errors.append("scripts/smoke-release.py: missing expected_hash")

    if stream_path.is_file():
        txt = stream_path.read_text(encoding="utf-8")
        if 'dependencies.serverVersion == "3.3.3"' not in txt:
            errors.append("ScrcpyStream.swift: must enforce dependencies.serverVersion == \"3.3.3\"")
        if "com.genymobile.scrcpy.Server 3.3.3" not in txt:
            errors.append("ScrcpyStream.swift: must launch pinned com.genymobile.scrcpy.Server 3.3.3")

    if len(set(versions.values())) != 1 or next(iter(versions.values()), None) != "3.3.3":
        errors.append(f"scrcpy server version mismatch or drift from 3.3.3: {versions}")
    if len(set(hashes.values())) != 1 or not hashes:
        errors.append(f"scrcpy server SHA-256 mismatch across files: {hashes}")

    for path in _swift_files(root, "Sources"):
        txt = path.read_text(encoding="utf-8", errors="replace")
        for forbidden in ("URLSession", "NSURLConnection", "CFReadStreamCreateForHTTPRequest", "/usr/bin/curl"):
            if forbidden in txt:
                errors.append(f"{path.relative_to(root)}: forbidden network downloader {forbidden!r} in app Sources/")

    for path in repo_files:
        rel = path.relative_to(root)
        name = path.name
        if name.startswith("scrcpy-server") or path.suffix.lower() in FORBIDDEN_BINARY_EXTENSIONS:
            errors.append(f"{rel}: runtime binary/archive must not be committed to source tree")
            continue
        try:
            head = path.read_bytes()[:4]
        except OSError:
            continue
        if head in MACHO_MAGICS:
            errors.append(f"{rel}: Mach-O binary must not be committed to source tree")

    return errors


def check_control_and_power_boundaries(root: Path) -> list[str]:
    errors: list[str] = []
    proto_path = root / "Sources/ViewerCore/ScrcpyControlProtocol.swift"
    if proto_path.is_file():
        txt = proto_path.read_text(encoding="utf-8")
        if "static func allowsControl(displayID: Int) -> Bool { displayID == 0 }" not in txt:
            errors.append("ScrcpyControlProtocol.swift: allowsControl(displayID:) must restrict control strictly to displayID == 0")
        for m in re.finditer(r"\bData\(\[\s*(\d+)\b", txt):
            msg_type = int(m.group(1))
            if msg_type not in ALLOWED_CONTROL_MESSAGE_TYPES:
                errors.append(
                    f"ScrcpyControlProtocol.swift: forbidden control message type {msg_type}; "
                    f"allowed types are {sorted(ALLOWED_CONTROL_MESSAGE_TYPES)}"
                )
    else:
        errors.append("Missing Sources/ViewerCore/ScrcpyControlProtocol.swift")

    stream_path = root / "Sources/ViewerCore/ScrcpyStream.swift"
    if stream_path.is_file():
        txt = stream_path.read_text(encoding="utf-8")
        for required in ("audio=false", "power_on=false", "clipboard_autosync=false", "cleanup=true"):
            if required not in txt:
                errors.append(f"ScrcpyStream.swift: launchServer must include {required!r}")
        # Check every public control method uses readyControlChannel (or delegates directly
        # to a sibling control method that does) so secondary displays and pre-first-frame
        # streams can never transmit control messages.
        public_ctrl_re = re.compile(r"public\s+func\s+((?:send|press|inject|set|request)\w*)\s*\(")
        bodies: dict[str, str] = {}
        for m in public_ctrl_re.finditer(txt):
            method_name = m.group(1)
            brace_open = txt.find("{", m.end())
            if brace_open == -1:
                continue
            depth = 0
            end_pos = len(txt)
            for idx in range(brace_open, len(txt)):
                if txt[idx] == "{":
                    depth += 1
                elif txt[idx] == "}":
                    depth -= 1
                    if depth == 0:
                        end_pos = idx + 1
                        break
            bodies[method_name] = txt[brace_open:end_pos]
        guarded = {name for name, body in bodies.items() if "readyControlChannel" in body}
        for name, body in bodies.items():
            if name in guarded:
                continue
            delegated = any(re.search(rf"\b{re.escape(target)}\s*\(", body) for target in guarded)
            if not delegated or "controlChannel" in body:
                errors.append(f"ScrcpyStream.swift: public control method {name} must guard on readyControlChannel")
    else:
        errors.append("Missing Sources/ViewerCore/ScrcpyStream.swift")

    # wakeMainDisplay may only be invoked from UI layer, never from ViewerCore.
    for path in _swift_files(root, "Sources/ViewerCore"):
        if path.name == "DeviceActions.swift":
            continue
        txt = path.read_text(encoding="utf-8", errors="replace")
        if "wakeMainDisplay" in txt:
            errors.append(f"{path.relative_to(root)}: wakeMainDisplay must never be called inside ViewerCore")

    app_path = root / "Sources/ScrcpyViewer/ScrcpyViewerApp.swift"
    if app_path.is_file():
        lines = app_path.read_text(encoding="utf-8").splitlines()
        for idx, line in enumerate(lines):
            if "MainDisplayInputView(" in line:
                window = "\n".join(lines[max(0, idx - 3):idx + 1])
                if "display.isMain" not in window:
                    errors.append("ScrcpyViewerApp.swift: MainDisplayInputView must be strictly guarded by display.isMain")

    diag_path = root / "Sources/ScrcpyViewer/ViewerDiagnostics.swift"
    if diag_path.is_file():
        txt = diag_path.read_text(encoding="utf-8")
        if 'command["displayID"] as? Int ?? 0) == 0' not in txt:
            errors.append("ViewerDiagnostics.swift: diagnostic input must reject non-zero displayID")

    return errors


def check_session_ownership(root: Path) -> list[str]:
    errors: list[str] = []
    forbidden = ("kill-server", "pkill", "killall", "/data/local/tmp/scrcpy-server")
    skip_names = {"check_invariants.py", "test_invariants.py"}
    for subdir in ("Sources", "scripts"):
        base = root / subdir
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.name in skip_names or path.suffix == ".pyc":
                continue
            if "__pycache__" in path.parts:
                continue
            txt = path.read_text(encoding="utf-8", errors="replace")
            for pat in forbidden:
                if pat in txt:
                    errors.append(f"{path.relative_to(root)}: forbidden global cleanup/kill pattern {pat!r}")

    stream_path = root / "Sources/ViewerCore/ScrcpyStream.swift"
    if stream_path.is_file():
        txt = stream_path.read_text(encoding="utf-8")
        for req in ("scid=\\(scid)", "/data/local/tmp/scrcpy-viewer-\\(scid).jar", "CLASSPATH=\\(remotePath)"):
            if req not in txt:
                errors.append(f"ScrcpyStream.swift: missing per-session ownership token {req!r}")

    return errors


def check_generic_display_discovery(root: Path) -> list[str]:
    errors: list[str] = []
    parser_path = root / "Sources/ViewerCore/DisplayParser.swift"
    if parser_path.is_file():
        txt = parser_path.read_text(encoding="utf-8")
        if '!line.contains("mOverrideDisplayInfo=")' not in txt:
            errors.append("DisplayParser.swift: must ignore mOverrideDisplayInfo= when parsing DisplayInfo")
        if 'DisplayDeviceInfo{' not in txt:
            errors.append("DisplayParser.swift: must read source state from DisplayDeviceInfo{")
    else:
        errors.append("Missing Sources/ViewerCore/DisplayParser.swift")

    for path in _swift_files(root, "Sources"):
        txt = path.read_text(encoding="utf-8", errors="replace")
        for m in PACKAGE_ID_RE.finditer(txt):
            pkg = m.group(0)
            if pkg not in ALLOWED_PACKAGE_IDS:
                errors.append(f"{path.relative_to(root)}: unexpected vendor/app package identifier {pkg!r}")

    for path in _swift_files(root, "Tests"):
        txt = path.read_text(encoding="utf-8", errors="replace")
        for m in PACKAGE_ID_RE.finditer(txt):
            pkg = m.group(0)
            if pkg not in ALLOWED_PACKAGE_IDS and not pkg.startswith(ALLOWED_TEST_PACKAGE_PREFIXES):
                errors.append(f"{path.relative_to(root)}: test must use synthetic package id (com.example.*), got {pkg!r}")

    return errors


def check_public_hygiene_and_packaging(root: Path, repo_files: list[Path]) -> list[str]:
    errors: list[str] = []
    for req in (
        "LICENSE",
        "THIRD_PARTY_NOTICES.md",
        "LICENSES/scrcpy-Apache-2.0.txt",
        "docs/install.md",
        "VERSION",
        "CHANGELOG.md",
        "release.toml",
    ):
        if not (root / req).is_file():
            errors.append(f"Missing required distribution/attribution file: {req}")

    ver_path = root / "VERSION"
    if ver_path.is_file():
        ver = ver_path.read_text(encoding="utf-8").strip()
        if not SEMVER_RE.fullmatch(ver):
            errors.append(f"VERSION must contain stable SemVer, got {ver!r}")

    changelog_path = root / "CHANGELOG.md"
    if changelog_path.is_file():
        if "<!-- version list -->" not in changelog_path.read_text(encoding="utf-8"):
            errors.append("CHANGELOG.md: missing semantic-release insertion flag <!-- version list -->")

    build_app = root / "scripts/build-app.sh"
    if build_app.is_file():
        txt = build_app.read_text(encoding="utf-8")
        for req in ("LICENSE", "THIRD_PARTY_NOTICES.md", "LICENSES"):
            if req not in txt:
                errors.append(f"scripts/build-app.sh: must bundle {req}")

    pkg = root / "scripts/package-release.sh"
    if pkg.is_file():
        txt = pkg.read_text(encoding="utf-8")
        for req in ("docs/install.md", "INSTALL.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "LICENSES", "setup-dependencies.sh", "VERSION"):
            if req not in txt:
                errors.append(f"scripts/package-release.sh: must include {req}")

    chk = root / "scripts/check-release.sh"
    if chk.is_file():
        txt = chk.read_text(encoding="utf-8")
        for req in ("INSTALL.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "LICENSES/scrcpy-Apache-2.0.txt", "setup-dependencies.sh", "VERSION"):
            if req not in txt:
                errors.append(f"scripts/check-release.sh: must verify {req}")

    for path in repo_files:
        rel = path.relative_to(root).as_posix()
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"} and rel != "Assets/AppIcon.png":
            errors.append(f"{rel}: tracked image/screenshot outside Assets/AppIcon.png is forbidden")
        if path.suffix.lower() in {".png", ".icns"} or path.name in {"check_invariants.py", "test_invariants.py"}:
            continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            if pat.search(txt):
                errors.append(f"{rel}: potential secret/credential matched {pat.pattern!r}")

    saved_path = root / "Sources/ViewerCore/SavedRecording.swift"
    if saved_path.is_file():
        saved_txt = saved_path.read_text(encoding="utf-8")
        if "resolvingSymlinksInPath" not in saved_txt:
            errors.append(
                "SavedRecording.swift: excluding path comparison must canonicalize symlinked ancestor "
                "directories (resolvingSymlinksInPath) to prevent /var vs /private/var misses"
            )

    for path in _swift_files(root, "Sources"):
        txt = path.read_text(encoding="utf-8", errors="replace")
        for m in IPV4_RE.finditer(txt):
            ip = m.group(1)
            if ip not in ALLOWED_SOURCE_IPV4:
                errors.append(f"{path.relative_to(root)}: unexpected hardcoded IPv4 {ip!r} in Sources/")

    return errors


def check_markdown_links(root: Path, repo_files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in repo_files:
        if path.suffix.lower() != ".md":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        # Strip fenced code blocks before matching Markdown links.
        stripped = re.sub(r"```[\s\S]*?```", "", text)
        for m in re.finditer(r"!?\[[^\]]*\]\(([^)]+)\)", stripped):
            target = m.group(1).strip().split()[0]
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            rel_target = target.split("#", 1)[0]
            if not rel_target:
                continue
            resolved = (path.parent / rel_target).resolve()
            if not resolved.exists():
                errors.append(f"{path.relative_to(root)}: broken relative link {target!r}")
    return errors


def run_all_checks(root: Path) -> list[str]:
    root = root.resolve()
    repo_files = _iter_repo_files(root)
    errors: list[str] = []
    errors.extend(check_viewercore_purity(root))
    errors.extend(check_scrcpy_server_pinning_and_downloads(root, repo_files))
    errors.extend(check_control_and_power_boundaries(root))
    errors.extend(check_session_ownership(root))
    errors.extend(check_generic_display_discovery(root))
    errors.extend(check_public_hygiene_and_packaging(root, repo_files))
    errors.extend(check_markdown_links(root, repo_files))
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args(argv)
    errors = run_all_checks(args.root)
    if errors:
        for err in errors:
            print(f"INVARIANT FAILURE: {err}", file=sys.stderr)
        return 1
    print("OK: all repository architecture, security, packaging, and hygiene invariants passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
