"""
main.py - Entry point for the CLI alarm clock

Run with: python main.py

Design decision: interactive REPL loop rather than argparse subcommands.
Rationale: an alarm clock is a long-running process the user interacts with
over time. One-shot CLI args (e.g. `alarm set 07:30`) would require keeping
the process alive separately — an interactive loop is more natural here.
"""

from alarm import Alarm, parse_time
from scheduler import AlarmScheduler


def print_help():
    print("""
Commands:
  set HH:MM [label]   Set an alarm (e.g. "set 07:30" or "set 14:00 Lunch")
  list                Show all alarms
  cancel <id>         Cancel an alarm by its ID
  cancel all          Cancel every pending alarm
  help                Show this help message
  quit / exit         Exit the application
""")


def cmd_set(args: list[str], alarms: list[Alarm], scheduler: AlarmScheduler):
    if not args:
        print("  Usage: set HH:MM [optional label]")
        return

    try:
        hour, minute = parse_time(args[0])
    except ValueError as e:
        print(f"  Error: {e}")
        return

    label = " ".join(args[1:]) if len(args) > 1 else "Alarm"
    alarm = Alarm(hour=hour, minute=minute, label=label)

    scheduled = scheduler.schedule(alarm)
    if not scheduled:
        print(f"  ⚠  {args[0]} has already passed today. Please use a future time.")
        return

    alarms.append(alarm)
    print(f"  ✓  Alarm set: {alarm}")


def cmd_list(alarms: list[Alarm]):
    pending = [a for a in alarms if not a.triggered]
    triggered = [a for a in alarms if a.triggered]

    if not alarms:
        print("  No alarms set.")
        return

    if pending:
        print("  Pending:")
        for a in pending:
            print(f"    {a}")

    if triggered:
        print("  Already triggered:")
        for a in triggered:
            print(f"    {a}")


def cmd_cancel(args: list[str], alarms: list[Alarm], scheduler: AlarmScheduler):
    if not args:
        print("  Usage: cancel <id>  or  cancel all")
        return

    if args[0].lower() == "all":
        scheduler.cancel_all()
        cancelled = [a for a in alarms if not a.triggered]
        for a in cancelled:
            alarms.remove(a)
        print(f"  ✓  Cancelled {len(cancelled)} alarm(s).")
        return

    alarm_id = args[0]
    match = next((a for a in alarms if a.id == alarm_id), None)
    if not match:
        print(f"  No alarm found with id '{alarm_id}'. Use 'list' to see IDs.")
        return

    scheduler.cancel(alarm_id)
    alarms.remove(match)
    print(f"  ✓  Cancelled alarm: {match.display_time} — {match.label}")


def main():
    print("╔══════════════════════════════╗")
    print("║       🕐  Alarm Clock        ║")
    print("╚══════════════════════════════╝")
    print("  Type 'help' for commands.\n")

    alarms: list[Alarm] = []
    scheduler = AlarmScheduler()

    try:
        while True:
            try:
                raw = input("alarm> ").strip()
            except EOFError:
                break  # Handle piped input / non-interactive mode

            if not raw:
                continue

            parts = raw.split()
            command, args = parts[0].lower(), parts[1:]

            if command in ("quit", "exit", "q"):
                print("  Goodbye! Cancelling all alarms...")
                scheduler.cancel_all()
                break
            elif command == "help":
                print_help()
            elif command == "set":
                cmd_set(args, alarms, scheduler)
            elif command == "list":
                cmd_list(alarms)
            elif command == "cancel":
                cmd_cancel(args, alarms, scheduler)
            else:
                print(f"  Unknown command '{command}'. Type 'help' for options.")

    except KeyboardInterrupt:
        print("\n  Interrupted. Cancelling all alarms...")
        scheduler.cancel_all()


if __name__ == "__main__":
    main()
