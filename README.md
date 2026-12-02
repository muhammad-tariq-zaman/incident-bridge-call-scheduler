# incident-bridge-call-scheduler

Schedule incident bridge calls and assign on-call responders: the incidents CSV gives severity, start time and required roles, and the roster JSON lists each responder's role and shift window — bridge calls start 15 minutes after a P1, 30 after a P2 and 60 after a P3/P4 — each required role is filled by the first responder whose shift covers the incident start time, and roles with nobody on shift are reported as a staffing GAP.

Sample input is included (sample-incidents.csv with five incidents and sample-roster.json with five responders).

## How to run

```sh
python3 main.py sample-incidents.csv sample-roster.json
```

## Example output

```
INC-201: bridge 09:30 (P1) - Ayesha (network), Bilal (on-call)
INC-203: bridge 14:15 (P1) - Ayesha (network), Elena (database), Bilal (on-call)
INC-202: bridge 11:00 (P2) - Chen (applications)
INC-205: bridge 19:00 (P2) - nobody assigned - GAP: no desktop responder available at 18:30
INC-204: bridge 12:45 (P3) - Dana (desktop)
4 scheduled, 1 with staffing gap(s) out of 5 incident(s).
```

Standard library only. Run the tests with `python3 -m unittest discover`.
