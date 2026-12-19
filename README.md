# J.A.R.V.I.S. Desktop Assistant

<p align="center">
  <img src="snapshot.png" alt="Jarvis Illustration" width="800"/>
</p>

**Version 1.2 · Steps 1 through 4**

The desktop uses Electron, React, Vite, Tailwind CSS and Three.js. Python runs the authenticated FastAPI service on your machine, including SQLite memory, hardware telemetry, MediaPipe Hands, OpenCV capture, voice and local Ollama tool calling. The ZIP includes the source, compiled HUD, tests and installers. It is a runnable project with first-run downloads. Python, Node, Electron, Ollama, AI weights and package caches are installed separately.

## Version 1.2

See [START-HERE.txt](START-HERE.txt) for Windows upgrade instructions, hardware checks and troubleshooting. Device selection applies for the session. Install-JARVIS.cmd includes voice. Setup-Windows.cmd still installs the desktop alone.

Chat streams with a 4,096-token context and up to 384 generated tokens per round. Qwen 3 requests disable extended thinking. Short time, system, launcher and playback commands bypass inference. Stop cancels generation while Commands stays available. Check Activity before retrying interrupted operations.

## Windows quick start

1. Install 64-bit [Python 3.11 or 3.12](https://www.python.org/downloads/windows/) with the Python Launcher, and [Node.js 24 LTS](https://nodejs.org/en/download) with npm. Close and reopen terminals after installing.
2. Extract the **entire** ZIP into a short writable path under your profile. Open the extracted `jarvis-desktop` folder. A fresh folder prevents mixing old dependencies with this release. If you already ran Steps 1–2, stop the old server and carry over your chosen settings. The same default `~/.jarvis` directory preserves existing memories.
3. Double-click `Install-JARVIS.cmd` once while online. It creates a private project environment, installs the Python, OpenCV and MediaPipe dependencies and downloads Electron. It preserves an existing `.env` and uses the prebuilt HUD. Wait for “Installation complete”.
4. Double-click `Start-JARVIS.cmd` each time you want the assistant. Wait for **Connected** in the upper right. This confirms the Python link. Check Ollama separately in Settings. Use the window’s X to close the desktop and its Python worker.
5. For a first test, type `/note My current project uses a 3D globe` and press Enter. Open **Memory**, search for `globe` and check the note. This works before you install Ollama. The webcam and microphone start off.

### macOS and Linux

Install CPython 3.11 or 3.12 with venv support and Node.js 24 with npm. On Debian or Ubuntu, install GTK 3, the usual Electron desktop libraries, OpenGL and libportaudio2. Install any desired system media helpers listed below. Run from the extracted project folder in a graphical desktop session.

```bash
bash setup.sh
npm start
```

Run `npm start` for later launches. On macOS grant camera and microphone permissions when requested and allow automation for the apps you control. Availability of transparency and native media controls depends on the operating system and window manager. Use a supported Python wheel architecture. The desktop dependency sets target Windows x64, Linux x64 and Apple Silicon.

## Use the HUD

- **Overview** shows the rotating Earth, live measurements, clock, weather, hand preview and log. Drag the globe to rotate it. Scroll to zoom. Use the four buttons below it to zoom out, pause, recenter or zoom in. Focus the globe and use the arrow keys and + or - for keyboard control. The ring moves gently at rest and responds to frequency frames during listening, chimes and speech.
- **Commands** or **Ctrl+K** opens app launchers and command shortcuts. Type text for Ollama or a slash command for a direct local action. The music buttons send volume down, previous, play/pause, next and volume up. The player must support media controls.
- **Memory** lets you add a note, set a local reminder time, search and delete entries. Check the reminder date and time before you save. Press **Done** on a due notification to acknowledge it.
- **Activity** shows this session’s replies and events. Select a reply for detailed tool results. Clear view removes the visible session entries. Stored notes remain in Memory.
- **Weather** opens a city search and five-day forecast. Verify the returned city and country. A nonempty `JARVIS_CITY` makes a lookup on connection. Set `JARVIS_WEATHER_ENABLED=false` to block weather lookups.
- **Settings** in the upper right checks the local model, manages voice sleep and wake, and changes swipe routing, preview, translucency and interface sounds. **F11** toggles full screen. **Ctrl+1/2/3** switches tabs. **Esc** dismisses the active dialog or reply.

### Gesture controls

Turn on **Hand tracking** in the lower-left panel. Keep one whole hand facing the webcam in even light. The camera-off drawing is an alignment guide. When a hand is detected the live 21-point skeleton follows it. The eye button hides the drawing while keeping tracking active. Turn the switch off to release the camera.

| Gesture | Result |
| --- | --- |
| Show an open palm and pinch the index finger to the thumb | Grab the globe on Overview. Keep your remaining fingers open and move your hand to rotate it |
| Hold the pinch and move your hand closer or farther away | Zoom in or out using the change in palm size. Release to stop dragging |
| Swipe an open palm left or right | Move across at least a quarter of the frame in under half a second. Left advances, right goes back |
| Settings → Swipe action → Skip tracks | Send next or previous media commands instead of changing tabs |
| Hold a thumbs-up for about 0.6 seconds | Start a manual voice turn after voice setup and activation |
| Hold a fist for about 0.6 seconds | Put voice to sleep. Camera tracking remains active |

The pinned MediaPipe Solutions Hands dependency includes the detector models. No separate camera-model download is needed. The Python worker mirrors the camera, keeps the latest frame and sends normalized landmarks to the HUD. The app does not save camera frames. Change `JARVIS_CAMERA_INDEX` in `.env` and restart if the wrong camera opens. Adjust `JARVIS_HAND_CONFIDENCE` or reduce `JARVIS_CAMERA_FPS` on slower machines.

### Direct commands in the bottom bar

| Input | Result |
| --- | --- |
| `/vitals`, `/memory`, `/activity` | Select a panel |
| `/camera` | Start or stop the hand tracker |
| `/note Review the demo` | Save a note locally |
| `/weather Karachi` | Request a city forecast online |
| `/open vscode`, `/close spotify` | Launch or request a confirmed close |
| `/media pause`, `/media next`, `/media volume_up` | Control playback and volume |
| `/listen`, `/sleep` | Control the voice worker |

## Enable conversation

In the commands below, `python` means the project interpreter. On Windows use `.\.venv\Scripts\python.exe`. On macOS or Linux use `.venv/bin/python`. Keep the desktop open for CLI commands that call the service. For backend-only use, close the desktop and run `python -m jarvis serve` yourself. Never start two servers on the same port.

1. Install [Ollama](https://ollama.com/download) on the same computer. For local-only operation, set `OLLAMA_NO_CLOUD=1` in the environment of **Ollama itself** before starting it. Restart an already running Ollama after changing its environment. The assistant's `.env` configures only the Python process.
2. Start the Ollama application or run `ollama serve` once. The default endpoint is `http://127.0.0.1:11434`.
3. Download a tool-capable model and verify the service.

```bash
ollama pull qwen3.5:4b
python -m jarvis doctor
python -m jarvis ask "Please check my CPU and RAM use."
python -m jarvis ask "Remember that my current project uses a holographic globe."
python -m jarvis ask "What do you know about my current project?"
```

To use another installed model such as `llama3.1:8b`, change `JARVIS_MODEL` and restart the assistant. A model must support [native tool calls](https://docs.ollama.com/capabilities/tool-calling). The CLI prints the spoken summary, complete answer and structured tool results. Direct tools, reminders and telemetry work with Ollama stopped.

## Enable offline speech

**Windows** - the full installer includes speech. To add or repair speech, close the desktop and run `Setup-Voice.cmd` once while online. Start the desktop again, click the microphone, then **Enable voice**. The mic button starts a manual turn after activation. Settings → Sleep or a held fist releases the microphone. Set `JARVIS_VOICE_ENABLED=true` in `.env` for automatic voice activation on every start. Keep the default false for manual activation.

**Manual installation on any platform**

Voice starts disabled so installing the service leaves the microphone closed. On Debian or Ubuntu install the PortAudio runtime with `sudo apt install libportaudio2`. On macOS, install PortAudio with Homebrew if sounddevice cannot find it. Allow microphone access for the terminal or Python on systems that require it.

```bash
python -m pip install -r requirements-desktop.txt -r requirements-voice.txt
python -m jarvis models
python -m jarvis doctor
```

The explicit models command downloads [faster-whisper](https://github.com/SYSTRAN/faster-whisper) `tiny.en` and the [British English Piper voice](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_GB/northern_english_male/medium). Installers and weights require internet or an equivalent offline transfer. No weights are bundled. Review the voice and model licenses before redistribution.

For automatic wake detection at startup, set these values in `.env` and restart.

```dotenv
JARVIS_VOICE_ENABLED=true
JARVIS_WAKE_ENGINE=whisper
JARVIS_WAKE_PHRASE=Jarvis
```

Say **“Jarvis”**, pause for the chime, then speak a command. You can also say **“Jarvis, what is my battery level?”** in one utterance. In that case the chime follows end-of-speech detection. A new phrase such as `Night Watch` works after editing the setting and restarting. The default mode transcribes above-threshold speech locally and checks the beginning of the utterance. This costs more CPU than a trained detector and can miss speech while processing the previous utterance.

- `python -m jarvis voice listen` starts one manual turn. Wait for the chime.
- `python -m jarvis voice sleep` stops listening and interrupts playback. Wait for the `sleeping` event before resuming. A dispatched OS action can still finish.
- `python -m jarvis voice resume` returns to wake detection.
- `python -m jarvis events --audio` shows microphone, chime and speech frequency frames. Voice turns play spoken replies. Settings can also read typed replies while voice is armed.

If the noise floor triggers capture, increase `JARVIS_SPEECH_RMS` from 0.008. If short phrases are missed, lower it. The voice worker converts native device rates when direct mono capture or playback fails. Use the device indices from `doctor` to select another input or output. Restart after changing devices or settings.

### Optional trained wake detector

Install `requirements-wake.txt` in place of the voice manifest. It includes the voice dependencies. Set `JARVIS_WAKE_ENGINE=openwakeword` and `JARVIS_WAKE_PHRASE=Hey Jarvis`, then run `python -m jarvis models` again. The bundled selection in the downloader is the pretrained **Hey Jarvis** detector. Say it separately and wait for the chime. To use a custom trained detector, set `JARVIS_WAKE_MODEL` to its trusted local ONNX path and match the phrase label. Changing the label alone cannot retrain a detector. See [openWakeWord](https://github.com/dscripka/openWakeWord) for model licensing and training.

### Local-only operation

After provisioning, set `JARVIS_WEATHER_ENABLED=false` and run Ollama in [local-only mode](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features). The service restricts Ollama to loopback, requests offline Whisper loading and disables ONNX Runtime telemetry during inference setup. For strict network isolation, enforce egress restrictions at the OS level as well. Third-party native dependencies and applications launched by the assistant have their own network behavior.

## Terminal tools and safety

Use `python -m jarvis tools` for current schemas. The following table is for terminal users. The HUD slash commands are listed above. The table shows JSON arguments for `python -m jarvis tool NAME`. PowerShell can pipe a single-quoted JSON string to the command with a trailing `-` such as '{"city":"Karachi"}' piped into `python -m jarvis tool get_weather -`.

| Tool | Example input | Effect |
| --- | --- | --- |
| `get_telemetry` | `{}` | Read the latest hardware sample |
| `get_weather` | `{"city":"Karachi"}` | Return current conditions and five forecast days |
| `open_app` | `{"app":"vscode"}` | Request a desktop launch |
| `close_app` | `{"app":"spotify"}` | Create a 45-second one-use confirmation |
| `control_media` | `{"action":"next"}` | Send a playback command |
| `save_memory` | `{"text":"Review prototype","due_at":"2030-04-06T17:30:00+05:00"}` | Save a reminder with an explicit offset. Omit the time for a note |
| `recall_memory` | `{"query":"prototype","limit":5}` | Rank matching notes by shared words, then recency |

Weather uses [Open-Meteo](https://open-meteo.com/) and its geocoder. The city and resolved coordinates leave the computer during a lookup. The first city match is used. Check the country in the result. The cache lasts ten minutes. Set `JARVIS_CITY` to choose a default, or leave it blank and name a city in each request.

Approve a close with `python -m jarvis approve ID` or decline with `python -m jarvis reject ID`, replacing ID with the returned `approval_id`. Review the app first. On some platforms the close request reaches multiple windows. The assistant never force-kills a process. Desktop requests report dispatch, and applications can ignore them or prompt to save work.

| Platform | Browser and terminal selection | Controls |
| --- | --- | --- |
| Windows | Edge, Chrome or Firefox. Windows Terminal or Command Prompt | Win32 media commands and PowerShell CloseMainWindow. Store-only apps may lack a discoverable executable |
| macOS | Safari and Terminal | AppleScript controls Spotify when running, otherwise Music. Grant Automation permissions if prompted |
| Linux | Firefox, Chrome or Chromium. GNOME Terminal, Konsole or xterm | Install playerctl and wpctl or pactl. Graceful close uses wmctrl under X11 or compatible XWayland windows |

All platforms also support `vscode` and `spotify` when installed in a recognized location. The other IDs are `browser` and `terminal`. Media actions are `play`, `pause`, `play_pause`, `next`, `previous`, `volume_up` and `volume_down`. No command accepts a shell string, arbitrary path or URL. Set `JARVIS_DESKTOP_ENABLED=false` to disable all desktop actions. Wake detection cannot authenticate a person. Anyone audible to the microphone may trigger enabled actions.

### Memory, reminders and credentials

`python -m jarvis reminders` lists the oldest 50 due, unacknowledged reminders. The service emits each due item over the event stream and repeats outstanding reminders in reconnect snapshots. Acknowledge with `python -m jarvis ack ID`. Delete a memory or cancel a reminder with `python -m jarvis forget ID`. The scheduler runs while the server is open and recovers overdue items after a restart.

Normal note text is encrypted with Fernet before SQLite receives it. IDs and timestamps remain visible. The encryption key lives alongside the database in the private user directory. A process that can read both can decrypt notes. Keep backups of the database and its matching key together in protected storage. Stop the server before copying them. Shell history, terminal output and authenticated event clients may contain private information.

Use these interactive commands for credentials. The set command accepts hidden input and can replace an existing entry. The get command displays it locally.

```bash
python -m jarvis secret set "Wi-Fi password"
python -m jarvis secret get "Wi-Fi password"
```

An explicit request in the form “Remember my Wi-Fi password is …” is intercepted before Ollama and saved only to an available native OS credential store. Voice cannot replace existing entries or retrieve them. Recognition can change punctuation and case. Use the hidden prompt for exact values. Credential detection is heuristic. Keep secrets out of general chat and ordinary notes. If no compatible OS store is available, credential storage fails closed.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Setup cannot locate Python or Node | Reopen a terminal. Check `py -3.11 --version` or `py -3.12 --version`, `node -v` and `npm -v`. Use 64-bit Python and a recent Node 24 LTS |
| API port in use | Stop the earlier server on port 8765, or change `JARVIS_PORT` in `.env` and restart |
| Window reports that the engine stopped | Close the desktop and run `.\.venv\Scripts\python.exe -m jarvis serve` in PowerShell to see the underlying error. Stop it with Ctrl+C before restarting the desktop |
| Camera unavailable | Allow desktop apps to access the camera in Windows Privacy & security, close conferencing software, then try another camera index. On Windows a missing native DLL can require the Microsoft Visual C++ 2015–2022 x64 runtime |
| No microphone or output | Run `.\.venv\Scripts\python.exe -m jarvis doctor`. Install speech models first. Check audio permissions and set device indices in `.env` |
| “Connected” but AI chat fails | Start Ollama, run `ollama list` and check that `JARVIS_MODEL` exactly matches a local tool-capable model. Use Settings → Check |
| Screen is blank or slow | Update graphics drivers, close other GPU workloads and restart. A software canvas globe is used when WebGL 2 is unavailable |
| Restricted network | Install dependencies and models while online on the target machine. After provisioning, run without externally routed traffic using the local-only settings above |

## Source and validation

- `electron/main.cjs` and `electron/preload.cjs` implement desktop lifecycle, authentication, native window controls and the restricted IPC bridge.
- `hud/` contains the React screens, Web Audio feedback, Three.js globe, FFT ring and styling. `shared/protocol.ts` defines typed events. `dist/` contains the compiled interface, local fonts and coastline geometry.
- `jarvis/` contains the backend and capture worker. `tests/` contains the automated suite. Read [architecture and protocol](docs/architecture.md) for the data flow. See [third-party notices](docs/THIRD_PARTY_NOTICES.txt) for bundled assets.

The desktop scripts install all dependencies into the project. To modify and rebuild the HUD, run `npm run build`, then `npm start`. Use `npm run dev` to build and start in one command. The Vite output runs through Electron’s preload bridge. Opening index.html directly in a browser does not provide backend access.

For Windows tests, use PowerShell from this directory.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check jarvis tests
npm run typecheck
```

On Linux and macOS replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`. The suite uses isolated temporary data, mocked desktop controls and model replies, synthetic hand paths, simulated video frames and audio samples. For a manual device check, enable the camera, show a palm, pinch to drag and toggle the camera off. Check the microphone with a short harmless request before allowing voice automation.
