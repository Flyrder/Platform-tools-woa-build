from pathlib import Path
import shutil
def change(file, old, new):
    path=Path('src')/file
    data=path.read_text()
    if new in data: return
    if old not in data: raise RuntimeError(f'Unexpected source {path}: {old}')
    path.write_text(data.replace(old,new),newline='\n')

# The original MS compiler accepted false for pointer returns.
for file,lines in {
    'api/adb_api.cpp':[437],
    'api/adb_legacy_endpoint_object.cpp':[56],
    'api/adb_legacy_interface.cpp':[70,81,233,253],
    'winusb/adb_winusb_endpoint_object.cpp':[107],
    'winusb/adb_winusb_interface.cpp':[72,81,89,95,107,312,322],
}.items():
    p=Path('src/usb')/file
    data=p.read_text().splitlines(True)
    original=data.copy()
    for i in lines:
        data[i-1]=data[i-1].replace('return false;', 'return nullptr;')
        assert 'return nullptr;' in data[i-1]
    if data!=original: p.write_text(''.join(data), newline='\n')

# Modern MinGW provides the appropriate wstat overload for struct stat.
change('adb/sysdeps/win32/stat.cpp','#if defined(_FILE_OFFSET_BITS)', '#if !defined(__MINGW32__) && defined(_FILE_OFFSET_BITS)')
change('adb/client/usb_libusb_hotplug.cpp','(time_t)libusb_inhouse_hotplug', '(long)libusb_inhouse_hotplug')
change('adb/client/adbusb/windows.cpp','#include <winusb.h>', '#include <winusb.h>\n#include "usb_speed.h"')
change('libziparchive/zip_cd_entry_map.h','uint16_t name_length : 12;', 'uint32_t name_length : 12;')
change('core/fastboot/usb.h','struct usb_ifc_info {','#undef interface\nstruct usb_ifc_info {')
for name in ['asset_manager.h','configuration.h']:
    out=Path('out/gen/android')/name
    out.parent.mkdir(exist_ok=True,parents=True)
    if not out.exists(): shutil.copyfile(Path('src/native')/name,out)
change('adb/adb.cpp', 'pid: %d\\n", pid);', 'pid: %lld\\n", static_cast<long long>(pid));')
change('adb/adb.cpp', '(pid %d) ---", pid);', '(pid %lld) ---", static_cast<long long>(pid));')
change('adb/client/usb_windows.cpp', 'allocate %u bytes for usb_handle', 'allocate %zu bytes for usb_handle')
change('adb/client/commandline.cpp', 'auto handle = (HANDLE)fd;', 'auto handle = reinterpret_cast<HANDLE>(static_cast<intptr_t>(fd));')
