## ☕ Buy me a coffee

If you like the project and want to support it, you can buy me a coffee via [PayPal](https://paypal.me/nicovic17) or [Revolut](https://revolut.me/nicoauriemma).

# Webcam Memes

When you start `run3.py`, choose one of the three modes with the mouse or with
the `1`, `2`, `3` keys:

| Selection | What it does |
|---|---|
| **Meme Webcam** | The existing Meme Pose Tracker: same gestures, memes, boxes and indicators. |
| **Gojo Webcam** | Unlimited Void: an animated cosmic environment around the person, with audio. |
| **Sukuna Webcam** | Malevolent Shrine: a shrine behind the person, animated skulls in front of the torso, and audio. |

The two domains are standalone copies of the effects developed in `disappear/local_app`.
The modules, models and assets they need are inside **webcam_memes**: you do not
need access to the other project to run them. The menu appears before the webcam
is opened. `Q` or `ESC` in the menu cancels the start.

`run3.py` is a Python prototype that recognizes some hand poses through the webcam and automatically overlays a meme on the user's face. The result is shown in a local window and published at the same time as an **OBS virtual camera**, so it can be used in applications such as Microsoft Teams, Zoom, Discord or Google Meet.

It uses MediaPipe to detect the face and hands, OpenCV to capture and compose the frames, and `pyvirtualcam` to send the video to the virtual camera.

## Features

- real-time detection of one face and up to two hands;
- recognition of eight poses through the MediaPipe landmarks in Meme mode;
- the matching meme is overlaid directly on the face;
- animated boxes around the detected hands;
- temporal smoothing to limit accidental triggers and flicker;
- detection confidence indicator;
- local preview at `960 × 540` and 30 FPS;
- the same result published to OBS Virtual Camera;
- fully local processing, with no frames sent to external servers.

## Recognized poses

| Pose | Required gesture | Image shown |
|---|---|---|
| Two hands on the face | Two open, vertical hands close together in front of the face | `memes/image.png` |
| Listening | One open hand next to an ear | `memes/hearing.png` |
| Hands behind the head | Two hands apart on either side of the head | `memes/memeomg.png` |
| Prayer | Two hands pressed or interlaced together | `memes/sad.png` |
| Pointing at yourself | One hand below the face with the index finger pointing at the chest | `memes/me.png` |
| Timeout | Two open hands held perpendicular, forming a T | `memes/stop.png` |
| Calm | One open hand in front of the chest, with four fingers extended and fairly close together | `memes/calma.jpg` |
| Thumbs up | A closed hand with the thumb pointing up | `memes/memeok.jpg` |

The poses have different priorities to reduce overlap between similar gestures. A pose normally has to be recognized for at least five consecutive frames before it triggers; the "Prayer" pose needs two frames. The meme is removed after eight frames without a valid pose.

## Requirements

- Windows 10 or Windows 11;
- Python 3 compatible with MediaPipe;
- a working webcam;
- OBS Studio with the **OBS Virtual Camera** component installed;
- the MediaPipe models `face_landmarker.task` and `hand_landmarker.task`;
- the images in the `memes/` folder;
- for the domains, the model `models/selfie_segmenter_landscape.tflite` and the
  audio/image assets in the `assets/` folder;
- `pygame` for audio; alternatively the program supports `ffplay` on the PATH;
- `Pillow` to prepare the animated notifications of the Gojo domain (included in `requirements.txt`).

## Installation

Open PowerShell in the project folder and install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

If `python` is not recognized, install Python and enable the option to add it to the `PATH` during installation.

Also install OBS Studio. The virtual camera must be available on the system, but it must not already be in use by OBS or by another instance of the program when you start `run3.py`.

## File structure

The folder must contain at least these files:

```text
webcam_memes/
├── run3.py
├── face_landmarker.task
├── hand_landmarker.task
└── memes/
    ├── image.png
    ├── hearing.png
    ├── memeomg.png
    ├── sad.png
    ├── me.png
    ├── stop.png
    └── calma.jpg
```

Paths are computed relative to the location of `run3.py`, so the program can also be started from a different working directory.

The following are also included for the domains:

```text
webcam_domains.py
gojo_effect.py
gojo_comic.py
gojo_notifications.py
sukuna_effect.py
sukuna_skulls.py
vanish_sound.py
requirements.txt
models/selfie_segmenter_landscape.tflite
assets/gojo_domain.MP3
assets/unlimitedvoidcomic.png
assets/malevolent_shrine.png
assets/melevolent_shrine.MP3
```

The existing hand model `hand_landmarker.task` is shared between
the three modes. Gojo generates the cosmos procedurally; Sukuna uses the
transparent shrine PNG and draws the skulls in code. The Sukuna audio file keeps
the name it was supplied with, `melevolent_shrine.MP3`; `malevolent_shrine.mp3` is also supported.

## Starting the program

From the project folder, run:

```powershell
python run3.py
```

The program:

1. shows the **Meme Webcam / Gojo Webcam / Sukuna Webcam** menu;
2. loads the models and assets for the chosen mode only;
3. tries to open the webcam with DirectShow, Media Foundation and finally the automatic backend;
4. starts OBS Virtual Camera at `960 × 540` and up to 30 FPS;
5. shows the preview: **Meme Pose Tracker**, **Gojo Webcam** or **Sukuna Webcam**.

Press `Q` or `Esc` to quit the program.

In all three modes, the **Flip: ON/OFF** button is at the bottom center of the
preview. Click it, or press `M`, to flip the webcam horizontally.
Flip is on by default, as in the previous versions.
The choice also applies to OBS Virtual Camera; the button only appears
in the local preview. Comic panels, captions and effect assets stay readable.

### Gojo Webcam

Show one hand to the webcam with **index and middle fingers raised in a V**, ring
and pinky fingers folded, even loosely. The thumb can be wherever is most comfortable.
Hold the sign for about **0.4 seconds**: you do not need to cross
your fingers, but the crossed gesture still works. Detection
accepts either hand and a slight bend of the fingers. Brief tracking
drops of up to 0.35 seconds do not immediately reset the confirmation time.

The domain opens gradually over about 3.8 seconds: stars, nebulae and an animated
black hole replace the room, while your image keeps
moving. `gojo_domain.MP3` plays once on activation.

During the entrance you travel through a tunnel of notifications inspired by Microsoft
Teams: purple cards with avatars, different senders and messages, which arrive
from the center and grow larger as they pass to the sides. While the domain is open, a new
notification drifts across the background about every 2 seconds, with motion and fading.
The notifications stay behind the person and close together with the domain.
They are made-up messages, drawn locally: they do not read real notifications
and do not require a Teams account. The texts can be customized in
`MESSAGES` inside `gojo_notifications.py`. The cards are prepared
once when the mode starts, without redrawing the texts on every frame.

When the domain opens, `assets/unlimitedvoidcomic.png` also appears: the transparent
"Unlimited Void!" comic panel. It stays for about 3.2 seconds, fading in and out
gradually. It stays in the right half of the screen, next to the head:
face detection updates its position with smoothed movement.
It appears both with the gesture and with `V`, and also on the virtual
camera. Each new opening shows it again; `R` and `SPACE` remove it.

### Sukuna Webcam

Bring both hands together in front of your chest with at least two fingers pointing
up on each hand (for example index and middle), or use a prayer pose.
They can stay slightly apart: you do not need to join the fingertips or arrange
the thumbs. Hold the sign for about **0.45 seconds**. Hints to help you position
your hands appear automatically in the terminal.

Over about 4.6 seconds the shrine appears **behind** you, with dark water,
reflections, fog and moving ash. At the bottom, **in front of** the torso,
15 horned comic-style skulls gradually emerge, with animated
jaws. The domain audio plays once on activation.

Sukuna also includes the Teams-style notification tunnel during the entrance:
the cards come closer, grow larger and pass to the sides. While the domain is open,
messages periodically cross the background with fades, behind the
person and the foreground skulls. It shares graphics, texts and optimizations
from `gojo_notifications.py` with Gojo; they are made-up notifications, with no access
to real messages or Teams accounts. `R` and `SPACE` remove them together with the domain.

### Domain controls

| Key | Action |
|---|---|
| `V` | Tests the opening without the gesture. |
| `R` | Closes the domain; during the entrance it cancels it. |
| `SPACE` | Immediately resets the effect and the gesture recognition. |
| `F` | Toggles fullscreen. |
| `M` | Toggles flip, like the button in the preview. |
| `Q` / `ESC` | Closes the program and releases the webcam and audio. |

Release the gesture before triggering it again. You do not need to capture an empty
background. `R`, `SPACE` and quitting stop the audio; repeating the gesture
or pressing `V` while the domain is already active does not overlap further playback.
The domains show a clean video, with instructions in the terminal; the original boxes and
indicators remain in Meme Webcam mode only.
To choose a different mode, close and restart `run3.py`.

## Using it in video calls

After starting `run3.py`, open your video-call application and select **OBS Virtual Camera** as the video source.

Start `run3.py` first, and then the application that should receive the video. Do not start the Virtual Camera from the OBS interface at the same time, because only one program at a time can control the virtual device.

## Customizing the images

You can replace a meme by keeping the file name, extension and location unchanged. To use different names, edit the constants at the top of `run3.py`:

```python
MEME_PATH = BASE_DIR / "memes" / "image.png"
HEARING_MEME_PATH = BASE_DIR / "memes" / "hearing.png"
MEMEOMG_PATH = BASE_DIR / "memes" / "memeomg.png"
SAD_MEME_PATH = BASE_DIR / "memes" / "sad.png"
ME_MEME_PATH = BASE_DIR / "memes" / "me.png"
STOP_MEME_PATH = BASE_DIR / "memes" / "stop.png"
CALMA_MEME_PATH = BASE_DIR / "memes" / "calma.jpg"
```

Sharp images with proportions suited to a face are recommended. The program resizes them while keeping their proportions and crops them when necessary so they do not leave the frame.

## Video settings

The main settings are defined at the top of `run3.py`:

```python
CAMERA_WIDTH = 960
CAMERA_HEIGHT = 540
CAPTURE_WIDTH = 1280
CAPTURE_HEIGHT = 720
VIRTUAL_CAMERA_FPS = 30
```

- `CAPTURE_WIDTH` and `CAPTURE_HEIGHT` set the resolution requested from the physical webcam;
- `CAMERA_WIDTH` and `CAMERA_HEIGHT` define the preview and the virtual camera;
- `VIRTUAL_CAMERA_FPS` sets the frame rate of the virtual camera.

Lowering the resolution or FPS can improve performance on less powerful computers. If you change the virtual camera resolution, make sure it is supported by the applications you want to use it in.

### Smoothness and video delay

Capture runs on a dedicated thread and keeps only the most recent frame:
if an effect takes longer, the backlog of frames is dropped.
Hand, face and segmentation analysis also runs on a separate worker:
the video uses the latest available result and keeps flowing while
MediaPipe processes the next frame. The wait for the FPS limit takes
the whole loop into account, including the wait for the webcam.
The preview and OBS keep the configured resolution (`960 x 540` by default).
Face and hand analysis uses a lighter copy, at most 640 pixels wide.

The webcam is configured by requesting MJPEG **after** the resolution and FPS:
some drivers fall back to YUY2 if the format is set first. At startup
the terminal shows the format actually negotiated; during use, a `[VIDEO]` line
appears every three seconds with the actual FPS and the analysis time.

Gojo's cosmic background is computed at a reduced internal resolution;
the person and the comic panel stay at the video resolution. Sukuna's skulls
use precomputed sprites and masks with native OpenCV compositing. While a domain
is already open, hand recognition runs less often,
while the activation gestures keep the previous frequency.

These optimizations reduce the load and prevent delay from building up;
the actual FPS still depends on the webcam, the computer and the programs that are open.
The value 30 is the output limit, not a guarantee that the sensor produces
30 new frames per second. The local test of November 2, 2026 on the
GENERAL WEBCAM measured about 5 FPS in YUY2 at 1280x720 and about
16 FPS in MJPEG; the loop with effects active kept about 16 FPS.
To apply an update, close and restart `run3.py`.

## Troubleshooting

### The webcam does not open

- close Teams, Zoom, browsers and other programs that might be using the physical webcam;
- check in **Windows Settings > Privacy & security > Camera** that desktop applications have permission to access it;
- try unplugging and reconnecting the webcam;
- check that the webcam works in the Windows Camera app.

### OBS Virtual Camera does not start

- check that OBS Studio and the Virtual Camera component are installed;
- stop the Virtual Camera from the OBS interface, if it is already active;
- close any other instances of `run3.py`;
- restart OBS or Windows if the virtual device stays busy.

### A model or an image is not found

Check that `face_landmarker.task`, `hand_landmarker.task` and all the files in the `memes/` folder have exactly the names listed. The program stops at startup if a required resource cannot be read.

### Poses are recognized poorly

- use a well-lit environment;
- keep your face and hands fully within the frame;
- avoid letting your hands blend into the background;
- place the webcam facing you;
- perform the gesture clearly and hold it for a moment;
- avoid very fast movements or overlapping hands, except for gestures that require it.

### The video is slow or choppy

- close applications that use a lot of CPU or GPU;
- reduce `CAPTURE_WIDTH`, `CAPTURE_HEIGHT`, `CAMERA_WIDTH` and `CAMERA_HEIGHT`;
- try a different webcam or USB port;
- update the webcam drivers.

## Privacy

Webcam frames are processed locally. `run3.py` does not save recordings and does not send images or landmarks to online services. The processed video is made available locally through OBS Virtual Camera to the applications chosen by the user.

Video-call applications may apply their own terms and privacy policies to the stream received from the virtual camera.

## Limitations

- Recognition is based on geometric rules and can produce false positives or false negatives.
- The thresholds may need adjusting depending on the webcam, distance, lighting and the user's characteristics.
- The program detects only one face and at most two hands.
- A temporary absence of the face is tolerated for about 1.2 seconds.
- The project is an experimental prototype and is not intended for medical, biometric, surveillance or security uses.

## Supporting the project

If the project is useful to you and you want to support its development, you can buy me a coffee via [PayPal](https://paypal.me/nicovic17) or [Revolut](https://revolut.me/nicoauriemma).
