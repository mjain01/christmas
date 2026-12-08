@echo off
rem Opens leaderboard.html in full screen with automatic reading of scores.ods (no prompts).
set "DIR=%~dp0"
set "URL=file:///%DIR:\=/%leaderboard.html"
set "URL=%URL: =%20%"
set "ARGS=--allow-file-access-from-files --user-data-dir="%TEMP%\christmas-leaderboard-profile" --start-fullscreen --no-first-run --disable-session-crashed-bubble"
for %%B in ("%ProgramFiles%\Google\Chrome\Application\chrome.exe" "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" "%LocalAppData%\Google\Chrome\Application\chrome.exe" "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe") do (
  if exist %%B (start "" %%B %ARGS% "%URL%" & exit /b)
)
echo Chrome or Edge was not found. Please install one of them.
pause
