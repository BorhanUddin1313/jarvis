from typing import Callable

from jarvis.pc.windows import VK_VOLUME_DOWN, VK_VOLUME_MUTE, VK_VOLUME_UP, press_key
from jarvis.skills.base import Skill, words

STEPS = 5  # each key press moves the volume 2%, so 5 presses is 10%

TRIGGERS = {"volume", "louder", "quieter", "softer", "mute", "unmute"}
UP_WORDS = {"up", "louder", "raise", "increase"}
DOWN_WORDS = {"down", "quieter", "softer", "lower", "decrease"}
MUTE_WORDS = {"mute", "unmute", "silence"}

KEYS = {
    "up": (VK_VOLUME_UP, STEPS),
    "down": (VK_VOLUME_DOWN, STEPS),
    "mute": (VK_VOLUME_MUTE, 1),
}
REPLIES = {"up": "Turning it up.", "down": "Turning it down.", "mute": "Toggling mute."}


class VolumeSkill(Skill):
    name = "volume"
    description = "Change the computer's sound volume: turn it up, down, or mute and unmute."
    parameters = {
        "type": "object",
        "properties": {
            "direction": {
                "type": "string",
                "enum": ["up", "down", "mute"],
                "description": "up, down, or mute (mute also unmutes).",
            }
        },
        "required": ["direction"],
    }
    direct = True

    def __init__(self, press: Callable[[int], None] = press_key) -> None:
        self._press = press

    def matches(self, text: str) -> bool:
        return bool(words(text) & TRIGGERS)

    def handle(self, text: str) -> str:
        said = words(text)
        if said & MUTE_WORDS:
            return self._change("mute")
        if said & DOWN_WORDS:
            return self._change("down")
        if said & UP_WORDS:
            return self._change("up")
        return "Should I turn it up, down, or mute it?"

    def run(self, arguments: dict) -> str:
        return self._change(str(arguments.get("direction", "")).lower())

    def _change(self, direction: str) -> str:
        if direction not in KEYS:
            return "I can only turn the volume up, down, or mute it."
        code, times = KEYS[direction]
        for _ in range(times):
            self._press(code)
        return REPLIES[direction]