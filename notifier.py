"""
notifier.py - Handles alarm notifications (sound + terminal display)

Design decision: we try platform-specific beeps first, then fall back
to the ASCII bell character so it always works even without audio.
"""

import sys
import os


def _beep_windows():
    """Use winsound for a proper beep on Windows."""
    try:
        import winsound
        for _ in range(3):
            winsound.Beep(1000, 400)   # 1000 Hz, 400 ms
        return True
    except Exception:
        return False


def _beep_unix():
    """Use os.system afplay (macOS) or paplay/aplay (Linux)."""
    if sys.platform == "darwin":
        os.system("afplay /System/Library/Sounds/Glass.aiff 2>/dev/null")
        return True
    else:
        # Try common Linux audio tools
        for cmd in ["paplay /usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga",
                    "aplay /usr/share/sounds/alsa/Front_Center.wav"]:
            if os.system(cmd + " 2>/dev/null") == 0:
                return True
    return False


def _beep_terminal():
    """Fallback: ASCII bell character."""
    for _ in range(3):
        print("\a", end="", flush=True)


def play_sound():
    """Play alarm sound using the best available method for this platform."""
    if sys.platform == "win32":
        if not _beep_windows():
            _beep_terminal()
    else:
        if not _beep_unix():
            _beep_terminal()


def show_banner(label: str, time_str: str):
    """Print a prominent terminal banner when an alarm fires."""
    width = 50
    border = "=" * width
    print(f"\n{border}")
    print(f"{'🔔  ALARM!' :^{width}}")
    print(f"{time_str:^{width}}")
    print(f"{label:^{width}}")
    print(f"{border}\n")


def notify(label: str, time_str: str):
    """Full notification: banner + sound."""
    show_banner(label, time_str)
    play_sound()
