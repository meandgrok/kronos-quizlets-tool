@echo off
rem DADQUIZ (kronos.dad) 'Doing and Done' gold-star quizlet on 127.0.0.1:43352
rem Opens in the ROM DECK Deck Host when it sits beside this ROM in a Pocket ROM
rem collection; otherwise starts standalone and opens in your browser.
setlocal
set DADQUIZ_PORT=43352
rem Windows lets a second python bind a port that is already listening, so never start a twin.
netstat -ano -p tcp | findstr /R /C:":%DADQUIZ_PORT% .*LISTENING" >nul && (
  echo DADQUIZ: port %DADQUIZ_PORT% already has a listener, not starting a second one.
  exit /b 0
)
cd /d "%~dp0"
python run-in-deck-host.py %*
if errorlevel 1 pause
