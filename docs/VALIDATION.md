# Jarvis Desktop 2.0 validation

The initial 1.2 suite passed 79 tests. The upgraded suite passed 105 tests on Linux with Python 3.12, including direct dispatch, reply modes, credential filtering, reminder persistence, disabled actions, URL encoding and voice-origin turns. The one warning came from FastAPI's test client dependency. No live AI server or private user database was used. The TypeScript check, production Vite build and Ruff checks passed.

The built UI was exercised in headless Chromium at 1440 × 860 and 1024 × 650 using a test bridge to the Python host's real private command pipe and authenticated event feed. The test created a focus preset and custom reminder, switched to Sprint, selected a calculator example through Ctrl+K, checked the result and deleted a reminder. The screenshots show this test session. The test used the lightweight globe. A separate software WebGL run timed out taking a screenshot, so the build now requests a fallback when the graphics driver reports a major performance caveat.

## Direct response benchmark

The in-process FastAPI test client made 100 sequential POST requests to the authenticated chat route with the network transport blocked. All returned the direct route. The four prompts repeated 25 times each were “What time is it?”, “What day is it?”, “What is 18% of 450?” and “Convert 32 F to C”. The median round trip was 4.6 ms and the 95th percentile was 30.9 ms on the test host. These measurements include test client overhead. The on-screen badge measures only the engine. Hardware, system load, speech processing and AI inference can change perceived latency.

## Before distributing to Windows users

1. On a Windows test account, extract the ZIP into a fresh folder. Follow START-HERE.txt and run Check-JARVIS.cmd. Do not put secrets or data files in the app folder.
2. With Ollama stopped, check the displayed clock and ask the time. Compare the result with the Windows clock. Try the four direct prompts above.
3. Set a one-minute reminder. Close the app, wait and reopen it. Acknowledge the overdue reminder. Verify a previous note still appears in Memory.
4. Test a voice turn, speaker playback, hand gestures, an installed app and the default browser. Verify disabled desktop actions and close confirmations.
5. Start Ollama with the chosen model and try Auto, Sprint and Depth. Check streaming, Stop and follow-up questions. Verify real model latency on the slowest target laptop.
6. Compare the default and low power globe, then check that exiting the app releases the camera and microphone.

Native Windows installation, hardware graphics, camera, microphone, speakers, installed desktop apps and live Ollama generation still need this device check. Browser launches and weather lookups used substitutes in automated tests.
