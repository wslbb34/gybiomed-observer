#!/usr/bin/env python3
"""Build the 2026-12-27 source snapshot for the standalone sites."""
from pathlib import Path
import hashlib, json, time, urllib.request

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / 'tools' / 'revision_1227_manifest.json'

def fetch(url: str) -> bytes:
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, data=b'', headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=600) as resp:
                return resp.read()
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(5 + attempt * 5)
    raise RuntimeError(last)

def main() -> None:
    data = json.loads(MANIFEST.read_text(encoding='utf-8'))
    for item in data['files']:
        rel = item['path']
        raw = fetch(item['url'])
        got = hashlib.sha256(raw).hexdigest()
        if got != item['sha256']:
            raise SystemExit(f'sha mismatch: {rel}: {len(raw)} bytes, {got}')
        dest = ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        print(f'OK {rel}: {len(raw)} bytes', flush=True)
    print('Applied', len(data['files']), 'files.')

if __name__ == '__main__':
    main()
