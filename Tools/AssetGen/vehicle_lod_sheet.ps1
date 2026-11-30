<#
Puts vehicle_lod_preview_ue.py's renders side by side: for each <Car>_<dist>m, LOD0-LOD3 in a 2x2 sheet with the
LOD and triangle count on each, to <Car>_<dist>m_sheet.png in the same folder. -Crop keeps the middle of each frame
(where the car is) instead of shrinking the whole frame.
    .\Tools\AssetGen\vehicle_lod_sheet.ps1
#>
param([double]$Crop = 0.7)
Add-Type -AssemblyName System.Drawing
$dir = Join-Path $PSScriptRoot "..\..\Saved\AssetGen\preview\vehiclelod"
$tris = @{ Hatchback = @(49959, 29976, 17486, 12489); Pickup = @(58738, 35243, 20559, 14685); SUV = @(106173, 63704, 37160, 26543) }
$json = Join-Path $dir "tris.json"   # written by vehicle_lod_preview_ue.py
if (Test-Path $json) { (Get-Content $json -Raw | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $tris[$_.Name] = @($_.Value) } }
Get-ChildItem $dir -Filter "*_LOD0.png" | ForEach-Object {
    $stem = $_.Name -replace "_LOD0\.png$", ""
    $car = $stem -replace "_\d+m$", ""
    $sheet = New-Object System.Drawing.Bitmap 1600, 900
    $g = [System.Drawing.Graphics]::FromImage($sheet)
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $font = New-Object System.Drawing.Font "Arial", 20, ([System.Drawing.FontStyle]::Bold)
    for ($i = 0; $i -lt 4; $i++) {
        $p = Join-Path $dir ("{0}_LOD{1}.png" -f $stem, $i)
        if (-not (Test-Path $p)) { continue }
        $img = [System.Drawing.Image]::FromFile($p)
        $w = [int]($img.Width * $Crop); $h = [int]($img.Height * $Crop)
        $src = New-Object System.Drawing.Rectangle ([int](($img.Width - $w) / 2)), ([int](($img.Height - $h) / 2)), $w, $h
        $dst = New-Object System.Drawing.Rectangle (($i % 2) * 800), ([math]::Floor($i / 2) * 450), 800, 450
        $g.DrawImage($img, $dst, $src, [System.Drawing.GraphicsUnit]::Pixel)
        $label = "LOD{0}  {1:N0} tris" -f $i, $tris[$car][$i]
        $g.FillRectangle([System.Drawing.Brushes]::Black, $dst.X, $dst.Y, 300, 36)
        $g.DrawString($label, $font, [System.Drawing.Brushes]::White, $dst.X + 6, $dst.Y + 3)
        $img.Dispose()
    }
    $g.DrawLine([System.Drawing.Pens]::Gray, 800, 0, 800, 900); $g.DrawLine([System.Drawing.Pens]::Gray, 0, 450, 1600, 450)
    $out = Join-Path $dir ($stem + "_sheet.png")
    $sheet.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $sheet.Dispose()
    Write-Output "wrote $out"
}
