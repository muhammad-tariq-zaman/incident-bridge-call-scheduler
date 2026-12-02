import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from main import schedule

def incident(iid, severity, start, roles):
    return {"incident_id": iid, "severity": severity, "start_time": start,
            "required_roles": roles}

ROSTER = [{"name": "Ayesha", "role": "network",
           "shift_start": "08:00", "shift_end": "16:00"},
          {"name": "Bilal", "role": "on-call",
           "shift_start": "09:00", "shift_end": "17:00"},
          {"name": "Dana", "role": "desktop",
           "shift_start": "08:00", "shift_end": "12:00"}]

class TestIncidentBridgeCallScheduler(unittest.TestCase):
    def test_p1_bridge_is_15_minutes_after_start(self):
        r, _ = schedule([incident("I1", "P1", "09:15", "network")], ROSTER)
        self.assertEqual(r[0]["bridge"], "09:30")

    def test_p2_bridge_is_30_minutes_after_start(self):
        r, _ = schedule([incident("I1", "P2", "10:30", "network")], ROSTER)
        self.assertEqual(r[0]["bridge"], "11:00")

    def test_p3_bridge_is_60_minutes_after_start(self):
        r, _ = schedule([incident("I1", "P3", "10:30", "network")], ROSTER)
        self.assertEqual(r[0]["bridge"], "11:30")

    def test_responder_on_shift_is_assigned(self):
        r, _ = schedule([incident("I1", "P1", "09:15", "network;on-call")],
                        ROSTER)
        self.assertEqual(r[0]["assigned"],
                         ["Ayesha (network)", "Bilal (on-call)"])
        self.assertEqual(r[0]["gaps"], [])

    def test_no_responder_on_shift_is_a_gap(self):
        r, _ = schedule([incident("I1", "P2", "18:30", "desktop")], ROSTER)
        self.assertEqual(r[0]["gaps"], ["desktop"])

    def test_p1_sorts_before_p2(self):
        r, _ = schedule([incident("I1", "P2", "09:00", "network"),
                         incident("I2", "P1", "10:00", "network")], ROSTER)
        self.assertEqual([i["incident"] for i in r], ["I2", "I1"])

    def test_invalid_severity_is_skipped(self):
        r, skipped = schedule([incident("I1", "P9", "09:00", "network")],
                              ROSTER)
        self.assertEqual((len(r), skipped), (0, 1))

    def test_empty_input(self):
        self.assertEqual(schedule([], ROSTER), ([], 0))

if __name__ == "__main__":
    unittest.main()
