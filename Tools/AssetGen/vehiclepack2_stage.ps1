<#
Brings VehicleVarietyPack Volume 2 vehicles into Bopis without the 4K textures ever reaching it.

  -Stage    copies the side project's .uproject, Config and the listed meshes' pack dependencies (from
            vehiclepack2_audit_ue.py's Saved/vehiclepack2_audit.txt) into a staging project, then cuts the textures
            there (vehiclepack_reduce_ue.py with VEHPACK=vol2) and exports the paint textures
            (vehiclepaint2_export_ue.py).
  -Install  copies the staged Content/VehicleVarietyVol2 into Bopis. New files only: it stops if any already exist,
            so the open editor never has an asset swapped under it.

Default vehicles: the sedan and the SUV (2026-11-15: "add them to Bopis, except the camper and delivery van").
    .\Tools\AssetGen\vehiclepack2_stage.ps1 -Stage -StageDir <scratch>\Vol2Stage
    .\Tools\AssetGen\vehiclepack2_stage.ps1 -Install -StageDir <scratch>\Vol2Stage
#>
param(
    [switch]$Stage,
    [switch]$Install,
    [Parameter(Mandatory = $true)][string]$StageDir,
    [string]$Source = (Join-Path $PSScriptRoot '..\..\..\VehicleVarietyPackVolume2'),
    [string[]]$Meshes = @('SM_Sedan_01a', 'SM_SUV_01a')
)
$ErrorActionPreference = 'Stop'
$Bopis = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$Source = (Resolve-Path $Source).Path

if ($Stage) {
    $audit = Get-Content (Join-Path $Source 'Saved\vehiclepack2_audit.txt')
    $packages = @()
    foreach ($m in $Meshes) {
        $packages += "/Game/VehicleVarietyVol2/Meshes/$m"
        $in = $false
        foreach ($line in $audit) {
            if ($line -match '^SM_') { $in = $line.StartsWith("$m ") }
            elseif ($in -and $line -match '^\s+(/Game/VehicleVarietyVol2/\S+)') { $packages += $Matches[1] }
        }
    }
    $packages = $packages | Sort-Object -Unique
    New-Item -ItemType Directory -Force $StageDir | Out-Null
    Copy-Item (Join-Path $Source 'VehicleVarietyPackVolume2.uproject') $StageDir -Force
    Copy-Item (Join-Path $Source 'Config') $StageDir -Recurse -Force
    foreach ($p in $packages) {
        $rel = $p.Substring(6) + '.uasset'                       # drop "/Game/"
        $dst = Join-Path $StageDir "Content\$rel"
        New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
        Copy-Item (Join-Path $Source "Content\$rel") $dst -Force
    }
    Write-Output "staged $($packages.Count) packages"
    $uproject = Join-Path $StageDir 'VehicleVarietyPackVolume2.uproject'
    $env:VEHPACK = 'vol2'
    & (Join-Path $Bopis 'Tools\AnimAuthoring\RunUnreal.ps1') (Join-Path $PSScriptRoot 'vehiclepack_reduce_ue.py') -Project $uproject
    Remove-Item Env:VEHPACK
    & (Join-Path $Bopis 'Tools\AnimAuthoring\RunUnreal.ps1') (Join-Path $PSScriptRoot 'vehiclepaint2_export_ue.py') -Project $uproject
}

if ($Install) {
    $from = Join-Path $StageDir 'Content\VehicleVarietyVol2'
    $to = Join-Path $Bopis 'Content\VehicleVarietyVol2'
    $files = Get-ChildItem $from -Recurse -File
    $clash = $files | Where-Object { Test-Path (Join-Path $to $_.FullName.Substring($from.Length)) }
    if ($clash) { throw "already in Bopis, nothing copied: $($clash.Name -join ', ')" }
    foreach ($f in $files) {
        $dst = Join-Path $to $f.FullName.Substring($from.Length)
        New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
        Copy-Item $f.FullName $dst
    }
    $mb = [math]::Round(($files | Measure-Object Length -Sum).Sum / 1MB)
    Write-Output "installed $($files.Count) files ($mb MB) into $to"
}
