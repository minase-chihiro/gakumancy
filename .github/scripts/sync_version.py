"""Keep version.json (read by the README badge) at the latest Gakumancy version.

Reads only the version number from the public stable manifest on gakumancy.com
and prints it when it changed; prints nothing otherwise.
"""

import json
import pathlib
import re
import urllib.request

MANIFEST = 'https://gakumancy.com/api/updates/stable'
PATH = pathlib.Path(__file__).resolve().parent.parent / 'version.json'


def main():
    request = urllib.request.Request(MANIFEST, headers={'User-Agent': 'gakumancy-readme-sync'})
    with urllib.request.urlopen(request, timeout=30) as response:
        version = json.loads(json.load(response)['manifest'])['version']
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise SystemExit(f'unexpected version {version!r}')
    current = json.loads(PATH.read_text(encoding='utf-8')).get('version') if PATH.exists() else None
    if current != version:
        PATH.write_text(json.dumps({'version': version}) + '\n', encoding='utf-8')
        print(version)


if __name__ == '__main__':
    main()
