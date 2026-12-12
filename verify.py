"""Local smoke tests. Never issue a command to an attached Android device."""
from pathlib import Path
import ctypes
import os
import socket
import struct
import subprocess
import tempfile

root = Path('out/platform-tools').resolve()
tools = ['adb', 'fastboot', 'etc1tool', 'hprof-conv', 'make_f2fs', 'make_f2fs_casefold', 'mke2fs', 'sqlite3']
dlls = ['AdbWinApi.dll', 'AdbWinUsbApi.dll']
for name in [t+'.exe' for t in tools] + dlls:
    data = (root/name).read_bytes()
    start, = struct.unpack_from('<I', data, 60)
    if data[start:start+6] != b'PE\0\0\x64\xaa':
        raise RuntimeError(f'{name} is not Windows ARM64')
    print('ARM64', name)
with os.add_dll_directory(str(root)):
    api = ctypes.WinDLL(str(root/dlls[0]))
    usb = ctypes.WinDLL(str(root/dlls[1]))
    getattr(api, 'AdbEnumInterfaces')
    getattr(usb, 'InstantiateWinUsbInterface')

def run(tool, *args):
    result = subprocess.run([root/(tool+'.exe'),*args], capture_output=True,
                            env=dict(os.environ, ADB_MDNS_AUTO_CONNECT='0'), timeout=40)
    output = (result.stdout+result.stderr).decode(errors='replace')
    if result.returncode:
        raise RuntimeError(f'{tool} {args}: {result.returncode}\n{output}')
    return output

def check(value, expected):
    if expected not in value:
        raise RuntimeError(f'Expected {expected!r} in {value!r}')

for tool, flag in [('adb','version'), ('fastboot','--version')]:
    check(run(tool, flag), '37.0.1-local-windows-arm64')
run('fastboot', 'devices')
check(run('sqlite3', ':memory:', 'select 123*2;'), '246')
for tool in ('make_f2fs', 'make_f2fs_casefold', 'mke2fs'):
    run(tool, '-V')
with tempfile.TemporaryDirectory() as d:
    src, dst = Path(d)/'sample.hprof', Path(d)/'converted.hprof'
    src.write_bytes(b'JAVA PROFILE 1.0.3\0'+struct.pack('>IQ',4,0))
    run('hprof-conv',src,dst)
    check(dst.read_bytes(), b'JAVA PROFILE 1.0.2\0')
    run('adb','keygen',Path(d)/'testkey')
    if not (Path(d)/'testkey.pub').is_file():
        raise RuntimeError('adb keygen failed')

# Leave the regular server on port 5037 alone.
with socket.socket() as sock:
    sock.bind(('127.0.0.1',0))
    port = str(sock.getsockname()[1])
def adb(*args):
    return run('adb','-P',port,*args)
adb('start-server')
try:
    check(adb('server-status'), 'local-windows-arm64')
    check(adb('devices'), 'List of devices attached')
    check(adb('host-features'), 'shell_v2')
finally:
    adb('kill-server')
print('All smoke tests passed')
