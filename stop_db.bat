@echo off
setlocal
set DBHOST=%TTGEN_DB_HOST%
if "%DBHOST%"=="" set DBHOST=127.0.0.1
set DBUSER=%TTGEN_DB_USER%
if "%DBUSER%"=="" set DBUSER=root
set DBPASS=
if not "%TTGEN_DB_PASSWORD%"=="" set DBPASS=-p%TTGEN_DB_PASSWORD%
"%~dp0..\db-server\bin\mariadb-admin.exe" -u %DBUSER% %DBPASS% -h %DBHOST% shutdown
echo MariaDB stopped.
