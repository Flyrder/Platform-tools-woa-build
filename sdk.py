from pathlib import Path
import hashlib
import os
import subprocess
import zipfile

def sdk_jar(relative, archive, member, expected):
    installed = Path(os.getenv('ANDROID_HOME', 'cache/sdk')) / relative
    if installed.is_file():
        return installed
    dest = Path('cache') / Path(relative).name
    if not dest.exists():
        path = Path('cache') / archive
        subprocess.run(['curl.exe','-fsSL','--retry','4','-o',path,
                        'https://dl.google.com/android/repository/'+archive], check=True)
        with zipfile.ZipFile(path) as z:
            name, = [s for s in z.namelist() if s.endswith('/'+member)]
            dest.write_bytes(z.read(name))
    if hashlib.sha256(dest.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Unexpected SDK file {dest}')
    return dest

android = sdk_jar('platforms/android-36/android.jar','platform-36_r02.zip','android.jar',
                  'd9eb9da824d9e247a352f570f01e1169e725b2954bca9e283a71786c59b59f9a')
d8 = sdk_jar('build-tools/36.0.0/lib/d8.jar','build-tools_r36_windows.zip','lib/d8.jar',
             '4097ff9c46c185c6e7214da7fe9b1befb5adeea5cc9ca349270e0249904f9240')
