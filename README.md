# J.A.R.V.I.S. SolidWorks Bridge

Windows Python prototype for SolidWorks control using hand gestures and offline English voice commands.

## Current controls

- **V**: push-to-talk. Records one four-second English utterance.
- **L**: lock/unlock command execution.
- **Enter**: execute the pending CAD command.
- **C**: clear the pending command.
- **Esc**: exit.

## Gesture commands

- Open palm: hold for one second to toggle lock.
- Fist: queue rectangle + extrude.
- Pinch: queue circle.
- Index point: queue cut.
- Two fingers: recognized as TWO_FINGERS; view navigation is not wired yet.

Gesture labels pass through a 7-frame temporal stabilizer requiring 5 matching frames. Classification uses joint angles and normalized pinch distance rather than only screen-space Y comparisons. Thresholds still need validation with recorded samples from the intended camera and users.

## Voice commands

- Unlock / Lock
- Create a circle
- Draw a rectangle
- Cut
- Clear pending command
- Execute

Speech recognition uses Faster-Whisper base.en on CPU with int8 quantization. The model is downloaded once on first use and cached locally; inference after that is offline. Audio capture and recognition run in a background worker so the webcam loop remains responsive. TTS feedback uses the local Windows voice via pyttsx3.

Voice commands that create CAD geometry only queue an action. The user must press Enter or say Execute while unlocked. This confirmation gate is intentional.

## Setup

Requires Windows, Python, a working microphone/webcam, and SolidWorks for live CAD execution.

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

Keep hand_landmarker.task in the repository root. Open a SolidWorks Part document before launching for live CAD operations. Without an active SolidWorks instance, the application starts in simulation mode.

## Tests

```powershell
python -m unittest discover -s tests -v
```

## Known limitations

- The fixed-size rectangle/circle and existing Cut behavior are inherited from the prototype.
- TWO_FINGERS is detected but does not yet control pan/rotate/zoom.
- Cursor mapping and gesture calibration UI are not implemented yet.
- No accuracy percentage is claimed: collect a labelled dataset and evaluate precision, recall, confusion matrix, false activations/minute, and latency before setting a target.
- SolidWorks COM behavior and microphone drivers must be tested on the target Windows machine.
