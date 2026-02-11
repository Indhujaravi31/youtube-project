@echo off
echo ============================================
echo Tamil Video Generator - Quick Launcher
echo ============================================
echo.
echo Commands:
echo   1. Generate videos 1-5
echo   2. Generate videos 6-10  
echo   3. Check status
echo   4. Reset tracking
echo   5. Custom batch
echo   6. Exit
echo.
choice /c 123456 /n /m "Select option (1-6): "

if errorlevel 6 goto :end
if errorlevel 5 goto :custom
if errorlevel 4 goto :reset
if errorlevel 3 goto :status
if errorlevel 2 goto :batch2
if errorlevel 1 goto :batch1

:batch1
echo.
echo Generating videos 1-5...
python batch_video_generator.py batch 1 5
pause
goto :end

:batch2
echo.
echo Generating videos 6-10...
python batch_video_generator.py batch 6 5
pause
goto :end

:status
echo.
python batch_video_generator.py status
pause
goto :end

:reset
echo.
python batch_video_generator.py reset
pause
goto :end

:custom
echo.
set /p start="Enter start number: "
set /p count="Enter count: "
echo.
echo Generating videos %start% to %count%...
python batch_video_generator.py batch %start% %count%
pause
goto :end

:end
