#!/usr/bin/env python3
"""Static Android permission/configuration audit for ARIX Screen Sharing.

This is a review aid, not a malware verdict or Play Protect emulator.
"""
from __future__ import annotations
import argparse
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ANDROID = "{http://schemas.android.com/apk/res/android}"
RISKY_PERMISSIONS = {
    "android.permission.RECORD_AUDIO",
    "android.permission.CAMERA",
    "android.permission.READ_SMS",
    "android.permission.RECEIVE_SMS",
    "android.permission.READ_CONTACTS",
    "android.permission.READ_CALL_LOG",
    "android.permission.READ_PHONE_STATE",
    "android.permission.REQUEST_INSTALL_PACKAGES",
    "android.permission.SYSTEM_ALERT_WINDOW",
    "android.permission.QUERY_ALL_PACKAGES",
    "android.permission.MANAGE_EXTERNAL_STORAGE",
}
EXPECTED = {
    "android.permission.INTERNET": "WebRTC/signalling network access",
    "android.permission.ACCESS_NETWORK_STATE": "WebRTC network monitoring",
    "android.permission.FOREGROUND_SERVICE": "foreground sharing service",
    "android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION": "MediaProjection foreground service",
    "android.permission.POST_NOTIFICATIONS": "visible sharing/control notification",
    "android.permission.WAKE_LOCK": "optional screen-off network/Wi-Fi continuity",
}

def a(node, name):
    return node.get(ANDROID + name)

def locate_manifest(root: Path) -> Path:
    preferred = [
        root / "ARIX_SCREEN_SHARING/android/app/src/main/AndroidManifest.xml",
        root / "AndroidManifest.xml",
    ]
    for p in preferred:
        if p.is_file():
            return p
    candidates = list(root.rglob("AndroidManifest.xml"))
    if not candidates:
        raise FileNotFoundError("No AndroidManifest.xml found after source extraction")
    return candidates[0]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--apk", default="")
    parser.add_argument("--report", default="ANDROID_SECURITY_AUDIT.txt")
    args = parser.parse_args()
    root = Path(args.root)
    manifest = locate_manifest(root)
    tree = ET.parse(manifest)
    m = tree.getroot()
    app = m.find("application")
    findings = []
    permissions = sorted({
        n.get(ANDROID + "name", "")
        for n in m.findall("uses-permission")
        if n.get(ANDROID + "name")
    })
    findings.append(f"Manifest inspected: {manifest}")
    findings.append("Declared permissions:")
    for p in permissions:
        status = "JUSTIFICATION PRESENT" if p in EXPECTED else "REVIEW REQUIRED"
        findings.append(f"  - {p}: {status}" + (f" — {EXPECTED[p]}" if p in EXPECTED else ""))
    for p in permissions:
        if p in RISKY_PERMISSIONS:
            findings.append(f"REVIEW: sensitive permission declared: {p}")
    for p in permissions:
        if p not in EXPECTED and p not in RISKY_PERMISSIONS:
            findings.append(f"REVIEW: permission has no allowlist justification: {p}")
    if app is not None:
        cleartext = a(app, "usesCleartextTraffic")
        backup = a(app, "allowBackup")
        findings.append(f"Application usesCleartextTraffic={cleartext}")
        findings.append(f"Application allowBackup={backup}")
        if cleartext == "true":
            findings.append("REVIEW: cleartext traffic is enabled app-wide; verify Network Security Config and runtime host allowlist.")
        if backup != "false":
            findings.append("REVIEW: allowBackup is not explicitly false.")
        for tag in ("activity", "service", "receiver", "provider"):
            for comp in app.findall(tag):
                name = a(comp, "name") or "(unnamed)"
                exported = a(comp, "exported")
                perm = a(comp, "permission")
                findings.append(f"Component {tag} {name}: exported={exported}, permission={perm}")
                if exported == "true" and tag in ("service", "receiver", "provider") and not perm:
                    findings.append(f"REVIEW: exported {tag} has no component permission: {name}")
    else:
        findings.append("FAIL: application element missing")
    access_xml = list(root.rglob("arix_accessibility_service.xml"))
    if access_xml:
        ax = ET.parse(access_xml[0]).getroot()
        retrieve = a(ax, "canRetrieveWindowContent")
        gestures = a(ax, "canPerformGestures")
        findings.append(f"Accessibility config: canRetrieveWindowContent={retrieve}, canPerformGestures={gestures}")
        if retrieve == "true":
            findings.append("REVIEW: window-content retrieval is enabled; confirm code uses no event/content harvesting and justify the minimum capability.")
    else:
        findings.append("REVIEW: ARIX accessibility XML not found; verify packaged service metadata.")
    if args.apk:
        apk = Path(args.apk)
        if not apk.is_file():
            findings.append(f"FAIL: APK not found: {apk}")
        else:
            sdk = Path(os.environ.get("ANDROID_HOME", os.environ.get("ANDROID_SDK_ROOT", "")))
            aapt_candidates = list(sdk.glob("build-tools/*/aapt")) if sdk.is_dir() else []
            aapt_candidates.sort()
            aapt = str(aapt_candidates[-1]) if aapt_candidates else "aapt"
            try:
                out = subprocess.run([aapt, "dump", "permissions", str(apk)], check=True, capture_output=True, text=True).stdout
                findings.append("Final APK permission dump:")
                findings.extend("  " + line for line in out.splitlines())
            except Exception as exc:
                findings.append(f"FAIL: could not inspect final APK permissions with aapt: {exc}")
    report = "\n".join(findings) + "\n"
    Path(args.report).write_text(report, encoding="utf-8")
    print(report)
    print(f"Audit report written to {args.report}")

if __name__ == "__main__":
    main()
