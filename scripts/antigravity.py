"""Build four Antigravity skill archives from adjacent, checked-out release tags."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

PACKAGES = {
    'super-video-agent': ('skills',),
    'interior-studio': ('skills',),
    'super-token-saver': ('skills', 'scripts', 'locales'),
    'ai-native-cowork': ('skills', 'shared', 'src'),
}
NOTICE = {'LICENSE', 'NOTICE', 'THIRD-PARTY-NOTICES.md'}

def build(repo, name, output):
    def git(*args):
        return subprocess.check_output(['git','-C',str(repo),*args])
    def blob(path):
        return git('show','HEAD:'+path)
    meta = json.loads(blob('packaging/antigravity/plugin.json'))
    version = meta['version']
    if name != meta['name'] or version != json.loads(blob('.claude-plugin/plugin.json'))['version']:
        raise ValueError(f'Check version and name of {name}')
    entries = {'plugin.json':(json.dumps(meta,indent=2)+'\n').encode()}
    for file in git('ls-tree','--name-only','-r','HEAD').decode().splitlines():
        parts = Path(file).parts
        if file not in NOTICE and parts[0] not in PACKAGES[name]:
            continue
        if 'tests' in parts or file.endswith('.test.ts') or file.startswith('scripts/test-'):
            continue
        if name=='super-token-saver' and parts[0]=='skills' and parts[1].startswith('setup-'):
            continue
        data=blob(file)
        if file.endswith('/SKILL.md'):
            header,body=data.decode().split('\n---\n',1)
            hint='Resolve bundled paths relative to this skill. Use only available host capabilities.'
            if name=='super-token-saver':
                hint+=' This adapter reads Claude Code or Codex records only. Use the plugin root two directories above the skill. Never assume that Antigravity transcripts are available.'
            if name=='ai-native-cowork':
                hint+=' Use the portable method and available local tools. Claude-specific agents and hooks are absent. If a required capability is missing, report the gap. Do not assume another runtime is connected.'
            if len(body.encode())>22500:
                entries[str(Path(file).with_name('full-guide.md'))]=body.encode()
                body='Read [the complete instructions](full-guide.md) before beginning. Use the section headings below to locate the relevant checks.\n\n'+'\n'.join(line for line in body.splitlines() if line.startswith('## '))
            data=(header+'\n---\n\n'+hint+'\n\n'+body).encode()
        entries[file]=data
    target=output/(name+'-antigravity.zip')
    with zipfile.ZipFile(target,'w') as z:
        for key,value in sorted(entries.items()):
            item=zipfile.ZipInfo(key)
            item.external_attr=(0o100755 if value.startswith(b'#!') else 0o100644)<<16
            z.writestr(item,value,compress_type=zipfile.ZIP_DEFLATED)
    subprocess.run(['agy','plugin','validate','--strict',str(target)],check=True)
    meta['source']={'url':f'https://github.com/ww-w-ai/{name}/releases/download/v{version}/{target.name}',
                    'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
    return meta

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    catalog={'name':'ww-w-ai','plugins':[build(args.sources/n,n,args.output) for n in PACKAGES]}
    (args.output/'marketplace.json').write_text(json.dumps(catalog,indent=2)+'\n')
