#!/usr/bin/env python3
"""Apply the 2026-12-27 Silent Lot epilogue revision to the observer site."""
from pathlib import Path
import hashlib, json, time, urllib.request

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / 'tools' / 'revision_1227_manifest.json'

def main() -> None:
    data = json.loads(MANIFEST.read_text(encoding='utf-8'))
    files = data['files']
    for item in files:
        rel = item['path']
        url = item['url']
        expected = item['sha256']
        dest = ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        last_err = None
        raw = None
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=180) as resp:
                    raw = resp.read()
                break
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                time.sleep(3 + attempt * 3)
        if raw is None:
            raise SystemExit(f'download failed: {rel}: {last_err}')
        got = hashlib.sha256(raw).hexdigest()
        if got != expected:
            raise SystemExit(f'sha mismatch: {rel}: expected {expected}, got {got} ({len(raw)} bytes)')
        dest.write_bytes(raw)
        print(f'OK {rel}: {len(raw)} bytes', flush=True)
    print('Applied', len(files), 'files.')

if __name__ == '__main__':
    main()
