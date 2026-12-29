J.A.R.V.I.S. Desktop 2.0   |   Windows x64

UPGRADING FROM 1.2
Close Jarvis. Back up your project and the complete %USERPROFILE%\.jarvis
folder, including memory.key. Keep these private. Install in a NEW folder.
If you changed JARVIS_DATA_DIR, configure the same absolute path in .env
before launch. No database migration is needed. Use Start-JARVIS.cmd
from this folder. Keep your old copy until you finish testing.

FIRST RUN
1. Extract the entire ZIP into a writable folder. Install 64-bit Python
   3.11 or 3.12 and Node.js 24 with npm. Internet is needed during setup.
2. Run Setup-Windows.cmd. For optional local speech run Setup-Voice.cmd.
3. Run Start-JARVIS.cmd. For open-ended AI chat, install Ollama and run
   ollama pull qwen3.5:4b
   You can try direct commands without that download.

TRY 2.0
* Press Ctrl+K, search for math, press Enter to edit and Enter to send.
* Try "Remind me in ten minutes to stretch". Press Ctrl+4 for Planner.
* Choose Sprint above the globe for short chat without model tools.
  Choose Auto for everyday use and Depth for longer explanations.
* On slower machines enable Low power globe in Settings.
* Read README.md for privacy settings, devices and troubleshooting.

TEST ONE THING AT A TIME
* Type "What time is it?" then press Enter. This bypasses Ollama.
  Try "Check my CPU and RAM usage" or "Open browser".
* Commands in the bottom left opens app, playback and close controls.
  Pick an installed app. /note opens Memory. /weather opens city search.
  Close actions require confirmation. Save your work first.
* Open Settings before enabling voice. Select a microphone and output.
  Try Test speakers and Test mic. Speak during the 2.4-second test.
  If silent or too quiet, try another endpoint. If already armed,
  select Sleep first. Device choices apply until restart.
* Close Settings. Click the mic, choose Enable voice and wait for Armed.
  Click the mic AGAIN, wait for Listening and say "What time is it?"
  Or say "Jarvis", wait for the chime and ask. Speech is English.
  For typed replies turn on Read typed replies while armed in Settings.
* Enable Hand tracking. Face your whole palm toward the webcam in good
  light. Look for a moving skeleton. Pinch thumb and index, move and
  release. If needed stop tracking and select Camera 1 in Settings.
  In Windows Privacy settings allow desktop apps to use camera and mic.
  Close other camera apps. The eye icon hides the drawing. Turn hand
  tracking off to release the webcam.
* Ask "Write a two-line greeting for ClickLytics" to test Qwen.
  Initial loading can take time. Text appears as generated. Stop cancels
  generation. Actions already dispatched may finish. Voice follows the
  completed reply.

TROUBLESHOOTING
Close JARVIS and run Check-JARVIS.cmd. Look for CHECK lines. The script
tests installed components without opening the camera or microphone.
Missing optional apps affect only those launchers. Redact private paths
before sharing any errors.

To persist selections edit .env and restart. Set JARVIS_CAMERA_INDEX to
your camera number. For sound set JARVIS_INPUT_DEVICE and
JARVIS_OUTPUT_DEVICE to the numbers in Settings without a leading #.
Try JARVIS_SPEECH_RMS=0.005 if the mic test is too low. Raise to 0.015
if noise keeps Listening active. For more accurate English transcription
set JARVIS_WHISPER_MODEL=base.en, close the app and rerun Setup-Voice.cmd.
Default tiny.en prioritizes speed. See README.md for other platforms.

## Desktop 2.0

The same authenticated host handles `GET /v1/agenda` for the first 50 pending reminders, sorted by due time and ID, and `POST /v1/tune` with `{"mode":"sprint"}`, `auto` or `depth`. The mode is process-local. Changing it during a turn returns a user error. `GET /v1/status` exposes `reply_mode`. Chat replies add `origin`, `route` and `elapsed_ms`.

Credential handling precedes `quick.py` and `instant.py`. Only current user input enters direct routing. Arithmetic traverses a short numeric expression tree with limited exponents and magnitude. Timers and notes reuse the existing validated storage tools. Web shortcuts encode search text into a fixed provider URL and require desktop and web permissions. No additional model tools are exposed. Direct turns do not enter model history.

The planner stores the same encrypted reminders as Memory. The HUD counts down locally and refreshes the pending list on save, acknowledgment, deletion and reconnect. `/v1/reminders` continues to return due items only. The gesture cycle and Ctrl+1 through Ctrl+4 follow Overview, Memory, Activity and Planner.
