class SRTF:
    """Shortest Remaining Time First (Preemptive SJF) scheduling algorithm."""

    def schedule(self, processes: list) -> dict:
        """Execute preemptive SRTF scheduling. Returns metrics and Gantt chart."""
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
        current = None
        current_pid = None

        while completed < n:
            while idx < n and procs[idx]["arrival_time"] <= time:
                idx += 1

            available = [p for p in procs if p["arrival_time"] <= time and p["remaining_time"] > 0]

            if not available:
                idle_end = procs[idx]["arrival_time"] if idx < n else time + 1
                if not gantt or gantt[-1]["process"] != "Idle":
                    gantt.append({"process": "Idle", "start": time, "end": idle_end})
                else:
                    gantt[-1]["end"] = idle_end
                time = idle_end
                continue

            available.sort(key=lambda p: (p["remaining_time"], p["arrival_time"]))
            candidate = available[0]

            if current is None or candidate["id"] != current_pid:
                if current is not None and current["remaining_time"] > 0:
                    gantt.append({"process": current_pid, "start": preempt_start, "end": time})
                current = candidate
                current_pid = current["id"]
                preempt_start = time
                if metrics[current_pid]["start_time"] is None:
                    metrics[current_pid]["start_time"] = time
                    metrics[current_pid]["response_time"] = time - current["arrival_time"]

            time += 1
            current["remaining_time"] -= 1

            if current["remaining_time"] == 0:
                gantt.append({"process": current_pid, "start": preempt_start, "end": time})
                completed += 1
                metrics[current_pid]["end_time"] = time
                metrics[current_pid]["turnaround_time"] = time - current["arrival_time"]
                metrics[current_pid]["waiting_time"] = (
                    metrics[current_pid]["turnaround_time"] - current["burst_time"]
                )
                current = None
                current_pid = None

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
