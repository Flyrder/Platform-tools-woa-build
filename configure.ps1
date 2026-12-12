$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$ninja = (Resolve-Path src/ninja/ninja.exe).Path
cmake -S . -B out -G Ninja "-DCMAKE_MAKE_PROGRAM=$ninja" -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=aarch64-w64-mingw32-clang -DCMAKE_CXX_COMPILER=aarch64-w64-mingw32-clang++ "-DCMAKE_POLICY_VERSION_MINIMUM=3.5"
if ($LASTEXITCODE) { throw 'Configuration failed' }
