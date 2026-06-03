# 🕐 Alarm Clock — Python CLI

A terminal-based alarm clock built in Python. Set multiple alarms, list them, and cancel by ID — all from an interactive prompt.

---

## Quick Start

```bash
python main.py
```

No installation or dependencies required — uses Python's standard library only.

**Python version:** 3.10+ (uses `match`-free code, but `X | Y` type hints require 3.10)

---

## Usage

```
alarm> set 07:30
alarm> set 14:00 Lunch meeting
alarm> list
alarm> cancel a1b2c3d4
alarm> cancel all
alarm> quit
```

### Commands

| Command | Description |
|---|---|
| `set HH:MM` | Set an alarm for today at HH:MM |
| `set HH:MM label` | Set an alarm with a custom label |
| `list` | List all pending and triggered alarms |
| `cancel <id>` | Cancel a specific alarm by its short ID |
| `cancel all` | Cancel all pending alarms |
| `help` | Show command reference |
| `quit` / `exit` | Exit gracefully |

---

## Project Structure

```
alarm_clock/
├── main.py          # Entry point and interactive REPL loop
├── alarm.py         # Alarm dataclass, time parsing
├── scheduler.py     # Background thread management
├── notifier.py      # Sound and terminal banner notifications
└── requirements.txt # No external deps (stdlib only)
```

---

## Engineering Decisions

### Why an interactive REPL loop instead of `argparse` subcommands?

An alarm clock is a **long-running process**. Using `argparse` would require either:
- Re-running the script per command (losing all state), or
- A separate daemon process and IPC layer

An interactive loop is simpler, stateful by nature, and matches user mental model.

### Why one thread per alarm instead of a single polling loop?

**Considered:** one background thread looping every second, checking all alarms.  
**Rejected because:**
- Wastes CPU unnecessarily
- Harder to cancel individual alarms cleanly

**Chosen:** one daemon thread per alarm, using `Event.wait(timeout=N)` to sleep exactly until trigger time. Cancellation is instant via `event.set()`.  
Daemon threads die automatically when the main process exits — no cleanup code needed.

### Why no external dependencies?

The task is a CLI alarm clock, not a notification framework. Python's stdlib covers everything:
- `threading` + `datetime` for scheduling
- `winsound` (built-in on Windows) for audio
- `dataclasses` + `uuid` for the model

Zero-dependency code is simpler to run, review, and trust.

### Why `dataclass` for the Alarm model?

Clean, readable, auto-generates `__init__`, `__repr__`. Makes the data shape obvious at a glance. A `dict` would work but loses type clarity.

### Sound strategy (cross-platform)

| Platform | Method |
|---|---|
| Windows | `winsound.Beep(1000, 400)` — built-in, no extra install |
| macOS | `afplay` system command |
| Linux | `paplay` / `aplay` if available |
| Fallback | ASCII bell (`\a`) — always works in any terminal |

### What's explicitly out of scope

- **Persistent storage** — alarms are in-memory only; closing the app clears them
- **Recurring alarms** — every alarm fires once for today's time
- **Timezone handling** — uses system local time
- **Snooze** — would add complexity for minimal value in a 30-min build
- **Web/GUI** — explicitly out of scope per task requirements

---

## Testing the alarm quickly

Set an alarm 1–2 minutes in the future to verify it fires:

```
alarm> set 14:35 Test alarm
alarm> list
```

Wait for it to trigger — you'll see a banner and hear a beep.

---

## Author

Built as part of a Senior Software Engineer take-home exercise.
