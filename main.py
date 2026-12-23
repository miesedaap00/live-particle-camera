
import cv2
import mediapipe as mp
import numpy as np
import time

CAMERA_INDEX = 0

WIDTH = 640
HEIGHT = 480

PARTICLE_COUNT = 2500

DISSOLVE_DURATION = 5.0
ASSEMBLE_DURATION = 4.0

WIND_SPEED = 110.0
WIND_VARIATION = 30.0

EDGE_SOFTNESS = 0.12

BACKGROUND_CAPTURE_FRAMES = 60

PARTICLE_BRIGHTNESS = 170

TURBULENCE_STRENGTH = 12.0

PARTICLE_LIFETIME = 3.5
PARTICLE_FADE_START = 0.45
PARTICLE_DRIFT_MULTIPLIER = 1.0

rng = np.random.default_rng()

cap = cv2.VideoCapture(
    CAMERA_INDEX,
    cv2.CAP_DSHOW
)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
cap.set(cv2.CAP_PROP_FPS, 30)

if not cap.isOpened():
    raise RuntimeError("Cannot open webcam.")

mp_selfie = mp.solutions.selfie_segmentation

mode = "normal"
progress = 0.0

background_plate = None
background_accumulator = None
background_capture_count = 0
capturing_background = False

origins = None
positions = None
velocities = None
thresholds = None
particle_sizes = None
particle_opacity = None
particle_active = None
particle_phase = None
particle_age = None
particle_activation_time = None

dissolve_field = None

last_time = time.perf_counter()

def smoothstep(edge0, edge1, value):

    t = np.clip(
        (value - edge0) / np.maximum(
            edge1 - edge0,
            0.00001
        ),
        0,
        1
    )

    return t * t * (3 - 2 * t)


def start_background_capture():

    global background_accumulator
    global background_capture_count
    global capturing_background

    background_accumulator = np.zeros(
        (HEIGHT, WIDTH, 3),
        dtype=np.float32
    )

    background_capture_count = 0
    capturing_background = True

    print("Background capture started.")
    print("Move away from the camera.")


def capture_background(frame):

    global background_plate
    global background_accumulator
    global background_capture_count
    global capturing_background

    background_accumulator += frame.astype(
        np.float32
    )

    background_capture_count += 1

    if background_capture_count >= BACKGROUND_CAPTURE_FRAMES:

        background_plate = (
            background_accumulator /
            BACKGROUND_CAPTURE_FRAMES
        ).astype(np.uint8)

        background_accumulator = None
        capturing_background = False

        print("Background captured successfully.")

def create_dissolve_field():

    coarse_noise = rng.random(
        (30, 40)
    ).astype(np.float32)

    fine_noise = rng.random(
        (120, 160)
    ).astype(np.float32)

    coarse = cv2.resize(
        coarse_noise,
        (WIDTH, HEIGHT),
        interpolation=cv2.INTER_CUBIC
    )

    fine = cv2.resize(
        fine_noise,
        (WIDTH, HEIGHT),
        interpolation=cv2.INTER_CUBIC
    )

    coarse = cv2.GaussianBlur(
        coarse,
        (0, 0),
        5
    )

    fine = cv2.GaussianBlur(
        fine,
        (0, 0),
        1.5
    )

    field = (
        coarse * 0.75 +
        fine * 0.25
    )

    field = cv2.normalize(
        field,
        None,
        0,
        1,
        cv2.NORM_MINMAX
    )

    return field.astype(np.float32)


def create_particles(mask):

    global origins
    global positions
    global velocities
    global thresholds
    global particle_sizes
    global particle_opacity
    global particle_active
    global particle_phase
    global particle_age
    global particle_activation_time
    global dissolve_field

    coordinates = np.argwhere(mask > 0.60)

    if len(coordinates) < 100:
        return False

    count = min(PARTICLE_COUNT, len(coordinates))

    selected = rng.choice(
        len(coordinates),
        size=count,
        replace=False
    )

    points = coordinates[selected]

    origins = points[:, [1, 0]].astype(np.float32)
    positions = origins.copy()

    dissolve_field = create_dissolve_field()

    thresholds = dissolve_field[
        points[:, 0],
        points[:, 1]
    ]

    angles = rng.normal(0, 0.40, count)

    speeds = rng.uniform(
        WIND_SPEED - WIND_VARIATION,
        WIND_SPEED + WIND_VARIATION,
        count
    )

    velocities = np.column_stack((
        np.cos(angles) * speeds,
        np.sin(angles) * speeds
    )).astype(np.float32)

    velocities[:, 1] -= rng.uniform(5, 35, count)

    particle_sizes = rng.choice(
        [1, 2, 3],
        count,
        p=[0.65, 0.30, 0.05]
    )

    particle_opacity = rng.uniform(
        0.45, 1.0, count
    ).astype(np.float32)

    particle_phase = rng.uniform(
        0, np.pi * 2, count
    ).astype(np.float32)

    particle_active = np.zeros(count, dtype=bool)

    particle_age = np.zeros(count, dtype=np.float32)

    particle_activation_time = np.full(
        count,
        -1.0,
        dtype=np.float32
    )

    return True


def render_particles(canvas, dt):

    global positions
    global particle_active
    global particle_age
    global particle_activation_time

    if positions is None:
        return

    current_time = time.perf_counter()

    if mode == "dissolving":

        newly_active = (
            (thresholds <= progress) &
            (~particle_active)
        )

        particle_active |= newly_active

        particle_activation_time[newly_active] = current_time


    elif mode == "assembling":

        factor = 1.0 - np.exp(-dt * 3.0)

        positions += (origins - positions) * factor

    active_indices = np.where(particle_active)[0]

    if len(active_indices) == 0:
        return

    if mode in ("dissolving", "dissolved"):

        particle_age[active_indices] = (
            current_time -
            particle_activation_time[active_indices]
        )

        expired = (
            particle_age[active_indices] >= PARTICLE_LIFETIME
        )

        particle_active[
            active_indices[expired]
        ] = False

        active_indices = active_indices[~expired]

        if len(active_indices) == 0:
            return

        positions[active_indices] += (
            velocities[active_indices]
            * dt
            * PARTICLE_DRIFT_MULTIPLIER
        )

        phase = (
            particle_phase[active_indices]
            + current_time * 2.0
        )

        turbulence = np.column_stack((
            np.sin(phase) * TURBULENCE_STRENGTH,
            np.cos(phase * 0.7) * TURBULENCE_STRENGTH * 0.65
        )).astype(np.float32)

        positions[active_indices] += turbulence * dt


    points = positions[active_indices]

    x = np.rint(points[:, 0]).astype(np.int32)
    y = np.rint(points[:, 1]).astype(np.int32)

    valid = (
        (x >= 0) &
        (x < WIDTH) &
        (y >= 0) &
        (y < HEIGHT)
    )

    if not np.any(valid):
        return

    x = x[valid]
    y = y[valid]

    valid_indices = active_indices[valid]

    opacity = particle_opacity[valid_indices].copy()
    sizes = particle_sizes[valid_indices]


    if mode in ("dissolving", "dissolved"):

        age = particle_age[valid_indices]

        life_progress = np.clip(
            age / PARTICLE_LIFETIME,
            0,
            1
        )

        fade = 1.0 - smoothstep(
            PARTICLE_FADE_START,
            1.0,
            life_progress
        )

        opacity *= fade


    dust = np.zeros(
        (HEIGHT, WIDTH),
        dtype=np.float32
    )

    np.add.at(
        dust,
        (y, x),
        opacity * sizes
    )

    dust = cv2.GaussianBlur(
        dust,
        (3, 3),
        0.65
    )

    dust = np.clip(
        dust,
        0,
        1
    )

    brightness = (
        dust[:, :, None] *
        PARTICLE_BRIGHTNESS
    )

    canvas[:] = np.clip(
        canvas.astype(np.float32) + brightness,
        0,
        255
    ).astype(np.uint8)

    if mode == "dissolved" and not np.any(particle_active):

        reset_particles()

        print("All particles disappeared.")



def reset_particles():

    global origins
    global positions
    global velocities
    global thresholds
    global particle_sizes
    global particle_opacity
    global particle_active
    global particle_phase
    global dissolve_field
    global particle_age
    global particle_activation_time

    origins = None
    positions = None
    velocities = None
    thresholds = None
    particle_sizes = None
    particle_opacity = None
    particle_active = None
    particle_phase = None
    dissolve_field = None
    particle_age = None
    particle_activation_time = None


print("")
print("FINE CINEMATIC DUST V3")
print("--------------------------------")
print("B     = Capture Background")
print("SPACE = Dissolve")
print("R     = Reassemble")
print("Q     = Quit")
print("--------------------------------")

with mp_selfie.SelfieSegmentation(
    model_selection=0
) as segmenter:

    while True:

        now = time.perf_counter()

        dt = min(
            now - last_time,
            0.05
        )

        last_time = now

        success, frame = cap.read()

        if not success:
            break

        frame = cv2.resize(
            frame,
            (WIDTH, HEIGHT)
        )

        frame = cv2.flip(
            frame,
            1
        )

        if capturing_background:

            capture_background(frame)

            preview = frame.copy()

            cv2.putText(
                preview,
                "CAPTURING BACKGROUND",
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 255),
                2
            )

            cv2.putText(
                preview,
                f"{background_capture_count}/{BACKGROUND_CAPTURE_FRAMES}",
                (20, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            cv2.imshow(
                "Fine Cinematic Dust",
                preview
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            continue


        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        result = segmenter.process(rgb)

        live_mask = result.segmentation_mask

        live_mask = cv2.GaussianBlur(
            live_mask,
            (9, 9),
            2
        )

        live_mask = np.clip(
            live_mask,
            0,
            1
        )


        if mode == "dissolving":

            progress = min(
                1.0,
                progress + dt / DISSOLVE_DURATION
            )

            if progress >= 1.0:

                mode = "dissolved"

                print("Dissolve completed.")

        elif mode == "assembling":

            progress = max(
                0.0,
                progress - dt / ASSEMBLE_DURATION
            )

            if progress <= 0.0:

                mode = "normal"

                reset_particles()

                print("Reassemble completed.")



        if mode == "normal":

            output = frame.copy()

        else:

            dissolve_amount = smoothstep(
                dissolve_field - EDGE_SOFTNESS,
                dissolve_field + EDGE_SOFTNESS,
                progress
            )

            alpha = live_mask * (
                1.0 - dissolve_amount
            )

            output = (
                frame.astype(np.float32)
                * alpha[:, :, None]
                +
                background_plate.astype(np.float32)
                * (1.0 - alpha[:, :, None])
            ).astype(np.uint8)



        if mode != "normal":

            render_particles(
                output,
                dt
            )


        cv2.imshow(
            "Fine Cinematic Dust",
            output
        )

        key = cv2.waitKey(1) & 0xFF


        if key == ord("b") and mode == "normal":

            start_background_capture()

        elif key == ord(" ") and mode == "normal":

            if background_plate is None:

                print("Capture background first. Press B.")

            elif create_particles(live_mask):

                progress = 0.0
                mode = "dissolving"

                print("Disintegration started.")

            else:

                print("No person detected.")

        elif key == ord("r") and mode in (
            "dissolving",
            "dissolved"
        ):

            mode = "assembling"

            print("Reassembling started.")

        elif key == ord("q"):

            break

cap.release()
cv2.destroyAllWindows()

print("Camera stopped.")
