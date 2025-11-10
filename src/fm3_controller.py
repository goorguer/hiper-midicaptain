# Fractal Audio FM3 Controller
# This module handles MIDI communication with the Fractal Audio FM3
# and maps footswitch presses to MIDI commands.

import adafruit_midi
import usb_midi
import time
import board
import digitalio

# MIDI Configuration
MIDI_CHANNEL = 1
FM3_SCENE_SELECT_CC = 34
FM3_TUNER_CC = 15

# Initialize MIDI interface
midi = adafruit_midi.MIDI(midi_out=usb_midi.ports[1], out_channel=MIDI_CHANNEL - 1)

# --- MIDI Control Functions ---

def select_preset(preset_number):
    """Selects a preset on the FM3 via Program Change."""
    if 0 <= preset_number <= 127:
        midi.send(adafruit_midi.ProgramChange(preset_number))
        print(f"Selected preset: {preset_number}")
    else:
        print("Invalid preset number. Must be between 0 and 127.")

def select_scene(scene_number):
    """Selects a scene on the FM3 via Control Change."""
    if 1 <= scene_number <= 8:
        midi.send(adafruit_midi.ControlChange(FM3_SCENE_SELECT_CC, scene_number - 1))
        print(f"Selected scene: {scene_number}")
    else:
        print("Invalid scene number. Must be between 1 and 8.")

def toggle_tuner(on):
    """Toggles the tuner on the FM3 via Control Change."""
    value = 127 if on else 0
    midi.send(adafruit_midi.ControlChange(FM3_TUNER_CC, value))
    print(f"Tuner {'on' if on else 'off'}")


# --- Main Application Logic ---

# Initialize footswitches using a dictionary for easy mapping
switches = {
    "A": digitalio.DigitalInOut(board.GP9),
    "B": digitalio.DigitalInOut(board.GP10),
    "C": digitalio.DigitalInOut(board.GP11),
    "D": digitalio.DigitalInOut(board.GP18),
    "Up": digitalio.DigitalInOut(board.GP20),
    "Down": digitalio.DigitalInOut(board.GP19),
    "2": digitalio.DigitalInOut(board.GP25),
    "3": digitalio.DigitalInOut(board.GP24),
    "4": digitalio.DigitalInOut(board.GP23),
}

# Configure all switches as inputs with pull-up resistors
for switch in switches.values():
    switch.direction = digitalio.Direction.INPUT
    switch.pull = digitalio.Pull.UP

# Track switch states to detect new presses (falling edge)
switch_states = {name: switch.value for name, switch in switches.items()}

# Application state variables
current_preset = 0
tuner_on = False

print("FM3 Controller Initialized. Starting main loop.")

# Main application loop
while True:
    # Iterate through all defined switches
    for name, switch in switches.items():
        # Check for a press: current value is False (pressed) and previous was True (not pressed)
        if not switch.value and switch_states[name]:
            print(f"Switch {name} pressed.")

            # Map switch name to a specific action
            if name == "A":
                select_scene(1)
            elif name == "B":
                select_scene(2)
            elif name == "C":
                select_scene(3)
            elif name == "D":
                select_scene(4)
            elif name == "Up":
                current_preset = (current_preset + 1) % 128
                select_preset(current_preset)
            elif name == "Down":
                current_preset = (current_preset - 1 + 128) % 128
                select_preset(current_preset)
            elif name == "2":
                select_scene(5)
            elif name == "3":
                select_scene(6)
            elif name == "4":
                # Toggle tuner state on/off
                tuner_on = not tuner_on
                toggle_tuner(tuner_on)

        # Update the state for the next loop iteration
        switch_states[name] = switch.value

    # Small delay for debouncing and to prevent busy-waiting
    time.sleep(0.01)
