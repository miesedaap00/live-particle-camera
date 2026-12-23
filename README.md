# Fine Cinematic Dust – Live Particle Camera

A real-time webcam visual effect that transforms a person's body into cinematic floating particles using Python, OpenCV, and MediaPipe.

The project uses AI-powered selfie segmentation to detect the person in front of the camera, then applies a particle disintegration and reassembly effect.

## Preview

**Fine Cinematic Dust** creates a visual effect where:

- A person is separated from the camera background.
- The person's body gradually disintegrates into particles.
- Particles drift away with wind-like movement and organic turbulence.
- Particles gradually fade out and disappear.
- The person can be reconstructed using the reassemble effect.

## Features

- Real-time webcam processing.
- AI-powered person segmentation using MediaPipe.
- Background capture and replacement.
- Cinematic particle disintegration.
- Smooth particle movement and turbulence.
- Particle lifetime and fade-out animation.
- Particle reassembly effect.
- Adjustable particle and animation parameters.

## Requirements

Before installing the project, make sure you have:

- Windows 10 or Windows 11.
- Python 3.11.
- A webcam or USB camera.
- At least 8 GB RAM recommended.
- A working camera connection.

A dedicated GPU is not required, but hardware performance may affect the frame rate.

## Installation Guide

### 1. Clone the Repository

Open PowerShell or Command Prompt and run:

```bash
git clone https://github.com/miesedaap00/live-particle-camera.git
```

Navigate to the project directory:

```bash
cd live-particle-camera
```

### 2. Create a Virtual Environment

Create a Python virtual environment:

```bash
python -m venv venv
```

Activate the environment:

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
venv\Scripts\activate.bat
```

### 3. Install Dependencies

Install all required Python packages:

```bash
pip install -r requirements.txt
```

The project uses:

- OpenCV – Camera input and image processing.
- MediaPipe – Real-time person segmentation.
- NumPy – Particle calculations and image processing.

### 4. Run the Program

Start the application:

```bash
python main.py
```

The webcam window should appear.

## How to Use

### Step 1 – Capture the Background

1. Run the program.
2. Make sure the camera is positioned correctly.
3. Move completely out of the camera frame.
4. Press **B** to capture the background.
5. Wait until the background capture is completed.

**Important:** Keep the camera still and avoid changing the lighting during background capture.

### Step 2 – Start the Particle Effect

1. Return to the camera frame.
2. Wait until MediaPipe detects your body.
3. Press **SPACE**.
4. Your body will gradually disintegrate into floating particles.

### Step 3 – Reassemble the Particles

Press **R** to reconstruct the person from the particle effect.

### Keyboard Controls

| Key | Function |
|---|---|
| B | Capture background |
| SPACE | Start dissolve effect |
| R | Reassemble particles |
| Q | Quit application |

## Configuration

You can customize the visual effect by modifying the configuration variables at the beginning of `main.py`.

| Parameter | Description |
|---|---|
| CAMERA_INDEX | Select the webcam device |
| WIDTH | Camera output width |
| HEIGHT | Camera output height |
| PARTICLE_COUNT | Number of particles |
| DISSOLVE_DURATION | Duration of the dissolve animation |
| ASSEMBLE_DURATION | Duration of the reassemble animation |
| WIND_SPEED | Particle movement speed |
| WIND_VARIATION | Variation in particle movement |
| EDGE_SOFTNESS | Smoothness of the dissolve transition |
| PARTICLE_BRIGHTNESS | Particle brightness |
| TURBULENCE_STRENGTH | Organic particle movement intensity |
| PARTICLE_LIFETIME | How long particles remain visible |
| PARTICLE_FADE_START | When particles start fading out |

### Example Configuration

```python
CAMERA_INDEX = 0

WIDTH = 640
HEIGHT = 480

PARTICLE_COUNT = 2500

DISSOLVE_DURATION = 5.0
ASSEMBLE_DURATION = 4.0

WIND_SPEED = 110.0
WIND_VARIATION = 30.0

EDGE_SOFTNESS = 0.12

PARTICLE_BRIGHTNESS = 170

TURBULENCE_STRENGTH = 12.0

PARTICLE_LIFETIME = 3.5
PARTICLE_FADE_START = 0.45
PARTICLE_DRIFT_MULTIPLIER = 1.0
```

## Troubleshooting

### 1. Camera Not Detected

If the webcam does not open, try changing:

```python
CAMERA_INDEX = 0
```

Try another index:

```python
CAMERA_INDEX = 1
```

The correct camera index depends on your connected devices.

### 2. Low FPS or Lag

If the application runs slowly:

- Reduce `PARTICLE_COUNT` to 1200–1800.
- Keep the resolution at 640 × 480.
- Close unnecessary applications.
- Make sure the webcam is not being used by another application.

### 3. Background Capture Is Incorrect

If the background contains your body:

- Press B again.
- Move completely out of the camera frame.
- Keep the camera stationary.
- Ensure the lighting remains consistent.

### 4. MediaPipe Installation Issues

Make sure you are using Python 3.11 and install the specified dependencies:

```bash
pip install mediapipe==0.10.21
```

## Project Limitations

- The captured background is a static image. Changes in the actual background after capture will not be reflected.
- Segmentation accuracy depends on lighting, camera quality, and body visibility.
- Performance depends on the computer's CPU, GPU, and memory.
- The current implementation is a standalone Python application and does not yet provide a native OBS or vMix plugin.

## Technologies

- Python
- OpenCV
- MediaPipe
- NumPy

## Contributing

Contributions, suggestions, and improvements are welcome!

If you find a bug or have an idea for a new feature, feel free to open an issue or submit a pull request.

## License

This project is open source. See the `LICENSE` file for licensing information.

---

**Developed as an experimental real-time particle disintegration camera project.**

If you find this project interesting, consider giving the repository a ⭐ on GitHub!
