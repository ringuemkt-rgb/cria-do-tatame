#!/usr/bin/env python3
"""Export the existing Godot game for browser QA; never publish automatically."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports/build/web-playtest"
PRESET = "Web Mobile Playtest"


def verify_export(site):
    required = ("index.html", "index.js", "index.wasm", "index.pck")
    for name in required:
        file = site / name
        if not file.is_file() or file.stat().st_size == 0:
            raise RuntimeError(f"Missing or empty web export: {name}")
    with (site / "index.wasm").open("rb") as file:
        if file.read(4) != b"\x00asm":
            raise RuntimeError("Invalid WebAssembly header")
    with (site / "index.pck").open("rb") as file:
        if file.read(4) != b"GDPC":
            raise RuntimeError("Invalid Godot pack header")
    html = (site / "index.html").read_text(encoding="utf-8")
    if "index.js" not in html:
        raise RuntimeError("HTML does not load the exported engine")
    manifest = {}
    for file in sorted(site.iterdir()):
        if not file.is_file():
            continue
        digest = hashlib.sha256()
        with file.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        manifest[file.name] = {"bytes": file.stat().st_size, "sha256": digest.hexdigest()}
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", required=True)
    args = parser.parse_args()
    engine = shutil.which(args.godot)
    if not engine:
        parser.error("Godot executable not found")
    engine = str(Path(engine).resolve())
    OUT.mkdir(parents=True, exist_ok=True)
    site = OUT / "site"
    if site.exists():
        shutil.rmtree(site)
    report = OUT / "validation.json"
    report.unlink(missing_ok=True)
    checks = {}

    def run(label, command, cwd=ROOT, engine_check=True):
        result = subprocess.run(command, cwd=cwd, text=True, capture_output=True, timeout=900)
        log = result.stdout + result.stderr
        (OUT / f"{label}.log").write_text(log, encoding="utf-8")
        if result.returncode or (engine_check and re.search(r"^\s*(?:SCRIPT )?ERROR:", log, re.M)):
            raise RuntimeError(f"{label} failed; see {OUT / (label + '.log')}")
        checks[label] = "passed"
        return log.strip()

    version = run("engine_version", [engine, "--version"])
    if not re.match(r"^4\.3(?:\.|$)", version):
        raise RuntimeError("Use Godot 4.3 stable with matching export templates")
    run("quality", ["npm", "run", "quality"], engine_check=False)
    run("import", [engine, "--headless", "--editor", "--path", str(ROOT),
                   "--rendering-method", "gl_compatibility", "--import"])
    with tempfile.TemporaryDirectory(prefix="cria-web-export-", dir=OUT) as tmp:
        staging = Path(tmp)
        run("export", [engine, "--headless", "--path", str(ROOT),
                       "--rendering-method", "gl_compatibility",
                       "--export-debug", PRESET, str(staging / "index.html")])
        files = verify_export(staging)
        # Run the actual exported PCK from outside the source tree so missing
        # JSON/resources cannot be silently supplied by the checkout.
        with tempfile.TemporaryDirectory(prefix="cria-web-smoke-") as isolated:
            for name in ("runtime_smoke", "full_game_smoke", "combat_action_safety_smoke",
                         "bjj_reducer_v2_smoke", "universal_exhibition_matrix_smoke",
                         "universal_exhibition_scene_smoke"):
                log = run(name, [engine, "--headless", "--rendering-method", "gl_compatibility",
                                "--main-pack", str(staging / "index.pck"),
                                "--script", f"res://tests/{name}.gd"], Path(isolated))
                if "PASS" not in log:
                    raise RuntimeError(f"{name} exited without a PASS marker")
        shutil.copytree(staging, site)
    checks["export_structure"] = "passed"
    payload = {"engine": version,
               "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                         cwd=ROOT, text=True).strip(),
               "files": files, "checks": checks, "browser_playtest": "pending",
               "mobile_physical": "pending", "asset_rights": "pending",
               "publication_authorized": False, "release_ready": False}
    report.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
