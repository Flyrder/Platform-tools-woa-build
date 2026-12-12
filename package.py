from pathlib import Path
import hashlib
import os
import tomllib
import zipfile

root = Path('out/platform-tools')
(root/'source.properties').write_text('Pkg.UserSrc=false\nPkg.Revision=37.0.1\n')
licenses = []
for path in sorted(Path('src').iterdir()):
    if path.name in ('ninja','protoc'):
        continue
    for name in ('LICENSE','NOTICE','COPYING'):
        if (path/name).is_file():
            licenses.append(path/name)
for name in ('core/libcutils/NOTICE','core/libutils/NOTICE','logging/liblog/NOTICE',
             'lz4/lib/LICENSE','e2fsprogs/lib/uuid/COPYING'):
    licenses.append(Path('src')/name)
registry = Path(os.environ.get('CARGO_HOME',Path.home()/'.cargo'))/'registry/src'
for item in tomllib.loads(Path('Cargo.lock').read_text())['package']:
    crate = item['name']+'-'+item['version']
    licenses.extend(sorted(registry.glob('*/'+crate+'/LICENSE*')))
with (root/'NOTICE.txt').open('w',encoding='utf-8') as out:
    print('Unofficial Windows ARM64 build from AOSP android-17.0.0_r2',file=out)
    print('Build scripts and modifications: https://github.com/Flyrder/Platform-tools-woa-build',file=out)
    print('The source-archives artifact from the same build contains the upstream sources.',file=out)
    for p in licenses:
        if p.is_file():
            print('\n---',p.parent.name,p.name,'---\n',p.read_text(encoding='utf-8',errors='replace'),file=out)
archive = root.with_name('platform-tools-windows-arm64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(root.iterdir()):
        if p.is_file() and p.suffix in {'.exe','.dll','.conf','.txt','.properties'}:
            z.write(p,'platform-tools/'+p.name)
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
(archive.parent/'SHA256SUMS').write_text(digest+'  '+archive.name+'\n',encoding='ascii')
print(archive,digest)
