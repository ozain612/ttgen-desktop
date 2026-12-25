@echo off
setlocal
cd /d "%~dp0"
set DBSRV=%~dp0..\db-server
set DBDATA=%~dp0..\db-data
set BIN=%DBSRV%\bin
set DBHOST=%TTGEN_DB_HOST%
if "%DBHOST%"=="" set DBHOST=127.0.0.1
set DBUSER=%TTGEN_DB_USER%
if "%DBUSER%"=="" set DBUSER=root
set DBPASS=
if not "%TTGEN_DB_PASSWORD%"=="" set DBPASS=-p%TTGEN_DB_PASSWORD%

"%BIN%\mariadb-admin.exe" -u %DBUSER% %DBPASS% -h %DBHOST% ping >nul 2>nul
if not errorlevel 1 exit /b 0

echo Starting MariaDB...
start "" /min "%BIN%\mariadbd.exe" --basedir="%DBSRV%" --datadir="%DBDATA%" --port=3306

set /a tries=0
:wait
"%BIN%\mariadb-admin.exe" -u %DBUSER% %DBPASS% -h %DBHOST% ping >nul 2>nul
if not errorlevel 1 exit /b 0
set /a tries+=1
if %tries% geq 60 goto timeout
powershell -NoProfile -Command "Start-Sleep -Milliseconds 250" >nul 2>nul
goto wait

:timeout
echo ERROR: MariaDB did not start. See "%DBSRV%\mysqld.err.log"
exit /b 1
