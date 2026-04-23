from inputs import get_gamepad
from enum import Enum
import os
import math
from evdev import UInput, ecodes as e
import time


class Sector(Enum):
    TOP = "top"
    LEFT = "left"
    RIGHT = "right"
    BOTTOM = "bottom"
    CENTER = "center"

KEYBOARD_LAYOUT = {
    Sector.TOP: [e.KEY_CAPSLOCK, e.KEY_Y, e.KEY_B, e.KEY_P, e.KEY_Q, e.KEY_APOSTROPHE, e.KEY_G, e.KEY_D, e.KEY_S],
    Sector.LEFT: [e.KEY_RESERVED, e.KEY_T, e.KEY_C, e.KEY_Z, e.KEY_DOT, e.KEY_COMMA, e.KEY_J, e.KEY_H, e.KEY_I],
    Sector.RIGHT: [e.KEY_BACKSPACE, e.KEY_N, e.KEY_M, e.KEY_F, e.KEY_1, e.KEY_SLASH, e.KEY_X, e.KEY_R, e.KEY_A],
    Sector.BOTTOM: [e.KEY_ENTER, e.KEY_E, e.KEY_L, e.KEY_K, e.KEY_2, e.KEY_W, e.KEY_V, e.KEY_U, e.KEY_O],
    Sector.CENTER: [e.KEY_SPACE]
}

# function source: Google Gemini
def get_keycode(char):
    # Map a character to the EVDEV 'KEY_X' format
    # Note: This only works for standard alphanumeric keys
    if char.isalnum():
        key_name = f"KEY_{char.upper()}"
        return getattr(e, key_name, None)
    else:
        return e.KEY_SPACE

x = 0
y = 0
magnitude = 0
pressed = False
typing = False
sector = Sector.CENTER

starting_sector = Sector.CENTER
requested_letter = 0

with UInput() as ui:
    time.sleep(1)

    for c in "if you can read this then typing works":
        ui.write(e.EV_KEY, get_keycode(c), 1)
        ui.write(e.EV_KEY, get_keycode(c), 0)
        ui.syn()

    while True:
        events = get_gamepad()
        for event in events:
            if event.ev_type == "Sync":
                continue
            match event.code:
                case "ABS_Z":
                    x = (event.state / 127.5) - 1
                case "ABS_RZ":
                    y = (event.state / 127.5) - 1
                case "ABS_GAS":
                    pass
                case "ABS_BRAKE":
                    pass
                case "BTN_TL":
                    pass
                case "BTN_TR":
                    if pressed == 0 and event.state > 0 and magnitude <= 0.1:
                        # rising edge
                        typing = True
                    if pressed > 0 and event.state == 0:
                        # falling edge
                        typing = False
                        if magnitude <= 0.1:
                            ui.write(e.EV_KEY, e.KEY_SPACE, 1)
                            ui.write(e.EV_KEY, e.KEY_SPACE, 0)
                            ui.syn()
                    pressed = event.state > 0
                case "BTN_TL2":
                    pass
                case "BTN_TR2":
                    pass
                case "BTN_THUMBR":
                    pass
                case "BTN_THUMBL":
                    pass
                case _:
                    print(f"{event.ev_type}, {event.code}, {event.state}")


        magnitude = math.sqrt(x ** 2 + y ** 2)

        new_sector = Sector.CENTER
        if magnitude > 0.1:
            if x > 0 and abs(x) > abs(y):
                new_sector = Sector.RIGHT
            if y > 0 and abs(y) > abs(x):
                new_sector = Sector.BOTTOM
            if x < 0 and abs(x) > abs(y):
                new_sector = Sector.LEFT
            if y < 0 and abs(y) > abs(x):
                new_sector = Sector.TOP

        if typing == True and new_sector != sector:
            if sector == Sector.CENTER:
                starting_sector = new_sector
            elif (sector == Sector.TOP and new_sector == Sector.LEFT) or (sector == Sector.LEFT and new_sector == Sector.BOTTOM) or (sector == Sector.BOTTOM and new_sector == Sector.RIGHT) or (sector == Sector.RIGHT and new_sector == Sector.TOP):
                requested_letter -= 1
            elif (sector == Sector.TOP and new_sector == Sector.RIGHT) or (sector == Sector.LEFT and new_sector == Sector.TOP) or (sector == Sector.BOTTOM and new_sector == Sector.LEFT) or (sector == Sector.RIGHT and new_sector == Sector.BOTTOM):
                requested_letter += 1
            elif new_sector == Sector.CENTER:
                ui.write(e.EV_KEY, KEYBOARD_LAYOUT[starting_sector][requested_letter], 1)
                ui.write(e.EV_KEY, KEYBOARD_LAYOUT[starting_sector][requested_letter], 0)
                ui.syn()

                starting_sector = Sector.CENTER
                requested_letter = 0
            else:
                typing = False
                print("Gesture Not Recognized")
        sector = new_sector
        os.system("clear")
        print(f"SECTOR: {sector}\tTYPING: {typing}\tSTART: {starting_sector}\tINDEX: {requested_letter}")
