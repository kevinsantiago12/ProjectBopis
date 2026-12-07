@echo off
rem ---------------------------------------------------------------------------
rem CleanVO.bat - cleans the user's own voice recordings before ElevenLabs.
rem
rem   Drop raw takes (.wav / .flac / .mp3 / .m4a) in  ArtSource\Audio\VO\Raw
rem   Run this script (double-click, or from a terminal)
rem   Cleaned 48 kHz 24-bit WAVs land in              ArtSource\Audio\VO\Clean
rem
rem Raw files are never touched. A take already cleaned is skipped unless the
rem raw file is newer.
rem
rem Options:  -force          re-clean every take
rem           -strength N     de-click eagerness: 1.0 default, 1.5 catches
rem                           softer clicks, 0.7 only the obvious ones
rem           -report         list every click fixed, with its time
rem
rem Chain (kept gentle on purpose: heavy processing hurts ElevenLabs cloning
rem and voice-changer results more than a little leftover noise does):
rem   1. highpass 80 Hz      rumble, desk thumps, most of a plosive's "pop"
rem   2. plosive tamer       compresses only the 0-200 Hz band, so the burst
rem                          of a P/B gets squashed and the voice body doesn't
rem   3. declick.py          mouth clicks, saliva ticks, lip smacks (leaves
rem                          S sounds and T/K/P releases alone)
rem   4. afftdn (light)      room hiss, -10 dB at most
rem   5. loudnorm            -18 LUFS, peaks under -3 dBTP (ElevenLabs' advice)
rem
rem Needs: ffmpeg (winget install Gyan.FFmpeg) and Python 3.11 with numpy,
rem scipy, soundfile (py -3.11 -m pip install --user numpy scipy soundfile)
rem ---------------------------------------------------------------------------
setlocal EnableDelayedExpansion

set "ROOT=%~dp0..\.."
set "RAW=%ROOT%\ArtSource\Audio\VO\Raw"
set "OUT=%ROOT%\ArtSource\Audio\VO\Clean"
set "DECLICK=%~dp0declick.py"
set "TMP1=%TEMP%\cleanvo_stage1.wav"
set "TMP2=%TEMP%\cleanvo_stage2.wav"

set "FORCE=0"
set "STRENGTH=1.0"
set "REPORT="
:args
if "%~1"=="" goto argsdone
if /i "%~1"=="-force"    set "FORCE=1"
if /i "%~1"=="-report"   set "REPORT=--report"
if /i "%~1"=="-strength" (set "STRENGTH=%~2" & shift)
shift
goto args
:argsdone

rem ffmpeg: PATH first, then winget's own install folder (PATH only updates
rem in terminals opened after the install)
where ffmpeg >nul 2>nul || (
  for /d %%D in ("%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*") do (
    for /d %%B in ("%%D\ffmpeg-*") do set "PATH=%%B\bin;!PATH!"
  )
)
where ffmpeg >nul 2>nul || (
  echo ffmpeg was not found. Install it with:  winget install Gyan.FFmpeg
  exit /b 1
)
py -3.11 -c "import numpy, scipy, soundfile" >nul 2>nul || (
  echo Python libraries missing. Install with:
  echo   py -3.11 -m pip install --user numpy scipy soundfile
  exit /b 1
)

if not exist "%OUT%" mkdir "%OUT%"

rem --- the filter chains -----------------------------------------------------
set "HP=highpass=f=80:poles=2"
set "PLOSIVE=asplit=2[lo][hi];[lo]lowpass=f=200,acompressor=threshold=0.1:ratio=6:attack=1:release=60:makeup=1[loc];[hi]highpass=f=200[hic];[loc][hic]amix=inputs=2:normalize=0"
set "PRE=%HP%,%PLOSIVE%"
set "DENOISE=afftdn=nr=10:nf=-50:tn=1"
set "LOUD=loudnorm=I=-18:TP=-3:LRA=11"
set "POST=%DENOISE%,%LOUD%"

set /a DONE=0, SKIPPED=0, FAILED=0
for %%F in ("%RAW%\*.wav" "%RAW%\*.flac" "%RAW%\*.mp3" "%RAW%\*.m4a") do (
  set "DST=%OUT%\%%~nF.wav"
  set "RUN=1"
  if "!FORCE!"=="0" if exist "!DST!" (
    rem skip unless the raw take is newer than the cleaned one
    for /f %%N in ('powershell -NoProfile -Command "if ((Get-Item -LiteralPath '%%~fF').LastWriteTime -gt (Get-Item -LiteralPath '!DST!').LastWriteTime) {1} else {0}"') do set "RUN=%%N"
  )
  if "!RUN!"=="1" (
    echo cleaning  %%~nxF
    set "OK=1"
    ffmpeg -hide_banner -loglevel error -y -i "%%~fF" -ac 1 -af "%PRE%" -ar 48000 -c:a pcm_f32le "%TMP1%" || set "OK=0"
    if "!OK!"=="1" py -3.11 "%DECLICK%" "%TMP1%" "%TMP2%" --strength !STRENGTH! !REPORT! || set "OK=0"
    if "!OK!"=="1" ffmpeg -hide_banner -loglevel error -y -i "%TMP2%" -af "%POST%" -ar 48000 -c:a pcm_s24le "!DST!" || set "OK=0"
    if "!OK!"=="1" (set /a DONE+=1) else (set /a FAILED+=1 & echo   FAILED: %%~nxF)
  ) else (
    set /a SKIPPED+=1
  )
)
del "%TMP1%" "%TMP2%" >nul 2>nul

echo.
echo cleaned !DONE!, skipped !SKIPPED! already clean, failed !FAILED!
echo output: %OUT%
endlocal
