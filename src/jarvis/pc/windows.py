"""Thin wrappers around Windows. Kept tiny because they can't be unit-tested."""
import os

VK_VOLUME_MUTE = 0xAD
VK_VOLUME_DOWN = 0xAE
VK_VOLUME_UP = 0xAF
KEYEVENTF_KEYUP = 0x0002


def open_target(target: str) -> None:
    """Open a program, URL, or settings page, as if the user double-clicked it."""
    os.startfile(target)


def press_key(code: int) -> None:
    """Simulate pressing and releasing a key, such as a media volume key."""
    import ctypes

    user32 = ctypes.windll.user32
    user32.keybd_event(code, 0, 0, 0)
    user32.keybd_event(code, 0, KEYEVENTF_KEYUP, 0)