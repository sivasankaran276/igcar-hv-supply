@echo off
setlocal enabledelayedexpansion

REM ============================================================================
REM IGCAR Analog HV DC-DC Power Supply - One-Click KiCad 10 Release Builder
REM Reproduces: ERC, DRC, BOM, Gerbers, Excellon Drills + Maps, Gerber ZIP,
REM             CPL CSV, Schematic PDF, PCB Assembly PDF, 3D STEP, 3D Renders
REM ============================================================================

set "REPO_ROOT=%~dp0.."
for %%I in ("%REPO_ROOT%") do set "REPO_ROOT=%%~fI"

set "KICAD_DIR=%REPO_ROOT%\03_kicad\IGCAR_HV_Supply"
set "PCB_FILE=%KICAD_DIR%\IGCAR_HV_Supply.kicad_pcb"
set "SCH_FILE=%KICAD_DIR%\IGCAR_HV_Supply.kicad_sch"
set "FAB_DIR=%REPO_ROOT%\05_reports\fab"
set "GERB_DIR=%FAB_DIR%\gerbers"
set "PLOT_DIR=%REPO_ROOT%\05_reports\plots"
set "ZIP_FILE=%FAB_DIR%\IGCAR_HV_Supply_Gerbers_v1.0.zip"

REM Locate kicad-cli.exe (PATH, LocalAppData KiCad 10, or Program Files KiCad 10)
set "KICAD_CLI="
where kicad-cli.exe >nul 2>&1
if !errorlevel! equ 0 (
    for /f "delims=" %%P in ('where kicad-cli.exe') do (
        if not defined KICAD_CLI set "KICAD_CLI=%%P"
    )
)
if not defined KICAD_CLI if exist "%LOCALAPPDATA%\Programs\KiCad\10.0\bin\kicad-cli.exe" (
    set "KICAD_CLI=%LOCALAPPDATA%\Programs\KiCad\10.0\bin\kicad-cli.exe"
)
if not defined KICAD_CLI if exist "C:\Program Files\KiCad\10.0\bin\kicad-cli.exe" (
    set "KICAD_CLI=C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
)
if not defined KICAD_CLI (
    echo [ERROR] kicad-cli.exe not found. Install KiCad 10 or add kicad-cli to PATH.
    exit /b 1
)

if not exist "%SCH_FILE%" (
    echo [ERROR] Schematic not found: %SCH_FILE%
    exit /b 1
)
if not exist "%PCB_FILE%" (
    echo [ERROR] PCB file not found: %PCB_FILE%
    exit /b 1
)

echo Using KiCad CLI: %KICAD_CLI%
"%KICAD_CLI%" --version

if not exist "%FAB_DIR%" mkdir "%FAB_DIR%"
if not exist "%GERB_DIR%" mkdir "%GERB_DIR%"
if not exist "%PLOT_DIR%" mkdir "%PLOT_DIR%"

echo.
echo [1/10] Running Schematic ERC ...
"%KICAD_CLI%" sch erc --severity-error --exit-code-violations --output "%FAB_DIR%\erc_report.txt" "%SCH_FILE%"
if errorlevel 1 goto :fail

echo [2/10] Running PCB DRC (TXT and JSON) ...
"%KICAD_CLI%" pcb drc --severity-error --exit-code-violations --format report --output "%FAB_DIR%\drc_report.txt" "%PCB_FILE%"
if errorlevel 1 goto :fail
"%KICAD_CLI%" pcb drc --severity-error --exit-code-violations --format json --output "%FAB_DIR%\drc_report.json" "%PCB_FILE%"
if errorlevel 1 goto :fail

echo [3/10] Exporting Schematic BOM CSV ...
"%KICAD_CLI%" sch export bom --output "%FAB_DIR%\bom.csv" "%SCH_FILE%"
if errorlevel 1 goto :fail

echo [4/10] Exporting Manufacturing Gerbers ...
del /q "%GERB_DIR%\*" 2>nul
"%KICAD_CLI%" pcb export gerbers --output "%GERB_DIR%/" --layers "F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,F.Paste,B.Paste,Edge.Cuts" --subtract-soldermask --check-zones "%PCB_FILE%"
if errorlevel 1 goto :fail

echo [5/10] Exporting Excellon Drill Files and Drill Maps ...
"%KICAD_CLI%" pcb export drill --output "%GERB_DIR%/" --format excellon --excellon-units mm --excellon-zeros-format decimal --excellon-separate-th --generate-map --map-format pdf --generate-report "%PCB_FILE%"
if errorlevel 1 goto :fail

echo [6/10] Packaging Gerber + Drill Release ZIP ...
if exist "%ZIP_FILE%" del /q "%ZIP_FILE%"
powershell -NoProfile -Command "Compress-Archive -Path '%GERB_DIR%\*' -DestinationPath '%ZIP_FILE%' -Force"
if errorlevel 1 goto :fail

echo [7/10] Exporting Pick-and-Place CPL CSV (Both Sides, mm) ...
"%KICAD_CLI%" pcb export pos --output "%FAB_DIR%\IGCAR_HV_Supply_CPL.csv" --side both --format csv --units mm "%PCB_FILE%"
if errorlevel 1 goto :fail

echo [8/10] Exporting Schematic PDF and PCB Assembly Drawing PDF ...
"%KICAD_CLI%" sch export pdf --output "%FAB_DIR%\IGCAR_HV_Supply_Schematic.pdf" "%SCH_FILE%"
if errorlevel 1 goto :fail
"%KICAD_CLI%" pcb export pdf --output "%FAB_DIR%\IGCAR_HV_Supply_PCB_Assembly.pdf" --layers "F.Fab,F.SilkS,Edge.Cuts" --mode-single --sketch-pads-on-fab-layers --subtract-soldermask --include-border-title --black-and-white --scale 1 --check-zones "%PCB_FILE%"
if errorlevel 1 goto :fail

echo [9/10] Exporting 3D Mechanical STEP Model ...
"%KICAD_CLI%" pcb export step --output "%FAB_DIR%\IGCAR_HV_Supply_3D.step" --force --subst-models --cut-vias-in-body "%PCB_FILE%"
if errorlevel 1 goto :fail

echo [10/10] Rendering High-Resolution 3D Board Views (Top and Bottom) ...
"%KICAD_CLI%" pcb render --output "%PLOT_DIR%\pcb_3d_top.png" --width 2400 --height 1800 --side top --background transparent --quality basic --use-board-stackup-colors --zoom 1.15 "%PCB_FILE%"
if errorlevel 1 goto :fail
"%KICAD_CLI%" pcb render --output "%PLOT_DIR%\pcb_3d_bottom.png" --width 2400 --height 1800 --side bottom --background transparent --quality basic --use-board-stackup-colors --zoom 1.15 "%PCB_FILE%"
if errorlevel 1 goto :fail

echo.
echo [DONE] Full KiCad release package built cleanly:
echo   Fab Deliverables : %FAB_DIR%
echo   Gerber ZIP       : %ZIP_FILE%
echo   3D Renders       : %PLOT_DIR%\pcb_3d_top.png, pcb_3d_bottom.png
exit /b 0

:fail
echo.
echo [ERROR] Release build failed at exit code %errorlevel%.
exit /b %errorlevel%
endlocal