class RoundRobin:
    """Round Robin scheduling algorithm with fixed quantum."""

    def __init__(self, quantum: int):
        self.quantum = quantum

    def schedule(self, processes: list) -> dict:
        """Execute Round Robin scheduling. Returns metrics and Gantt chart."""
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

        ready = []
        gantt = []
        time = 0
        idx = 0
        completed = 0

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

            current = ready.pop(0)
            pid = current["id"]

            if metrics[pid]["start_time"] is None:
                metrics[pid]["start_time"] = time
                metrics[pid]["response_time"] = time - current["arrival_time"]

            execute = min(self.quantum, current["remaining_time"])
            gantt.append({"process": pid, "start": time, "end": time + execute})
            time += execute
            current["remaining_time"] -= execute

            while idx < n and procs[idx]["arrival_time"] <= time:
                ready.append(procs[idx])
                idx += 1

            if current["remaining_time"] == 0:
                completed += 1
                metrics[pid]["end_time"] = time
                metrics[pid]["turnaround_time"] = time - current["arrival_time"]
                metrics[pid]["waiting_time"] = (
                    metrics[pid]["turnaround_time"] - current["burst_time"]
                )
            else:
                ready.append(current)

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
