@echo off
rem MOMQUIZ (kronos.mom) mood quizlet ('mood of me') on 127.0.0.1:43351
rem Opens in the ROM DECK Deck Host when it sits beside this ROM in a Pocket ROM
rem collection; otherwise starts standalone and opens in your browser.
setlocal
set MOMQUIZ_PORT=43351
rem Windows lets a second python bind a port that is already listening, so never start a twin.
netstat -ano -p tcp | findstr /R /C:":%MOMQUIZ_PORT% .*LISTENING" >nul && (
  echo MOMQUIZ: port %MOMQUIZ_PORT% already has a listener, not starting a second one.
  exit /b 0
)
cd /d "%~dp0"
python run-in-deck-host.py %*
if errorlevel 1 pause
