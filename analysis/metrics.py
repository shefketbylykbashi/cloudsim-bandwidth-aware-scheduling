"""Derived metrics and analytical lower bounds for the CloudSim Lab 2 results."""
import csv, heapq, math, sys
from collections import defaultdict
import numpy as np
from scipy.optimize import linear_sum_assignment
import oracle

LINKS = oracle.LINKS
MIPS = oracle.MIPS

def load_tasks(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in list(r):
            if k.endswith("_s") or k in ("mbps",):
                r[k] = float(r[k])
        r["id"] = int(r["id"]); r["bytes"] = int(r["bytes"]); r["mi"] = int(r["mi"])
        r["priority"] = r["priority"] == "true"
    runs = defaultdict(list)
    for r in rows:
        runs[(r["scenario"], r["policy"])].append(r)
    return runs

def ideal(j):
    """Response time of job j alone in the system (best link, idle CPU)."""
    return min(oracle.tr(j["bytes"], l) for l in LINKS) + j["mi"] / MIPS

# ------------------------------------------------------------------ lower bounds
def lb_makespan(jobs):
    p = {j["id"]: j["mi"] / MIPS for j in jobs}
    r = sorted((j["arrival"] + min(oracle.tr(j["bytes"], l) for l in LINKS), j["id"]) for j in jobs)
    # 1|r_j|Cmax: earliest-release-date order is optimal
    t = 0.0
    for rel, i in r:
        t = max(t, rel) + p[i]
    lb_cpu = t
    # network: exact two-link partition (sizes are whole kB) + shortest CPU tail
    kb = [j["bytes"] // 1000 for j in jobs]
    assert all(j["bytes"] % 1000 == 0 for j in jobs)
    total = sum(kb)
    reach = 1
    for s in kb:
        reach |= reach << s
    best = math.inf
    for sa in range(total + 1):
        if reach >> sa & 1:
            ta = 0 if sa == 0 else sa * 1000 * 8 / (LINKS["A"][0] * 1e6) + LINKS["A"][1]
            sb = total - sa
            tb = 0 if sb == 0 else sb * 1000 * 8 / (LINKS["B"][0] * 1e6) + LINKS["B"][1]
            best = min(best, max(ta, tb))
    lb_net = best + min(p.values())
    return max(lb_cpu, lb_net), lb_cpu, lb_net

def srpt_sum_completion(releases, proc):
    """Optimal sum of completion times for 1|r_j,pmtn|sum C_j (SRPT, Schrage 1968)."""
    events = sorted(zip(releases, proc))
    t, i, heap, total, n = 0.0, 0, [], 0.0, len(events)
    while i < n or heap:
        if not heap:
            t = max(t, events[i][0])
        while i < n and events[i][0] <= t + 1e-12:
            heapq.heappush(heap, events[i][1]); i += 1
        rem = heapq.heappop(heap)
        nxt = events[i][0] if i < n else math.inf
        if t + rem <= nxt + 1e-12:
            t += rem; total += t
        else:
            heapq.heappush(heap, rem - (nxt - t)); t = nxt
    return total

def network_sum_delivery(jobs):
    """Optimal sum of input-delivery times on the two links, arrivals relaxed to 0.

    Q||sum C_j with a per-link additive latency is an assignment problem: the job in the
    k-th position from the end of link l contributes k * tau_jl + lambda_l.
    """
    n = len(jobs)
    cols = [(l, k) for l in LINKS for k in range(1, n + 1)]
    cost = np.empty((n, len(cols)))
    for a, j in enumerate(jobs):
        for b, (l, k) in enumerate(cols):
            cost[a, b] = k * oracle.tx(j["bytes"], l) + LINKS[l][1]
    ri, ci = linear_sum_assignment(cost)
    return cost[ri, ci].sum()

def lb_mean_completion(jobs):
    n = len(jobs)
    rel = [j["arrival"] + min(oracle.tr(j["bytes"], l) for l in LINKS) for j in jobs]
    proc = [j["mi"] / MIPS for j in jobs]
    sum_a = sum(j["arrival"] for j in jobs)
    lb1 = (srpt_sum_completion(rel, proc) - sum_a) / n
    lb2 = (network_sum_delivery(jobs) + sum(proc) - sum_a) / n
    return max(lb1, lb2), lb1, lb2

# ------------------------------------------------------------------ run metrics
def run_metrics(rows):
    n = len(rows)
    comp = np.array([r["completion_s"] for r in rows])
    slow = np.array([r["completion_s"] / ideal(r) for r in rows])
    jain = slow.sum() ** 2 / (n * (slow ** 2).sum())
    span = max(r["finish_s"] for r in rows)
    busy = {l: sum(r["transmission_s"] for r in rows if r["link"] == l) for l in LINKS}
    bytes_b = sum(r["bytes"] for r in rows if r["link"] == "B") / sum(r["bytes"] for r in rows)
    # overtaking: a job dispatched later reaches the CPU earlier
    seq = sorted(rows, key=lambda r: (r["dispatch_s"],))
    order_cpu = {r["id"]: k for k, r in enumerate(sorted(rows, key=lambda r: r["cpu_start_s"]))}
    disp_rank = {r["id"]: k for k, r in enumerate(sorted(rows, key=lambda r: r["dispatch_s"]))}
    overtaken = 0
    for r in rows:
        if any(disp_rank[q["id"]] > disp_rank[r["id"]] and order_cpu[q["id"]] < order_cpu[r["id"]] for q in rows):
            overtaken += 1
    err = np.array([r["finish_s"] - r["predicted_finish_s"] for r in rows])
    return dict(
        n=n, mean=comp.mean(), p50=float(np.percentile(comp, 50)), p95=float(np.percentile(comp, 95)),
        max=comp.max(), makespan=span, mean_slow=slow.mean(), max_slow=slow.max(), jain=jain,
        util_A=busy["A"] / span, util_B=busy["B"] / span, cpu_util=sum(r["cpu_s"] for r in rows) / span,
        bytes_B=bytes_b, jobs_B=sum(r["link"] == "B" for r in rows) / n,
        overtaken=overtaken, mae=np.abs(err).mean(), max_err=err.max(), min_err=err.min(),
        exact=(np.abs(err) <= 0.03).mean(),
    )

def nominal_values(jobs, policy, threshold=2.0):
    o = oracle.simulate(jobs, policy, threshold)
    mean = sum(d["finish"] - d["arrival"] for d in o.values()) / len(o)
    span = max(d["finish"] for d in o.values())
    return mean, span

if __name__ == "__main__":
    runs = load_tasks(sys.argv[1])
    W = oracle.workloads()
    print(f"{'scenario':8s} {'policy':12s} {'mean':>7s} {'p50':>7s} {'p95':>7s} {'max':>7s} {'span':>7s} "
          f"{'slow':>6s} {'maxSl':>6s} {'Jain':>5s} {'uA':>5s} {'uB':>5s} {'cpu':>5s} {'byB':>5s} {'jB':>5s} "
          f"{'ovt':>4s} {'MAE':>6s} {'maxE':>6s} {'minE':>7s} {'<=30ms':>6s}")
    for (sc, pol), rows in runs.items():
        m = run_metrics(rows)
        print(f"{sc:8s} {pol:12s} {m['mean']:7.3f} {m['p50']:7.3f} {m['p95']:7.3f} {m['max']:7.3f} {m['makespan']:7.3f} "
              f"{m['mean_slow']:6.2f} {m['max_slow']:6.2f} {m['jain']:5.3f} {m['util_A']:5.2f} {m['util_B']:5.2f} "
              f"{m['cpu_util']:5.2f} {m['bytes_B']:5.2f} {m['jobs_B']:5.2f} {m['overtaken']:4d} {m['mae']:6.3f} "
              f"{m['max_err']:6.3f} {m['min_err']:7.3f} {m['exact']:6.2f}")
    print()
    print(f"{'scenario':8s} {'LB_Cmax':>8s} {'(cpu':>7s} {'net)':>7s} {'LB_mean':>8s} {'(srpt':>7s} {'net)':>7s}  "
          "nominal mean / span per policy, gap% vs LB")
    for sc, jobs in W.items():
        lbc, lc, ln = lb_makespan(jobs)
        lbm, l1, l2 = lb_mean_completion(jobs)
        parts = []
        for pol in ("ROUND_ROBIN", "BANDWIDTH", "AGING"):
            mean, span = nominal_values(jobs, pol)
            parts.append(f"{pol[:2]}: {mean:6.3f} ({100*(mean/lbm-1):5.1f}%) / {span:6.3f} ({100*(span/lbc-1):5.1f}%)")
        print(f"{sc:8s} {lbc:8.3f} {lc:7.3f} {ln:7.3f} {lbm:8.3f} {l1:7.3f} {l2:7.3f}  " + " | ".join(parts))
