from pathlib import Path
import concurrent.futures, subprocess, tarfile, zipfile, hashlib, json, shutil, os
os.chdir(Path(__file__).resolve().parent)
tag = 'android-17.0.0_r2'
sources = {}
for line in """adb packages/modules/adb
core system/core
libbase system/libbase
libziparchive system/libziparchive
logging system/logging
avb external/avb
fs_mgr system/fs/fs_mgr
mkbootimg system/tools/mkbootimg
fmtlib external/fmtlib
usb development host/windows/usb
native frameworks/native include/android
incfs system/incremental_delivery incfs/util
extras system/extras ext4_utils
etc1tool development tools/etc1tool
androidfw frameworks/base libs/androidfw
libusb external/libusb
e2fsprogs external/e2fsprogs
f2fs-tools external/f2fs-tools
hprof dalvik tools/hprof-conv
etc1 frameworks/native opengl
sqlite external/sqlite dist""".splitlines():
    key, repo, *sub = line.split()
    sources[key] = f'https://android.googlesource.com/platform/{repo}/+archive/refs/tags/{tag}' + ''.join('/'+s for s in sub) + '.tar.gz'
for key, repo, ver in [
    ('boringssl','google/boringssl','825a42ab64264250e13bc4b94155d10ed9d92298'),
    ('zlib','madler/zlib','v1.3.2'),
    ('protobuf','protocolbuffers/protobuf','v21.12'),
    ('brotli','google/brotli','v1.2.0'),
    ('zstd','facebook/zstd','v1.5.7'),
    ('lz4','lz4/lz4','v1.10.0'),
    ('png','pnggroup/libpng','v1.6.54')]:
    sources[key] = f'https://codeload.github.com/{repo}/tar.gz/{ver}'
sources['protoc']='https://github.com/protocolbuffers/protobuf/releases/download/v21.12/protoc-21.12-win64.zip'
sources['ninja']='https://github.com/ninja-build/ninja/releases/download/v1.13.2/ninja-winarm64.zip'

cache = Path('cache')
cache.mkdir(exist_ok=True)
pins = json.loads(Path('sources.lock.json').read_text())

def digest(path, url):
    if 'googlesource.com' not in url:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    # Gitiles changes tar timestamps for every request. Hash the tree instead.
    h = hashlib.sha256()
    with tarfile.open(path) as archive:
        for entry in archive:
            if entry.isfile() or entry.issym():
                data = archive.extractfile(entry).read() if entry.isfile() else entry.linkname.encode()
                h.update(json.dumps([entry.name, entry.issym(), hashlib.sha256(data).hexdigest()]).encode())
    return h.hexdigest()

def fetch(item):
    key, url = item
    dest = Path('src') / key
    path = cache / (key + ('.zip' if url.endswith('.zip') else '.tar.gz'))
    if not path.exists():
        tmp = path.with_suffix('.part')
        subprocess.run(['curl.exe','-fsSL','--retry','5','--retry-all-errors','-o',tmp,url],check=True)
        tmp.replace(path)
    checksum = digest(path, url)
    if checksum != pins[key]:
        raise ValueError(f'Archive mismatch for {key}: {checksum}')
    if not dest.exists():
        root = cache / (key + '.tmp')
        root.mkdir(exist_ok=True)
        if url.endswith('.zip'):
            with zipfile.ZipFile(path) as z:
                z.extractall(root)
        elif 'codeload' in url:
            subprocess.run(['tar','-xzf',path,'-C',root,'--strip-components=1'],check=True)
        else:
            # Hosted Windows runners may not be able to create symlinks.
            with tarfile.open(path) as archive:
                archive.extractall(root, members=(m for m in archive if m.isfile()), filter='data')
                for m in archive.getmembers():
                    if m.issym() and m.name.endswith('.h'):
                        link = root / m.name
                        target = (link.parent / m.linkname).resolve()
                        if target.is_relative_to(root.resolve()) and target.is_file():
                            link.parent.mkdir(exist_ok=True, parents=True)
                            shutil.copyfile(target, link)
        dest.parent.mkdir(exist_ok=True)
        root.rename(dest)
    print(key, checksum[:12], flush=True)
    return checksum

with concurrent.futures.ThreadPoolExecutor(4) as pool:
    checksums = dict(zip(sources, pool.map(fetch, sources.items())))
