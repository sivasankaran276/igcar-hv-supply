@echo off
setlocal enabledelayedexpansion

:: IGCAR Analog HV DC-DC Power Supply — KiCad 10 Automated DRC, Gerber, Drill & BOM Exporter
set "KICAD_CLI=C:\Users\DELL\AppData\Local\Programs\KiCad\10.0\bin\kicad-cli.exe"
set "KICAD_DIR=E:\igcar-hv-supply\03_kicad\IGCAR_HV_Supply"
set "OUT_DIR=E:\igcar-hv-supply\05_reports\fab"

if not exist "%KICAD_CLI%" (
    echo [ERROR] kicad-cli.exe not found at %KICAD_CLI%
    exit /b 1
)

mkdir "%OUT_DIR%\gerbers" 2>nul

:: Auto-find first .kicad_pcb and .kicad_sch in 03_kicad
set "PCB_FILE="
for %%f in ("%KICAD_DIR%\*.kicad_pcb") do set "PCB_FILE=%%f"
set "SCH_FILE="
for %%f in ("%KICAD_DIR%\*.kicad_sch") do set "SCH_FILE=%%f"

if defined PCB_FILE (
    echo [1/3] Running KiCad HV DRC on %PCB_FILE% ...
    "%KICAD_CLI%" pcb drc --severity-all --format json --output "%OUT_DIR%\drc_report.json" "%PCB_FILE%"

    echo [2/3] Exporting Gerbers & Drill files ...
    "%KICAD_CLI%" pcb export gerbers --output "%OUT_DIR%\gerbers\" "%PCB_FILE%"
    "%KICAD_CLI%" pcb export drill --output "%OUT_DIR%\gerbers\" "%PCB_FILE%"
) else (
    echo [WARN] No .kicad_pcb found in %KICAD_DIR% yet.
)

if defined SCH_FILE (
    echo [3/3] Exporting BOM CSV from %SCH_FILE% ...
    "%KICAD_CLI%" sch export bom --output "%OUT_DIR%\bom.csv" "%SCH_FILE%"
) else (
    echo [WARN] No .kicad_sch found in %KICAD_DIR% yet.
)

echo.
echo [DONE] Release outputs saved to %OUT_DIR%
endlocal
