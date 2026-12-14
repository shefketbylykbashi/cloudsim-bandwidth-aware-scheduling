"""Independent oracle for the CloudSim Lab 2 experiment.

Re-implements, from the written specification (report + README), the three
dispatch policies and the analytic timing model, then compares every decision
and timing in results/tasks.csv. Nothing here imports or reuses the Java code.
"""
import csv, heapq, math, sys
from collections import defaultdict

EPS = 1e-9
LINKS = {"A": (20, 0.010), "B": (100, 0.090)}   # Mbps, one-way propagation (s)
MIPS = 1000

def tx(nbytes, link):            # serialization delay
    return nbytes * 8.0 / (LINKS[link][0] * 1e6)

def tr(nbytes, link):            # serialization + propagation
    return tx(nbytes, link) + LINKS[link][1]

# ---- workloads re-derived from the report (Table 3 / section IV.3) ----------
def batch(sizes_kb):
    lengths = [800, 200, 400, 100, 600, 300]
    return [dict(id=i, arrival=0.0, bytes=sizes_kb[i % len(sizes_kb)] * 1000,
                 mi=lengths[i % 6]) for i in range(24)]

def workloads():
    w = {"small": batch([50, 100, 150, 200, 125]),
         "large": batch([4000, 6000, 8000, 5000, 10000]),
         "mixed": batch([8000, 50, 4000, 100, 125, 2000, 6000, 150])}
    s = [dict(id=0, arrival=0.0, bytes=12_000_000, mi=2400)]
    s += [dict(id=i, arrival=max(0, i - 4) * 0.05, bytes=1_000_000, mi=100) for i in range(1, 65)]
    w["stream"] = s
    return w

# ---- policies -----------------------------------------------------------------
def simulate(jobs, policy, threshold=2.0):
    pending = sorted(jobs, key=lambda j: (j["arrival"], j["id"]))
    rr = {}
    if policy == "ROUND_ROBIN":
        for k, j in enumerate(pending):
            rr[j["id"]] = "AB"[k % 2]
    free_at = {"A": 0.0, "B": 0.0}
    timeline = []                       # dispatched, kept sorted by ready (stable)
    out = []
    epochs = sorted({j["arrival"] for j in jobs})
    heap = list(epochs); heapq.heapify(heap)
    seen = set()

    def predict(job, link, now):
        ready = now + tr(job["bytes"], link)
        cpu_free = 0.0
        for d in timeline:
            if d["ready"] > ready + EPS:
                break
            cpu_free = max(cpu_free, d["ready"]) + d["mi"] / MIPS
        return ready, max(cpu_free, ready) + job["mi"] / MIPS

    def is_free(link, now):
        return free_at[link] <= now + EPS

    def choose(now):
        arrived = [j for j in pending if j["arrival"] <= now + EPS]
        if not arrived:
            return None
        if policy == "ROUND_ROBIN":
            for j in arrived:
                if is_free(rr[j["id"]], now):
                    r, pf = predict(j, rr[j["id"]], now)
                    return (j, rr[j["id"]], r, pf, False)
            return None
        prio = policy == "AGING" and now - arrived[0]["arrival"] + EPS >= threshold
        cands = arrived[:1] if prio else arrived
        best = None
        for j in cands:
            for link in "AB":
                if not is_free(link, now):
                    continue
                r, pf = predict(j, link, now)
                c = (j, link, r, pf, prio)
                if best is None or pf < best[3] - EPS or (abs(pf - best[3]) <= EPS and r < best[2] - EPS):
                    best = c
        return best

    while heap:
        now = heapq.heappop(heap)
        key = round(now, 12)
        while True:
            c = choose(now)
            if c is None:
                break
            j, link, r, pf, prio = c
            pending.remove(j)
            free_at[link] = now + tx(j["bytes"], link)
            heapq.heappush(heap, free_at[link])
            d = dict(id=j["id"], arrival=j["arrival"], bytes=j["bytes"], mi=j["mi"], link=link,
                     start=now, ready=r, pred=pf, prio=prio)
            timeline.append(d); timeline.sort(key=lambda x: x["ready"])
            out.append(d)
    assert not pending
    # nominal analytic execution: single core, FIFO by arrival at the datacenter.
    # CloudSim stores link latency as float32 (DelayMatrix_Float), which decides exact ties.
    import numpy as np
    for k, d in enumerate(out):
        d["dc_arrival"] = (d["start"] + tx(d["bytes"], d["link"])) + float(np.float32(LINKS[d["link"]][1]))
        d["seq"] = k
    cpu = 0.0
    for d in sorted(out, key=lambda x: (x["dc_arrival"], x["start"] + tx(x["bytes"], x["link"]), x["seq"])):
        d["cpu_start"] = max(cpu, d["ready"]); d["finish"] = d["cpu_start"] + d["mi"] / MIPS
        cpu = d["finish"]
    return {d["id"]: d for d in out}

# ---- comparison against the checked-in CSV --------------------------------------
def load(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

def main(results_dir):
    rows = load(f"{results_dir}/tasks.csv")
    summ = load(f"{results_dir}/summary.csv")
    by_run = defaultdict(list)
    for r in rows:
        by_run[(r["scenario"], r["policy"])].append(r)
    W = workloads()
    worst = defaultdict(float)
    decisions = 0
    for (sc, pol), rs in by_run.items():
        oracle = simulate(W[sc], pol, 2.0)
        assert len(rs) == len(W[sc]) == len(oracle), (sc, pol)
        spec = {j["id"]: j for j in W[sc]}
        for r in rs:
            i = int(r["id"]); o = oracle[i]; j = spec[i]
            # inputs
            assert abs(float(r["arrival_s"]) - j["arrival"]) < 1e-6 and int(r["bytes"]) == j["bytes"] and int(r["mi"]) == j["mi"]
            # decisions
            assert r["link"] == o["link"], (sc, pol, i, r["link"], o["link"])
            assert (r["priority"] == "true") == o["prio"], (sc, pol, i)
            for k_csv, k_or in (("dispatch_s", "start"), ("predicted_finish_s", "pred"), ("received_s", "ready")):
                e = abs(float(r[k_csv]) - o[k_or]); worst[k_csv] = max(worst[k_csv], e)
                assert e < 2e-6, (sc, pol, i, k_csv, r[k_csv], o[k_or])
            # timing vs nominal analytic model (CloudSim floors remaining work to whole MI)
            for k_csv, k_or in (("cpu_start_s", "cpu_start"), ("finish_s", "finish")):
                worst[k_csv] = max(worst[k_csv], abs(float(r[k_csv]) - o[k_or]))
            # identities
            tx_ = tx(j["bytes"], r["link"])
            assert abs(float(r["transmission_s"]) - tx_) < 2e-6
            comp = float(r["link_wait_s"]) + float(r["transfer_s"]) + float(r["cpu_wait_s"]) + float(r["cpu_s"])
            assert abs(comp - float(r["completion_s"])) < 5e-6
            decisions += 1
        # CPU execution order == FIFO order of arrival at the datacenter
        csv_order = [int(r["id"]) for r in sorted(rs, key=lambda r: float(r["cpu_start_s"]))]
        or_order = [d["id"] for d in sorted(oracle.values(), key=lambda d: (d["dc_arrival"], d["start"] + tx(d["bytes"], d["link"]), d["seq"]))]
        assert csv_order == or_order, (sc, pol)
    # summary.csv recomputed from tasks.csv
    for s in summ:
        rs = by_run[(s["scenario"], s["policy"])]
        f = lambda k: [float(r[k]) for r in rs]
        mean = lambda xs: sum(xs) / len(xs)
        checks = {"count": len(rs), "mean_link_wait_s": mean(f("link_wait_s")), "max_link_wait_s": max(f("link_wait_s")),
                  "mean_transfer_s": mean(f("transfer_s")), "mean_cpu_wait_s": mean(f("cpu_wait_s")),
                  "mean_cpu_s": mean(f("cpu_s")), "mean_completion_s": mean(f("completion_s")),
                  "makespan_s": max(f("finish_s")), "priority_count": sum(r["priority"] == "true" for r in rs)}
        for k, v in checks.items():
            assert abs(float(s[k]) - v) < 1e-5, (s["scenario"], s["policy"], k, s[k], v)
    print(f"runs: {len(by_run)}   decisions checked: {decisions}")
    for k, v in worst.items():
        print(f"  max |CSV - oracle| {k:20s} = {v:.6f} s")
    print("ALL ORACLE CHECKS PASSED")

if __name__ == "__main__":
    main(sys.argv[1])
