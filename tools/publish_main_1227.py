#!/usr/bin/env python3
from pathlib import Path
import hashlib, json, time, urllib.request
ROOT = Path(__file__).resolve().parent.parent
def main():
    data = json.loads((ROOT / 'tools' / 'main_1227_manifest.json').read_text(encoding='utf-8'))
    for item in data['files']:
        raw = None; last = None
        for attempt in range(4):
            try:
                req = urllib.request.Request(item['url'], data=b'', headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=180) as resp:
                    raw = resp.read()
                break
            except Exception as exc:
                last = exc; time.sleep(3 + attempt * 3)
        if raw is None:
            raise SystemExit(f"download failed: {item['path']}: {last}")
        got = hashlib.sha256(raw).hexdigest()
        if got != item['sha256']:
            raise SystemExit(f"sha mismatch: {item['path']} {len(raw)} {got}")
        dest = ROOT / item['path']; dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(raw)
        print('OK', item['path'], len(raw), flush=True)
if __name__ == '__main__':
    main()
