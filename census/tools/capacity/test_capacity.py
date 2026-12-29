import unittest

from capacity import Scenario, compare


class TestCapacity(unittest.TestCase):
    def test_full(self):
        routes = compare(Scenario())
        self.assertEqual(routes["full-local-cpu"]["read_seconds"], 10_000_000)
        self.assertEqual(routes["full-local-gpu"]["read_seconds"], 5_000_000)
        self.assertEqual(routes["full-remote-gpu"]["bottlenecks"], ["link"])
        self.assertEqual(routes["full-remote-cpu"]["bottlenecks"], ["cpu", "link"])
        self.assertAlmostEqual(routes["full-remote-cpu"]["total_usd"] -
                               routes["full-local-cpu"]["total_usd"], 2_000_000)

    def test_inventory(self):
        r = compare(Scenario())["reuse-local-cpu"]
        self.assertEqual(r["read_gb"], 0)
        self.assertEqual(r["transfer_gb"], 106)
        self.assertEqual(r["manifest_seconds"], 106)
        self.assertAlmostEqual(r["total_usd"], 2.1788892889)
        self.assertEqual(r["bottlenecks"], [])

    def test_gap(self):
        r = compare(Scenario(reuse_read_pb=2, reuse_requests=900_000_000,
                             ingress_usd_gb=0.01, retrieval_usd_gb=0.001))["reuse-remote-gpu"]
        self.assertEqual(r["read_seconds"], 200_000)
        self.assertAlmostEqual(r["usd"]["requests"], 360.0000004)
        self.assertAlmostEqual(r["usd"]["ingress"], 20_001.06)
        self.assertAlmostEqual(r["usd"]["retrieval"], 2_000)

    def test_limits(self):
        self.assertEqual(compare(Scenario(requests_s=10))["full-local-cpu"]["bottlenecks"], ["requests"])
        self.assertEqual(compare(Scenario(device_gbs=1))["full-local-gpu"]["bottlenecks"], ["device"])
        empty = compare(Scenario(pb=0, files=0))["full-local-cpu"]
        self.assertIsNone(empty["usd_per_snapshot_tb"])
        self.assertIsNone(empty["usd_per_million_files"])

    def test_invalid(self):
        for arg in [dict(link_gbps=0), dict(cpu_gbs=float("nan")), dict(files=1.5),
                    dict(reuse_read_pb=1), dict(reuse_read_pb=101, reuse_requests=1),
                    dict(publication_usd=-10)]:
            with self.subTest(arg=arg), self.assertRaises(ValueError):
                Scenario(**arg)


if __name__ == "__main__":
    unittest.main()
