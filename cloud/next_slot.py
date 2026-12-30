"""Next free publishing time for a YouTube video: every day 07:00 and 19:00 in Germany.
    python3 cloud/next_slot.py 2026-12-31T18:00:00Z 2027-01-01T06:00:00Z ...     (the publishAt times that are already taken)
Prints the time for upload_video (publish_at, UTC) and the same time in German local time.
"""
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

DE = ZoneInfo("Europe/Berlin")
taken = [datetime.fromisoformat(a.replace("Z", "+00:00")) for a in sys.argv[1:] if a[:2] == "20"]
now = datetime.now(timezone.utc)
day = now.astimezone(DE).date()
while True:
    for h in (7, 19):
        s = datetime(day.year, day.month, day.day, h, tzinfo=DE).astimezone(timezone.utc)
        if s > now + timedelta(minutes=30) and all(abs(s - t) > timedelta(hours=2) for t in taken):
            print("publish_at=" + s.strftime("%Y-%m-%dT%H:%M:%SZ"), " (Germany: %s)" % s.astimezone(DE).strftime("%d.%m.%Y %H:%M"))
            sys.exit()
    day += timedelta(days=1)
