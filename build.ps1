#requires -Version 7.3
param([int]$Jobs = [Math]::Min(8, [Environment]::ProcessorCount))
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location $PSScriptRoot
python fetch.py
python patch.py
python generate.py
$mdns = 'src/adb/client/adbmdns'
Copy-Item Cargo.lock "$mdns/Cargo.lock" -Force
cargo rustc --locked --manifest-path "$mdns/Cargo.toml" --release --crate-type staticlib --target aarch64-pc-windows-gnullvm --target-dir out/rust
./configure.ps1
cmake --build out --parallel $Jobs
python verify.py
python package.py
