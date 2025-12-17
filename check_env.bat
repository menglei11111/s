@echo off

REM Diagnostic script
ECHO Current directory: %cd%
ECHO.

REM Check if files exist
IF EXIST "d:\数字经济概论\simple_extract.py" (
    ECHO Found simple_extract.py
) ELSE (
    ECHO Error: simple_extract.py not found
    PAUSE
    EXIT /B 1
)

REM Try running a simple Python command
ECHO Running simple Python command...
"C:\Windows\py" -c "print('Python test successful')"
IF %errorlevel% neq 0 (
    ECHO Python command failed
    PAUSE
    EXIT /B 1
)

ECHO.
ECHO Now running the actual script...
"C:\Windows\py" "d:\数字经济概论\simple_extract.py"

ECHO.
ECHO Script exited with code: %errorlevel%
PAUSE