# -*- coding: utf-8 -*-
"""Fast incremental Cloudflare R2 delta uploader for DMO Thai Wiki.

Uploads ONLY new or modified static data JSONs, patch HTMLs, referenced images,
and 3D models (.glb) to Cloudflare R2 bucket (`dmo-assets`).
"""
import argparse
import hashlib
import mimetypes
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import sync_to_r2  # noqa: E402


def _md5_hex(fp: Path) -> str:
    h = hashlib.md5()
    with fp.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_delta_targets(root_dir: Path) -> dict[str, Path]:
    data_dir = root_dir / "web" / "static" / "data"
    out_img = root_dir / "output" / "images"
    static_img = root_dir / "web" / "static" / "images"
    out_models = root_dir / "output" / "models"

    local_map: dict[str, Path] = {}

    # 1. All static JSON + patch HTML files
    if data_dir.exists():
        for fp in data_dir.rglob("*"):
            if fp.is_file():
                local_map["data/" + fp.relative_to(data_dir).as_posix()] = fp

    # 2. All /images/... and /models/... references from JSONs and patch HTMLs
    needed_paths: set[str] = set()
    asset_rx = re.compile(r'/(images|models)/[^"\'\s<>\\]+')
    scan_files = list(data_dir.glob("*.json"))
    patch_dir = data_dir / "patches"
    if patch_dir.exists():
        scan_files.extend(patch_dir.glob("*.html"))
    for fp in scan_files:
        txt = fp.read_text(encoding="utf-8", errors="ignore")
        for m in asset_rx.finditer(txt):
            needed_paths.add(m.group(0).lstrip("/"))

    # 3. Also scan patch media and 3D models directly (referenced assets already scanned in step 2)
    for sub in ("patch",):
        for img_root in (out_img, static_img):
            d = img_root / sub
            if d.exists():
                for fp in d.rglob("*"):
                    if fp.is_file():
                        needed_paths.add("images/" + fp.relative_to(img_root).as_posix())

    if out_models.exists():
        for fp in out_models.rglob("*.glb"):
            if fp.is_file():
                needed_paths.add("models/" + fp.relative_to(out_models).as_posix())

    for rk in sorted(needed_paths):
        if rk.startswith("images/"):
            sub = rk[len("images/"):]
            lp = static_img / sub
            if not lp.is_file():
                lp = out_img / sub
        elif rk.startswith("models/"):
            lp = out_models / rk[len("models/"):]
        else:
            continue
        if lp.is_file():
            local_map[rk] = lp

    return local_map


def run_sync(dry_run: bool = False) -> tuple[int, int]:
    client = sync_to_r2.get_s3_client()
    bucket = sync_to_r2.BUCKET_NAME

    print(f"[R2] Listing existing objects in bucket '{bucket}'...", flush=True)
    r2_objs: dict[str, tuple[int, str]] = {}
    paginator = client.get_paginator("list_objects_v2")
    for prefix in ("images/", "models/", "data/"):
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
            for obj in page.get("Contents", []):
                r2_objs[obj["Key"]] = (obj["Size"], obj["ETag"].strip('"'))

    local_map = collect_delta_targets(ROOT)
    to_upload: list[tuple[Path, str, str]] = []
    for rk, lp in sorted(local_map.items()):
        sz = lp.stat().st_size
        if rk not in r2_objs:
            to_upload.append((lp, rk, "NEW"))
        else:
            r2_sz, r2_etag = r2_objs[rk]
            if r2_sz != sz:
                to_upload.append((lp, rk, f"SIZE({r2_sz}->{sz})"))
            elif rk.startswith("data/") and "-" not in r2_etag and sz <= 20 * 1024 * 1024:
                if _md5_hex(lp) != r2_etag:
                    to_upload.append((lp, rk, "MD5_CHANGED"))

    print(f"[R2] R2={len(r2_objs)}, checked={len(local_map)}, delta={len(to_upload)}", flush=True)
    for _, rk, tag in to_upload[:30]:
        print(f"  [{tag}] {rk}", flush=True)
    if len(to_upload) > 30:
        print(f"  ... and {len(to_upload) - 30} more", flush=True)

    if dry_run or not to_upload:
        return len(to_upload), 0

    def upload_item(item: tuple[Path, str, str]) -> str:
        lp, rk, _ = item
        mime, _ = mimetypes.guess_type(str(lp))
        if not mime:
            ext = lp.suffix.lower()
            mime = {
                ".json": "application/json",
                ".html": "text/html",
                ".glb": "model/gltf-binary",
            }.get(ext, "application/octet-stream")
        client.upload_file(str(lp), bucket, rk, ExtraArgs={"ContentType": mime})
        return rk

    ok = 0
    failed = 0
    with ThreadPoolExecutor(max_workers=20) as ex:
        futs = [ex.submit(upload_item, it) for it in to_upload]
        for f in as_completed(futs):
            try:
                f.result()
                ok += 1
            except Exception as exc:
                failed += 1
                print(f"[R2 ERROR] {exc}", flush=True)

    print(f"[R2] Done: uploaded={ok}, failed={failed}", flush=True)
    return ok, failed


def main() -> None:
    ap = argparse.ArgumentParser(description="Incremental Cloudflare R2 delta sync")
    ap.add_argument("--dry-run", action="store_true", help="Report delta without uploading")
    args = ap.parse_args()
    _ok, failed = run_sync(dry_run=args.dry_run)
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
