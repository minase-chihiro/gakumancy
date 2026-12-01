"""Sync the latest Gakumancy release from the official update manifest.

Reads the public stable manifest on gakumancy.com. When the version is new:
writes version.json (read by the README badge), rewrites the "latest" block
in README.md, prepends CHANGELOG.md and prints the version for the workflow,
which then commits and opens a GitHub Release. Prints nothing when unchanged.
"""

import datetime
import json
import pathlib
import re
import urllib.request

MANIFEST = 'https://gakumancy.com/api/updates/stable'
ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION = re.compile(r'^\d+\.\d+\.\d+$')


def fetch():
    request = urllib.request.Request(MANIFEST, headers={'User-Agent': 'gakumancy-readme-sync'})
    with urllib.request.urlopen(request, timeout=30) as response:
        wrapper = json.load(response)
    manifest = json.loads(wrapper['manifest'])
    version = manifest['version']
    if not VERSION.match(version):
        raise SystemExit(f'unexpected version {version!r}')
    return {'version': version, 'notes': manifest.get('notes', '').strip(),
            'game_versions': manifest.get('game_versions', [])}


def main():
    latest = fetch()
    path = ROOT / 'version.json'
    current = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    if current.get('version') == latest['version']:
        return
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat()
    latest['date'] = today
    path.write_text(json.dumps(latest, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    games = '、'.join(latest['game_versions']) or '—'
    block = (f'<!-- latest:start -->\n**{latest["version"]}** · {today} · 适配游戏版本 {games}\n\n'
             f'{latest["notes"]}\n<!-- latest:end -->')
    readme = ROOT / 'README.md'
    text = readme.read_text(encoding='utf-8')
    text = re.sub(r'<!-- latest:start -->.*?<!-- latest:end -->', lambda _: block, text, flags=re.S)
    readme.write_text(text, encoding='utf-8')

    changelog = ROOT / 'CHANGELOG.md'
    head = '# 更新记录\n\n'
    body = changelog.read_text(encoding='utf-8').removeprefix(head) if changelog.exists() else ''
    entry = f'## {latest["version"]} · {today}\n\n{latest["notes"]}\n\n'
    changelog.write_text(head + entry + body, encoding='utf-8')
    print(latest['version'])


if __name__ == '__main__':
    main()
