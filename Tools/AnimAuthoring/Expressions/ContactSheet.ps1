# Puts a round's expression renders on one sheet: a row per shot, a column per expression, labelled.
# Usage: .\Tools\AnimAuthoring\Expressions\ContactSheet.ps1 r1 [crop-top-fraction]
param([string]$Round = "r1", [double]$CropTop = 0.0, [double]$CropBottom = 0.0, [int]$Cell = 300)
Add-Type -AssemblyName System.Drawing
$dir = Join-Path $PSScriptRoot "..\..\..\Saved\AnimAuthoring\Expressions\$Round" | Resolve-Path
$order = "Neutral", "Tired", "Scowl", "Worried", "Pain", "Angry", "Smirk"
$shots = "front", "three_q"
$names = $order | Where-Object { Test-Path (Join-Path $dir "$($_)_front.png") }
$extra = Get-ChildItem $dir -Filter "*_front.png" | ForEach-Object { $_.Name -replace "_front.png$", "" } | Where-Object { $names -notcontains $_ }
$names = @($names) + @($extra)
$h = [int]($Cell * 760 / 640 * (1 - $CropTop - $CropBottom))
$sheet = New-Object System.Drawing.Bitmap ($Cell * $names.Count), ($h * $shots.Count + 24)
$g = [System.Drawing.Graphics]::FromImage($sheet)
$g.Clear([System.Drawing.Color]::Black)
$g.InterpolationMode = "HighQualityBicubic"
$font = New-Object System.Drawing.Font "Arial", 12
for ($i = 0; $i -lt $names.Count; $i++) {
    $g.DrawString($names[$i], $font, [System.Drawing.Brushes]::White, ($i * $Cell + 6), 4)
    for ($j = 0; $j -lt $shots.Count; $j++) {
        $p = Join-Path $dir "$($names[$i])_$($shots[$j]).png"
        if (-not (Test-Path $p)) { continue }
        $img = [System.Drawing.Image]::FromFile($p)
        $sy = [int]($img.Height * $CropTop); $sh = [int]($img.Height * (1 - $CropTop - $CropBottom))
        $src = New-Object System.Drawing.Rectangle 0, $sy, $img.Width, $sh
        $w = $Cell
        $dst = New-Object System.Drawing.Rectangle ($i * $Cell + ($Cell - $w) / 2), (24 + $j * $h), $w, $h
        $g.DrawImage($img, $dst, $src, [System.Drawing.GraphicsUnit]::Pixel)
        $img.Dispose()
    }
}
$out = Join-Path $dir "sheet.png"
$sheet.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $sheet.Dispose()
$out
