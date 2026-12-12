# Android Platform-Tools for Windows on ARM64

Unofficial native build from the [Android Open Source Project](https://android.googlesource.com/platform/packages/modules/adb/+/refs/tags/android-17.0.0_r2/). The source tag is `android-17.0.0_r2` ([37.0.1](https://android.googlesource.com/platform/development/+/refs/tags/android-17.0.0_r2/sdk/plat_tools_source.prop_template)). This project is independent of Google.

The [Windows ARM64 workflow](https://github.com/Flyrder/Platform-tools-woa-build/actions/workflows/build.yml) builds eight programs and two USB DLLs. Download the `platform-tools-windows-arm64` artifact from a successful run. Extract both ZIP layers, keep the DLLs beside the tools, then open PowerShell in the extracted directory.

```powershell
.\platform-tools\adb.exe version
.\platform-tools\fastboot.exe --version
```

## Build locally

Use Windows 11 ARM64, PowerShell 7.3+, Python 3.12+, CMake 3.25+, Git, JDK 21+, Rust with the GNU LLVM Windows ARM64 target, and [LLVM-MinGW 20261020 UCRT aarch64](https://github.com/mstorsjo/llvm-mingw/releases/tag/20261020) on PATH. The build uses curl.exe and tar.exe from Windows. The first run downloads sources, build helpers, and missing Android SDK Java libraries. An existing Android 36 SDK under `ANDROID_HOME` works too.

```powershell
rustup target add aarch64-pc-windows-gnullvm
./build.ps1
```

The output is `out/platform-tools-windows-arm64.zip` with a SHA-256 digest in `out/SHA256SUMS`. The unpacked folder is `out/platform-tools`. No installation or PATH change is performed.

## Contents and verification

- ADB with USB, Rust mDNS, and a Fast Deploy agent compiled from Java sources
- Fastboot, AdbWinApi.dll, and AdbWinUsbApi.dll
- etc1tool, hprof-conv, make_f2fs, make_f2fs_casefold, mke2fs, and sqlite3

`python verify.py` checks ARM64 PE headers and DLL loading, starts a separate ADB server on a temporary port, scans for devices, and checks companion tools. These tests do not exercise USB transfers, flashing, or phone pairing. The binaries are unsigned.

## Sources

See `fetch.py`, `sources.lock.json`, and `Cargo.lock` for pinned inputs. Gitiles changes tar timestamps, so its pins cover the filenames, contents and link targets. Other downloads use archive hashes. `patch.py` and `compat/` carry the Windows and MinGW adaptations. The build uses Android.bp source selections and was informed by [nmeum/android-tools](https://github.com/nmeum/android-tools).

Upstream licenses apply to the respective components. See NOTICE.txt inside the package. The matching `source-archives` workflow artifact contains source tarballs including e2fsprogs, f2fs-tools, and libusb. To rebuild those inputs, unpack the archives into `cache/` at the same Git revision and run the build script. Keep corresponding source available if redistributing binaries.
