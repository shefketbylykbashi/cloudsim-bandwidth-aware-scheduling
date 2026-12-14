@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || goto :folderError
if not exist "CloudSim-Lab2.jar" goto :jarError
set "JVM=java.exe"
if defined JAVA_HOME if exist "%JAVA_HOME%\bin\java.exe" set "JVM=%JAVA_HOME%\bin\java.exe"
if exist "runtime\bin\java.exe" set "JVM=runtime\bin\java.exe"
"%JVM%" -version >nul 2>&1
if errorlevel 1 goto :javaError
"%JVM%" -jar "CloudSim-Lab2.jar" "output" 2.0
if errorlevel 1 goto :runError
echo.
echo Simulimi perfundoi. Hapni dosjen output per rezultatet.
popd
pause
exit /b 0

:jarError
echo Mungon CloudSim-Lab2.jar. Nxirrni te gjithe skedaret nga ZIP-i.
goto :failed
:javaError
echo Nuk u gjet Java. Per Windows x64 perdorni ZIP-in me Java 21 te perfshire.
echo Nxirrni te gjithe skedaret perpara se te hapni run.bat.
goto :failed
:runError
echo Simulimi deshtoi. Kontrolloni Java 21 dhe lejen per te shkruar ne dosjen output.
:failed
popd
pause
exit /b 1

:folderError
echo Nuk u hap dosja e projektit. Nxirrni ZIP-in ne nje dosje lokale.
pause
exit /b 1
