import json
import os
import sys
import time
from datetime import date, timedelta

DATA_FILE = "sessions.json"


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"sessions": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def start_timer(minutes, tag="general"):
    total_seconds = int(minutes * 60)
    print(f"FocusPulse started: {minutes} min [{tag}]. Press Ctrl+C to cancel.")
    try:
        while total_seconds > 0:
            mins, secs = divmod(total_seconds, 60)
            sys.stdout.write(f"\rTime left: {mins:02d}:{secs:02d}")
            sys.stdout.flush()
            time.sleep(1)
            total_seconds -= 1
    except KeyboardInterrupt:
        print("\nSession cancelled.")
        return

    print("\nDone! Session saved.")
    data = load_data()
    data["sessions"].append({
        "date": date.today().isoformat(),
        "minutes": minutes,
        "tag": tag,
    })
    save_data(data)


def calculate_streak(dates_set):
    if not dates_set:
        return 0
    streak = 0
    current = date.today()
    if current.isoformat() not in dates_set:
        current -= timedelta(days=1)
    while current.isoformat() in dates_set:
        streak += 1
        current -= timedelta(days=1)
    return streak


def show_stats():
    data = load_data()
    sessions = data.get("sessions", [])
    if not sessions:
        print("No focus sessions recorded yet.")
        return

    today = date.today().isoformat()
    total_minutes = sum(s["minutes"] for s in sessions)
    today_minutes = sum(s["minutes"] for s in sessions if s["date"] == today)
    dates_set = {s["date"] for s in sessions}
    streak = calculate_streak(dates_set)

    by_tag = {}
    for s in sessions:
        by_tag[s["tag"]] = by_tag.get(s["tag"], 0) + s["minutes"]

    print(f"Total sessions : {len(sessions)}")
    print(f"Total time     : {total_minutes} min")
    print(f"Today          : {today_minutes} min")
    print(f"Current streak : {streak} day(s)")
    print("By tag:")
    for tag, mins in sorted(by_tag.items(), key=lambda x: -x[1]):
        print(f"  - {tag}: {mins} min")


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python main.py start <minutes> [tag]")
        print("  python main.py stats")
        return

    command = sys.argv[1].lower()
    if command == "start":
        if len(sys.argv) < 3:
            print("Please specify duration in minutes.")
            return
        minutes = float(sys.argv[2])
        tag = sys.argv[3] if len(sys.argv) >= 4 else "general"
        start_timer(minutes, tag)
    elif command == "stats":
        show_stats()
    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    main()