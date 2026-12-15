#!/usr/bin/env python3
"""Capture an explicitly selected booted iOS simulator without changing app code.
Uses xcrun simctl; --url navigates only when explicitly supplied. No build/install/upload.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import time


def run(*arguments):
    return subprocess.run(["xcrun", "simctl", *arguments], check=True, capture_output=True, text=True).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--device", help="Explicit simulator UDID (never guessed from a product name)")
    parser.add_argument("--output")
    parser.add_argument("--url", help="Existing app deep link, if navigation is desired")
    parser.add_argument("--settle", type=float, default=1.0)
    parser.add_argument("--source-device", help="Observed profile, e.g. iphone-duo-inner or iphone-duo-outer")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    try:
        devices = json.loads(run("list", "devices", "available", "--json"))["devices"]
        available = [{"runtime":runtime, **device} for runtime, group in devices.items() for device in group]
        if args.list:
            print(json.dumps(available, ensure_ascii=False, indent=2))
            return
        if not args.device or not args.output:
            parser.error("--device UDID and --output are required unless --list is used")
        selected = next((d for d in available if d["udid"] == args.device), None)
        if not selected or selected["state"] != "Booted":
            raise ValueError("Choose an available, already Booted simulator UDID from --list.")
        if not 0 <= args.settle <= 30:
            raise ValueError("--settle must be between 0 and 30 seconds")
        output = Path(args.output).resolve()
        manifest = output.with_suffix(".capture.json")
        if output.suffix.lower() != ".png":
            raise ValueError("--output must end in .png")
        if not args.overwrite and (output.exists() or manifest.exists()):
            raise ValueError("Capture output exists. Choose a new name or pass --overwrite.")
        output.parent.mkdir(parents=True, exist_ok=True)
        if args.url:
            run("openurl", args.device, args.url)
        time.sleep(args.settle)
        run("io", args.device, "screenshot", str(output))
        data = output.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError("simctl did not produce a PNG")
        width, height = struct.unpack(">II", data[16:24])
        record = {"simulator_udid":args.device, "simulator_name":selected["name"], "runtime":selected["runtime"], "source_device":args.source_device, "dimensions":[width,height], "sha256":hashlib.sha256(data).hexdigest(), "capture_method":"xcrun simctl io screenshot", "note":"Verify the intended app/screen visually. Device label is user-supplied; it does not change simulator form factor."}
        manifest.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
        print(json.dumps({"output":str(output), "capture_manifest":str(manifest), "dimensions":[width,height]}, ensure_ascii=False))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
