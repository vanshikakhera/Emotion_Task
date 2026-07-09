import random 
import os
import csv
from datetime import datetime
from psychopy import visual, event, core, sound

# =====================================================
# SETTINGS
# =====================================================

BASE = os.path.dirname(os.path.abspath(__file__))

AUDIO_FOLDER = os.path.join(BASE, "german sentences")
IMAGE_FOLDER = os.path.join(BASE, "IMAGES")

FULLSCREEN = False

# =====================================================
# LOAD AUDIO FILES
# =====================================================

audio_files = sorted(
    [
        f for f in os.listdir(AUDIO_FOLDER)
        if f.lower().endswith(".wav")
    ]
)

random.shuffle(audio_files)

if len(audio_files) == 0:
    raise Exception("No WAV files found inside 'german sentences'.")

# =====================================================
# CREATE RESULTS FILE
# =====================================================

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

RESULTS_FILE = os.path.join(
    BASE,
    f"results_{timestamp}.csv"
)

results = []

# =====================================================
# WINDOW
# =====================================================

win = visual.Window(
    size=(1400,800),
    fullscr=FULLSCREEN,
    color="white",
    units="height"
)

# =====================================================
# IMAGES
# =====================================================

happyImg = visual.ImageStim(
    win,
    image=os.path.join(IMAGE_FOLDER,"happy.png"),
    pos=(-0.50,0),
    size=(0.42,0.42)
)

sadImg = visual.ImageStim(
    win,
    image=os.path.join(IMAGE_FOLDER,"sad.png"),
    pos=(0,0),
    size=(0.42,0.42)
)

angryImg = visual.ImageStim(
    win,
    image=os.path.join(IMAGE_FOLDER,"angry.png"),
    pos=(0.50,0),
    size=(0.38,0.38)
)

# =====================================================
# END SCREEN
# =====================================================

finishedText = visual.TextStim(
    win,
    text="Experiment Complete\n\nPress ESC",
    color="black",
    height=0.05
)
# =====================================================
# FIXATION CROSS
# =====================================================

fixation = visual.TextStim(
    win,
    text="+",
    color="black",
    height=0.08
)

# =====================================================
# VARIABLES
# =====================================================

mouse = event.Mouse()

rtClock = core.Clock()

current_trial = 0

current_sound = sound.Sound(
    os.path.join(
        AUDIO_FOLDER,
        audio_files[current_trial]
    )
)

selected = None

audio_playing = False

response_given = False

waiting_for_next_trial = False

trial_start_time = ""

# =====================================================
# HELPER FUNCTIONS
# =====================================================

def correct_answer(filename):

    filename = filename.lower()

    if "gl" in filename:
        return "Happy"

    elif "traurig" in filename:
        return "Sad"

    elif "w" in filename and "tend" in filename:
        return "Angry"

    else:
        return "Unknown"


def save_results():

    with open(RESULTS_FILE,"w",newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            "Trial",
            "Audio",
            "Response",
            "Accuracy",
            "Reaction Time (s)"
        ])

        writer.writerows(results)

# =====================================================
# START CURRENT TRIAL
# =====================================================

def start_trial():

    global current_sound
    global audio_playing
    global response_given
    global waiting_for_next_trial
    global selected
    global trial_start_time

    selected = None

    response_given = False

    waiting_for_next_trial = False

    current_sound = sound.Sound(
        os.path.join(
            AUDIO_FOLDER,
            audio_files[current_trial]
        )
    )

    trial_start_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    current_sound.play()

    rtClock.reset()

    audio_playing = True


# =====================================================
# GO TO NEXT TRIAL
# =====================================================

def next_trial():

    global current_trial

    current_trial += 1

    if current_trial >= len(audio_files):

        save_results()

        while True:

            finishedText.draw()

            win.flip()

            if "escape" in event.getKeys():

                win.close()

                core.quit()
                
    start_trial()
# =====================================================
# MAIN LOOP
# =====================================================

while True:

    happyImg.draw()
    sadImg.draw()
    angryImg.draw()

    if selected is not None and audio_playing:
        selected.draw()


    win.flip()

    keys = event.getKeys()

    # -------------------------
    # ESC
    # -------------------------

    if "escape" in keys:

        save_results()

        break

    # -------------------------
    # SPACE
    # -------------------------

    if "space" in keys:

        if not audio_playing and not waiting_for_next_trial:

            start_trial()

        elif waiting_for_next_trial:

            next_trial()

    # -------------------------
    # REPLAY
    # -------------------------

    if "r" in keys and audio_playing:

        current_sound.stop()

        current_sound.play()

        rtClock.reset()
    # -------------------------
    # MOUSE RESPONSES
    # -------------------------

    if audio_playing and not response_given:

        response = None
        clickedStim = None

        if mouse.isPressedIn(happyImg):
            response = "Happy"
            clickedStim = happyImg

        elif mouse.isPressedIn(sadImg):
            response = "Sad"
            clickedStim = sadImg

        elif mouse.isPressedIn(angryImg):
            response = "Angry"
            clickedStim = angryImg

        if response is not None:

            rt = round(rtClock.getTime(), 3)

            correct = (
                response ==
                correct_answer(audio_files[current_trial])
            )

            print("\n-----------------------------")
            print(f"Trial: {current_trial + 1}")
            print(f"Audio: {audio_files[current_trial]}")
            print(f"Correct Answer: {correct_answer(audio_files[current_trial])}")
            print(f"Participant Response: {response}")
            print(f"Correct: {correct}")
            print(f"Reaction Time: {rt}")
            print("-----------------------------")

            results.append([
                current_trial + 1,
                audio_files[current_trial],
                response,
                1 if correct else 0,
                rt
            ])

            selected = visual.Circle(
                win,
                radius=0.19,
                pos=clickedStim.pos,
                lineColor="green",
                lineWidth=6,
                fillColor=None
            )

            # Show the green circle
            happyImg.draw()
            sadImg.draw()
            angryImg.draw()
            selected.draw()
            win.flip()
            core.wait(0.3)

            # Then show fixation cross
            fixation.draw()
            win.flip()
            core.wait(0.5)
            response_given = True
            waiting_for_next_trial = True
            audio_playing = False
