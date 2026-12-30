import json
import math
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from server import Controller, SimDriver, make_handler
from telemetry import PathTracker

class DistanceTests(unittest.TestCase):
    def test_return_trip_counts_travel_even_when_back_at_start(self):
        m = PathTracker()
        m.integrate(-1024, 1024)
        m.integrate(1024, -1024)
        s = m.state()
        self.assertAlmostEqual(s["distance_traveled"], round(math.pi * .05, 3))
        self.assertAlmostEqual(s["distance_from_start"], 0)
        m.reset()
        self.assertEqual(m.state()["distance_traveled"], 0)

    def test_truncation_is_reported_without_losing_distance(self):
        m = PathTracker()
        for _ in range(2005):
            m.integrate(-1000, 1000)
        s = m.state()
        self.assertEqual(len(s["points"]), 2000)
        self.assertEqual(s["points_dropped"], 6)
        expected = 2005 * 1000 * 2 * math.pi / 4096 * m.radius
        self.assertAlmostEqual(s["distance_traveled"], expected, places=3)

class ExportTests(unittest.TestCase):
    def setUp(self):
        self.controller = Controller(SimDriver())
        self.server = ThreadingHTTPServer(
            ("127.0.0.1", 0), make_handler(self.controller, "test-key", False))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_port}/api/map.json"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def get(self, authenticated=True):
        headers = {"Authorization": "Bearer test-key"} if authenticated else {}
        with urlopen(Request(self.url, headers=headers)) as response:
            return json.load(response)

    def test_export_requires_authentication(self):
        with self.assertRaises(HTTPError) as caught:
            self.get(False)
        self.assertEqual(caught.exception.code, 401)
        caught.exception.close()

    def test_export_snapshot_and_armed_restriction(self):
        c = self.controller
        c.command({"action": "connect"})
        c.tracker.integrate(-1024, 1024)
        data = self.get()
        self.assertEqual(data["units"], {"position": "m", "heading": "rad"})
        self.assertTrue(data["map"]["simulated"])
        self.assertGreater(data["map"]["distance_traveled"], 0)
        self.assertNotIn("test-key", json.dumps(data))
        c.command({"action": "arm", "client": "test-client"})
        with self.assertRaises(HTTPError) as caught:
            self.get()
        self.assertEqual(caught.exception.code, 409)
        caught.exception.close()
        self.assertTrue(c.armed)  # Export must not alter control state.
        c.command({"action": "stop"})
        self.assertEqual(self.get()["map"]["points"], data["map"]["points"])
