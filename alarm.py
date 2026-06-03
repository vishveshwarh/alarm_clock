"""
alarm.py - Alarm data model and core logic
"""

from dataclasses import dataclass, field
from datetime import datetime
import uuid


@dataclass
class Alarm:
    """Represents a single alarm with its trigger time and metadata."""

    hour: int
    minute: int
    label: str = "Alarm"
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    triggered: bool = False

    @property
    def trigger_time(self) -> datetime:
        """Return today's datetime for this alarm's HH:MM."""
        now = datetime.now()
        scheduled = now.replace(hour=self.hour, minute=self.minute, second=0, microsecond=0)
        return scheduled

    @property
    def display_time(self) -> str:
        return f"{self.hour:02d}:{self.minute:02d}"

    def __str__(self):
        status = "✓ triggered" if self.triggered else "pending"
        return f"[{self.id}] {self.display_time} — {self.label} ({status})"


def parse_time(time_str: str) -> tuple[int, int]:
    """
    Parse a time string in HH:MM or H:MM format.
    Returns (hour, minute) tuple.
    Raises ValueError on invalid input.
    """
    try:
        t = datetime.strptime(time_str.strip(), "%H:%M")
        return t.hour, t.minute
    except ValueError:
        raise ValueError(f"Invalid time format '{time_str}'. Please use HH:MM (e.g. 07:30 or 14:00).")
