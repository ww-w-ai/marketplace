"""Install verified ww-w-ai release assets into Antigravity. Requires agy on PATH."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import urllib.request
import zipfile

root = Path(__file__).resolve().parents[1]
index = json.loads((root/'.antigravity-plugin/marketplace.json').read_text())
plugins = {entry['name']:entry for entry in index['plugins']}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('plugin', choices=[*plugins, 'all'])
args = parser.parse_args()
for name in (list(plugins) if args.plugin == 'all' else [args.plugin]):
    entry = plugins[name]
    source = entry['source']
    url = f"https://github.com/ww-w-ai/{name}/releases/download/v{entry['version']}/{name}-antigravity.zip"
    if url != source['url']:
        raise SystemExit('Unexpected release URL')
    with tempfile.TemporaryDirectory() as temp:
        archive = Path(temp)/'release.zip'
        folder = Path(temp)/name
        with urllib.request.urlopen(url, timeout=90) as response:
            archive.write_bytes(response.read())
        if hashlib.sha256(archive.read_bytes()).hexdigest() != source['sha256']:
            raise SystemExit('Digest mismatch for '+name)
        with zipfile.ZipFile(archive) as z:
            for path in z.namelist():
                if not (folder/path).resolve().is_relative_to(folder.resolve()):
                    raise SystemExit('Unsafe archive member')
            z.extractall(folder)
        manifest = json.loads((folder/'plugin.json').read_text())
        if manifest['name'] != name or manifest['version'] != entry['version']:
            raise SystemExit('Archive metadata mismatch')
        subprocess.run(['agy','plugin','validate','--strict',str(folder)],check=True)
        subprocess.run(['agy','plugin','install',str(folder)],check=True)
