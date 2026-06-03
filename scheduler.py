"""
scheduler.py - Background thread management for alarms

Design decision: one daemon thread per alarm, sleeping until trigger time.
Daemon threads die automatically when the main process exits — no cleanup needed.

Alternative considered: a single polling loop checking all alarms every second.
Rejected because: wastes CPU, harder to cancel individual alarms cleanly.
"""

import threading
import time
from datetime import datetime
from alarm import Alarm
from notifier import notify


class AlarmScheduler:
    """Manages scheduling and cancellation of alarm threads."""

    def __init__(self):
        # Maps alarm.id -> threading.Event (set the event to cancel)
        self._cancel_events: dict[str, threading.Event] = {}

    def schedule(self, alarm: Alarm) -> bool:
        """
        Schedule an alarm to fire at its trigger time.
        Returns False if the alarm time is already in the past.
        """
        now = datetime.now()
        trigger = alarm.trigger_time

        seconds_until = (trigger - now).total_seconds()
        if seconds_until <= 0:
            return False  # Alarm time has already passed today

        cancel_event = threading.Event()
        self._cancel_events[alarm.id] = cancel_event

        thread = threading.Thread(
            target=self._run,
            args=(alarm, seconds_until, cancel_event),
            daemon=True,   # Dies when main thread exits
            name=f"alarm-{alarm.id}"
        )
        thread.start()
        return True

    def cancel(self, alarm_id: str) -> bool:
        """Cancel a pending alarm by its ID. Returns True if found and cancelled."""
        event = self._cancel_events.get(alarm_id)
        if event:
            event.set()   # Signal the sleeping thread to stop
            del self._cancel_events[alarm_id]
            return True
        return False

    def cancel_all(self):
        """Cancel every pending alarm."""
        for event in self._cancel_events.values():
            event.set()
        self._cancel_events.clear()

    def _run(self, alarm: Alarm, seconds_until: float, cancel_event: threading.Event):
        """
        Thread body: sleep until the alarm fires (or is cancelled).
        Uses Event.wait() instead of time.sleep() so cancellation is instant.
        """
        cancelled = cancel_event.wait(timeout=seconds_until)
        if not cancelled:
            alarm.triggered = True
            notify(alarm.label, alarm.display_time)
        # Clean up the cancel event entry if it still exists
        self._cancel_events.pop(alarm.id, None)
