class SJF:
    """Shortest Job First (Non-Preemptive) scheduling algorithm."""

    def schedule(self, processes: list) -> dict:
        """Execute non-preemptive SJF scheduling. Returns metrics and Gantt chart."""
        procs = [p.copy() for p in sorted(processes, key=lambda x: x["arrival_time"])]
        n = len(procs)
        metrics = {
            p["id"]: {
                "start_time": None, "end_time": 0,
                "waiting_time": 0, "turnaround_time": 0,
                "response_time": None
            }
            for p in procs
        }

        gantt = []
        time = 0
        idx = 0
        completed = 0
        ready = []

        while completed < n:
            while idx < n and procs[idx]["arrival_time"] <= time:
                ready.append(procs[idx])
                idx += 1

            if not ready:
                idle_end = procs[idx]["arrival_time"] if idx < n else time + 1
                if not gantt or gantt[-1]["process"] != "Idle":
                    gantt.append({"process": "Idle", "start": time, "end": idle_end})
                else:
                    gantt[-1]["end"] = idle_end
                time = idle_end
                continue

            ready.sort(key=lambda p: (p["burst_time"], p["arrival_time"]))
            current = ready.pop(0)
            pid = current["id"]

            if metrics[pid]["start_time"] is None:
                metrics[pid]["start_time"] = time
                metrics[pid]["response_time"] = time - current["arrival_time"]

            gantt.append({"process": pid, "start": time, "end": time + current["remaining_time"]})
            time += current["remaining_time"]
            current["remaining_time"] = 0
            completed += 1

            metrics[pid]["end_time"] = time
            metrics[pid]["turnaround_time"] = time - current["arrival_time"]
            metrics[pid]["waiting_time"] = (
                metrics[pid]["turnaround_time"] - current["burst_time"]
            )

        return {
            "metrics": [
                {
                    "id": pid,
                    "start_time": m["start_time"],
                    "end_time": m["end_time"],
                    "waiting_time": m["waiting_time"],
                    "turnaround_time": m["turnaround_time"],
                    "response_time": m["response_time"],
                }
                for pid, m in metrics.items()
            ],
            "gantt": gantt,
        }
