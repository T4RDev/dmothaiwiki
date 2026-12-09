# -*- coding: utf-8 -*-
"""Automated end-to-end Thai DMO web pipeline & Vercel auto-deployer.

Workflow:
  1. Fetch latest Thai patch notes (vplay.in.th) and archive HTML/media if new posts arrived.
  2. When game client files changed (or --force), extract pack01/evo/quests/models,
     auto-unlock newly released Digimon in thai_overrides.json, rebuild all caches,
     rebuild main quests, and export static JSON/HTML bundles.
  3. Run incremental R2 delta upload (scripts/sync_r2_delta.py).
  4. Commit tracked web data/cache/patch files cleanly and push to origin/main
     so Vercel deploys automatically to https://dmothaiwiki.vercel.app/.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"
SCRIPTS_DIR = ROOT / "scripts"
DATA_DIR = WEB_DIR / "static" / "data"
LOCK_FILE = ROOT / ".auto_deploy.lock"
LOG_FILE = ROOT / "auto_deploy.log"
GAME_PACK01 = Path(r"G:\DigimonMastersOnline(Tailand)\Data\pack01.pf")
CRACK_PACK01 = Path(r"G:\DMOWiki\CrackDMO\pack01.pf")

# Duplicate wiki pages or intentionally suppressed test entries that must remain excluded
PERMANENT_EXCLUDE = {
    "Lilithmon (X-Antibody) (Awaken)",
}


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _rotate_log(max_bytes: int = 2_000_000) -> None:
    try:
        if LOG_FILE.is_file() and LOG_FILE.stat().st_size > max_bytes:
            bak = LOG_FILE.with_suffix(".log.1")
            if bak.is_file():
                bak.unlink()
            os.replace(LOG_FILE, bak)
    except Exception:
        pass


def _log(msg: str) -> None:
    line = f"[{_now()}] {msg}"
    print(line, flush=True)
    try:
        _rotate_log()
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        h = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if h:
            ctypes.windll.kernel32.CloseHandle(h)
            return True
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _acquire_lock() -> bool:
    if LOCK_FILE.is_file():
        try:
            old_pid = int(LOCK_FILE.read_text(encoding="utf-8").strip())
            if _pid_alive(old_pid):
                return False
        except Exception:
            pass
    LOCK_FILE.write_text(str(os.getpid()), encoding="utf-8")
    return True


def _release_lock() -> None:
    try:
        if LOCK_FILE.is_file():
            LOCK_FILE.unlink()
    except Exception:
        pass


def _sha1_file(path: Path) -> str:
    if not path.is_file():
        return ""
    return hashlib.sha1(path.read_bytes()).hexdigest()


def _sub_flags() -> int:
    if os.name != "nt":
        return 0
    return getattr(subprocess, "CREATE_NO_WINDOW", 0) | 0x00004000  # BELOW_NORMAL_PRIORITY_CLASS


def _run_py(script: Path, *args: str, check: bool = True) -> int:
    cmd = [sys.executable, str(script), *args]
    _log(f"Running: {' '.join(cmd)}")
    res = subprocess.run(cmd, cwd=str(ROOT), capture_output=False, creationflags=_sub_flags())
    if check and res.returncode != 0:
        raise RuntimeError(f"Step failed ({res.returncode}): {script.name}")
    return res.returncode


def _auto_unexclude_released_digimon() -> list[str]:
    """If a previously excluded Digimon now has a dedicated model folder in pack01, unlock it."""
    ov_path = WEB_DIR / "thai_overrides.json"
    if not ov_path.is_file():
        return []
    sys.path.insert(0, str(WEB_DIR))
    try:
        import thai_client
        data = thai_client.load()
        if not data:
            return []
        ti = thai_client.ThaiIndex(data)
    except Exception as exc:
        _log(f"[WARN] auto_unexclude check skipped: {exc!r}")
        return []

    ov = json.loads(ov_path.read_text(encoding="utf-8"))
    old_exc = list(ov.get("exclude", []))
    kept: list[str] = []
    released: list[str] = []
    for title in old_exc:
        if title in PERMANENT_EXCLUDE:
            kept.append(title)
            continue
        folder, how = ti.folder_for([title])
        if folder and not folder.startswith(("slot:", "boss:")) and how == "exact":
            released.append(title)
        else:
            kept.append(title)
    if released:
        ov["exclude"] = kept
        ov_path.write_text(json.dumps(ov, ensure_ascii=False, indent=2), encoding="utf-8")
        _log(f"[AUTO-UNEXCLUDE] Unlocked newly released Digimon: {released}")
    return released


def _git_commit_and_push() -> bool:
    add_paths = [
        "build_static_export.py",
        "web/build_caches.py",
        "web/thai_client.json",
        "web/thai_evo_unlock.json",
        "web/thai_jogress_quests.json",
        "web/thai_overrides.json",
        "web/thai_patch_data.json",
        "web/digimon_cache.json",
        "web/dunits_cache.json",
        "web/decks_cache.json",
        "web/dungeons_client_cache.json",
        "web/eggs_cache.json",
        "web/jogress_quests_cache.json",
        "web/main_quests_cache.json",
        "web/npc_exchanges_cache.json",
        "web/npc_directory_cache.json",
        "web/seals_cache.json",
        "web/tamers_cache.json",
        "output/thai_patch_archive",
        "web/static/data",
    ]
    existing = [p for p in add_paths if (ROOT / p).exists()]
    cf = _sub_flags()
    subprocess.run(["git", "add", *existing], cwd=str(ROOT), check=False, creationflags=cf)

    manifest = ROOT / "output" / "models" / "seals" / "manifest.json"
    if manifest.is_file():
        subprocess.run(["git", "add", "-f", "output/models/seals/manifest.json"], cwd=str(ROOT), check=False, creationflags=cf)

    diff_chk = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=str(ROOT), creationflags=cf)
    if diff_chk.returncode == 0:
        _log("Git: no web/data changes staged; skipping commit & push.")
        return False

    msg = f"auto: sync Thai DMO patch ({_now()})"
    _run_py_or_cmd = subprocess.run(["git", "commit", "-m", msg], cwd=str(ROOT), capture_output=True, text=True, creationflags=cf)
    if _run_py_or_cmd.returncode != 0:
        raise RuntimeError(f"git commit failed: {_run_py_or_cmd.stderr or _run_py_or_cmd.stdout}")

    push_res = subprocess.run(["git", "push", "origin", "main"], cwd=str(ROOT), capture_output=True, text=True, creationflags=cf)
    if push_res.returncode != 0:
        _log("git push rejected; trying safe git pull --rebase --autostash origin main...")
        rb = subprocess.run(["git", "pull", "--rebase", "--autostash", "origin", "main"], cwd=str(ROOT), capture_output=True, text=True, creationflags=cf)
        if rb.returncode != 0:
            subprocess.run(["git", "rebase", "--abort"], cwd=str(ROOT), capture_output=True, creationflags=cf)
            raise RuntimeError(f"git rebase failed: {rb.stderr or rb.stdout}")
        push_res = subprocess.run(["git", "push", "origin", "main"], cwd=str(ROOT), capture_output=True, text=True, creationflags=cf)
        if push_res.returncode != 0:
            raise RuntimeError(f"git push failed after rebase: {push_res.stderr or push_res.stdout}")
    _log("Git push succeeded -> Vercel auto-deploy triggered for https://dmothaiwiki.vercel.app/")
    return True


def main() -> None:
    ap = argparse.ArgumentParser(description="Automated DMO Thai patch web builder & Vercel deployer")
    ap.add_argument("--from-crack", action="store_true", help="Full client-change rebuild triggered after CrackDMO sync")
    ap.add_argument("--check-patches", action="store_true", help="Check vplay.in.th for new patch notes only unless changes found")
    ap.add_argument("--force", action="store_true", help="Force full rebuild + R2 sync + push")
    ap.add_argument("--dry-run", action="store_true", help="Check & build without R2 upload or Git push")
    ap.add_argument("--no-push", action="store_true", help="Upload R2 but skip Git commit/push")
    args = ap.parse_args()

    if not _acquire_lock():
        _log("Another auto_deploy_patch instance is already running; skipping.")
        return

    try:
        # 1. Incremental check for new/edited Thai patch notes (vplay.in.th)
        if str(WEB_DIR) not in sys.path:
            sys.path.insert(0, str(WEB_DIR))
        import thai_patch  # noqa: E402

        _log("Checking vplay.in.th via thai_patch.sync_latest(max_pages=2)...")
        sync_res = thai_patch.sync_latest(max_pages=2, refresh_latest=False)
        _log(f"Patch check result: {sync_res}")
        patch_changed = bool(sync_res.get("updated"))

        client_changed = args.from_crack or args.force
        if not client_changed and not patch_changed:
            _log("Patches up-to-date and no client change detected. Nothing to deploy.")
            return

        # 2. Client extraction + models (when client files changed or --force)
        if client_changed:
            pf_path = GAME_PACK01 if GAME_PACK01.is_file() else CRACK_PACK01
            if pf_path.is_file():
                _run_py(WEB_DIR / "thai_client.py", str(pf_path))
                _auto_unexclude_released_digimon()
            _run_py(WEB_DIR / "thai_client_evo.py")
            _run_py(WEB_DIR / "thai_client_quest.py")
            _run_py(WEB_DIR / "tamer_models.py", check=False)
            _run_py(WEB_DIR / "seal_models.py", check=False)

        # 3. Full dataset rebuild & export (build_caches.py already rebuilds full permanent NPC catalog)
        if client_changed or patch_changed:
            _run_py(WEB_DIR / "build_caches.py")
            _run_py(SCRIPTS_DIR / "rebuild_digimon_cache.py")
            if client_changed:
                _run_py(SCRIPTS_DIR / "build_quest_guide.py")
            _run_py(ROOT / "build_static_export.py")

        if args.dry_run:
            _run_py(SCRIPTS_DIR / "sync_r2_delta.py", "--dry-run")
            _log("Dry-run complete (skipped R2 upload & git push).")
            return

        # 4. Sync delta assets/data to Cloudflare R2 before pushing code/JSON to Vercel
        _run_py(SCRIPTS_DIR / "sync_r2_delta.py", check=True)

        # 5. Clean Git commit + push -> Vercel auto-builds https://dmothaiwiki.vercel.app/
        if not args.no_push:
            _git_commit_and_push()

        _log("Auto-deploy pipeline finished cleanly.")
    except Exception as exc:
        _log(f"[ERROR] auto_deploy_patch failed: {exc!r}")
        sys.exit(1)
    finally:
        _release_lock()


if __name__ == "__main__":
    main()
