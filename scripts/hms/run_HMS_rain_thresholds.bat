@echo off
rem Paper 1, D3: computes the four HEC-HMS rainfall-threshold projects headless (HEC-HMS 4.12).
rem Each project: SER-0x\02_hydrology\HMS_<name>_RainThresholds\<name>_RainThresholds.hms (open it in HEC-HMS to see the runs).
rem Output: results_peaks.csv in each project folder; console logs next to this file. Takes about 5-15 minutes.
set "HMS=C:\Program Files\HEC\HEC-HMS\4.12\HEC-HMS.cmd"
if not exist "%HMS%" (echo HEC-HMS.cmd not found in C:\Program Files\HEC\HEC-HMS\4.12 & pause & exit /b 1)
rem HEC-HMS.cmd calls jre\bin\java with a relative path: start in the HEC-HMS folder
cd /d "C:\Program Files\HEC\HEC-HMS\4.12"
rem set R to your 02_CASES folder
set "R=C:\path\to\02_CASES"
echo Computing SER-01_AgioiAnargyroi ...
call "%HMS%" -script "%R%\SER-01_AgioiAnargyroi\02_hydrology\HMS_AgioiAnargyroi_RainThresholds\run_thresholds_hms.py" > "%~dp0hms_SER-01.log" 2>&1
echo Computing SER-02_AgiaVarvara ...
call "%HMS%" -script "%R%\SER-02_AgiaVarvara\02_hydrology\HMS_AgiaVarvara_RainThresholds\run_thresholds_hms.py" > "%~dp0hms_SER-02.log" 2>&1
echo Computing SER-03_AgiosIoannis ...
call "%HMS%" -script "%R%\SER-03_AgiosIoannis\02_hydrology\HMS_AgiosIoannis_RainThresholds\run_thresholds_hms.py" > "%~dp0hms_SER-03.log" 2>&1
echo Computing SER-04_Krousovitis ...
call "%HMS%" -script "%R%\SER-04_Krousovitis\02_hydrology\HMS_Krousovitis_RainThresholds\run_thresholds_hms.py" > "%~dp0hms_SER-04.log" 2>&1
echo Done. Results: results_peaks.csv in each HMS_*_RainThresholds folder.
pause
