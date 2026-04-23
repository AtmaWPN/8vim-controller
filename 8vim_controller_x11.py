from inputs import get_gamepad
from enum import Enum
import os
import math
import pyautogui


class Sector(Enum):
    TOP = "top"
    LEFT = "left"
    RIGHT = "right"
    BOTTOM = "bottom"
    CENTER = "center"

KEYBOARD_LAYOUT = {
    Sector.TOP: ["capslock", "y", "b", "p", "q", "'", "g", "d", "s"],
    Sector.LEFT: ["", "t", "c", "z", ".", ",", "j", "h", "i"],
    Sector.RIGHT: ["backspace", "n", "m", "f", "!", "?", "x", "r", "a"],
    Sector.BOTTOM: ["enter", "e", "l", "k", "@", "w", "v", "u", "o"],
    Sector.CENTER: [" "]
}

x = 0
y = 0
magnitude = 0
pressed = False
typing = False
sector = Sector.CENTER

starting_sector = Sector.CENTER
requested_letter = 0

output = ""

for c in "if you can read this then typing works":
    pyautogui.press(c)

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
                        output += " "
                        pyautogui.press("space")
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
            output += KEYBOARD_LAYOUT[starting_sector][requested_letter]

            pyautogui.press(KEYBOARD_LAYOUT[starting_sector][requested_letter])

            starting_sector = Sector.CENTER
            requested_letter = 0
        else:
            typing = False
            print("Gesture Not Recognized")
    sector = new_sector
    os.system("clear")
    print(f"SECTOR: {sector}\tTYPING: {typing}\tSTART: {starting_sector}\tINDEX: {requested_letter}")
    print(output)
