import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scheduler import Process, schedule, calculate_averages

class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.ps = [Process("P1", 0, 5, 2), Process("P2", 1, 3, 1),
                   Process("P3", 2, 4, 3), Process("P4", 3, 2, 2)]

    def test_all_algorithms_complete_every_process(self):
        for algorithm in ["FCFS", "SJF", "Priority", "Round Robin"]:
            result = schedule(self.ps, algorithm, 2)
            self.assertEqual(len(result["metrics"]), 4)
            self.assertTrue(all(row["completion"] > 0 for row in result["metrics"]))

    def test_fcfs_completion_times(self):
        result = schedule(self.ps, "FCFS")
        completion = {r["pid"]: r["completion"] for r in result["metrics"]}
        self.assertEqual(completion, {"P1": 5, "P2": 8, "P3": 12, "P4": 14})

    def test_idle_interval(self):
        result = schedule([Process("P1", 3, 2)], "FCFS")
        self.assertEqual(result["timeline"][0], ("IDLE", 0, 3))

    def test_invalid_quantum(self):
        with self.assertRaises(ValueError):
            schedule(self.ps, "Round Robin", 0)

    def test_average_values(self):
        result = schedule(self.ps, "FCFS")
        averages = calculate_averages(result["metrics"])
        self.assertAlmostEqual(averages["waiting"], 4.75)

if __name__ == "__main__":
    unittest.main()
