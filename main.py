"""Schedule incident bridge calls and assign on-call responders.

Usage: python3 main.py sample-incidents.csv sample-roster.json
Incidents CSV columns: incident_id,severity,start_time,required_roles
(start_time HH:MM, required_roles separated by ";"). The roster JSON
lists responders with name, role, shift_start and shift_end (HH:MM).
Bridge calls start 15 minutes after a P1, 30 after a P2 and 60 after
a P3/P4. Each required role is filled by the first responder whose
shift covers the incident start time; roles with nobody on shift
are reported as a staffing GAP. Results are sorted by severity,
then start time.
"""
import argparse, csv, json, sys
from datetime import datetime, timedelta

SEVERITY_ORDER = {"P1": 0, "P2": 1, "P3": 2, "P4": 3}
BRIDGE_DELAY = {"P1": 15, "P2": 30, "P3": 60, "P4": 60}

def _minutes(text):
    hours, minutes = text.strip().split(":")
    return int(hours) * 60 + int(minutes)

def _hhmm(total):
    return f"{total // 60:02d}:{total % 60:02d}"

def schedule(incidents, roster):
    out = []
    skipped = 0
    for row in incidents:
        try:
            incident = row["incident_id"].strip()
            severity = row["severity"].strip().upper()
            start = _minutes(row["start_time"])
            roles = [r.strip() for r in row["required_roles"].split(";")
                     if r.strip()]
            if not incident or severity not in SEVERITY_ORDER or not roles:
                raise ValueError("bad incident")
        except (KeyError, AttributeError, ValueError, TypeError):
            skipped += 1
            continue
        bridge = _hhmm(start + BRIDGE_DELAY[severity])
        assigned = []
        gaps = []
        for role in roles:
            match = next((p for p in roster
                          if p["role"] == role
                          and _minutes(p["shift_start"]) <= start
                          <= _minutes(p["shift_end"])), None)
            if match:
                assigned.append(f"{match['name']} ({role})")
            else:
                gaps.append(role)
        out.append({"incident": incident, "severity": severity,
                    "start": _hhmm(start), "bridge": bridge,
                    "assigned": assigned, "gaps": gaps})
    out.sort(key=lambda i: (SEVERITY_ORDER[i["severity"]], i["start"]))
    return out, skipped

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("incidents")
    parser.add_argument("roster")
    args = parser.parse_args(argv)
    with open(args.incidents, newline="", encoding="utf-8") as f:
        incidents = list(csv.DictReader(f))
    with open(args.roster, encoding="utf-8") as f:
        roster = json.load(f)
    results, skipped = schedule(incidents, roster)
    for r in results:
        people = ", ".join(r["assigned"]) if r["assigned"] else "nobody assigned"
        gap = (f" - GAP: no {', '.join(r['gaps'])} responder available "
               f"at {r['start']}" if r["gaps"] else "")
        print(f"{r['incident']}: bridge {r['bridge']} ({r['severity']}) - "
              f"{people}{gap}")
    with_gaps = sum(1 for r in results if r["gaps"])
    print(f"{len(results) - with_gaps} scheduled, {with_gaps} with staffing "
          f"gap(s) out of {len(results)} incident(s).")
    if skipped:
        print(f"Skipped {skipped} invalid row(s).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
