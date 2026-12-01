@echo off
rem Paper 2 (24/11/2026). 1) Exports the outlet hydrographs of the existing D3 rainfall-threshold runs (read only, nothing is recomputed).
rem 2) Computes the four storm-shape / soil-moisture sensitivity projects in parallel (four minimised windows; each closes when done).
set "HMS=C:\Program Files\HEC\HEC-HMS\4.12\HEC-HMS.cmd"
if not exist "%HMS%" (echo HEC-HMS.cmd not found & pause & exit /b 1)
cd /d "C:\Program Files\HEC\HEC-HMS\4.12"
echo Exporting D3 hydrographs SER-01 ...
call "%HMS%" -script "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\C_leadtime\export_SER-01.py" > "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\C_leadtime\export_SER-01.log" 2>&1
echo Exporting D3 hydrographs SER-02 ...
call "%HMS%" -script "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\C_leadtime\export_SER-02.py" > "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\C_leadtime\export_SER-02.log" 2>&1
echo Exporting D3 hydrographs SER-03 ...
call "%HMS%" -script "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\C_leadtime\export_SER-03.py" > "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\C_leadtime\export_SER-03.log" 2>&1
echo Exporting D3 hydrographs SER-04 ...
call "%HMS%" -script "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\C_leadtime\export_SER-04.py" > "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\C_leadtime\export_SER-04.log" 2>&1
start "P2sens SER-01" /min "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\G_hms_sensitivity\run_SER-01.bat"
start "P2sens SER-02" /min "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\G_hms_sensitivity\run_SER-02.bat"
start "P2sens SER-03" /min "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\G_hms_sensitivity\run_SER-03.bat"
start "P2sens SER-04" /min "E:\mylab\classes2026\udrauliki_anoixton\lectures14_meleti orio8etisis\04_PAPERS\P2_rain_thresholds\analysis\G_hms_sensitivity\run_SER-04.bat"
echo The four sensitivity runs have started in minimised windows. This window can be closed.
