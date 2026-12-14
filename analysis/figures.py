"""Figures for the CloudSim Lab 2 report (Albanian labels).

Reads results/tasks.csv, results/summary.csv and results/threshold-sweep.csv and writes a
vector PDF and a 300-dpi PNG of every figure to docs/figurat/. The three policies use the
first three slots of a validated categorical palette; the report tables carry every value.

    python analysis/figures.py [--root PROJECT] [--out DIR] [--only NAME ...]
"""
import argparse, csv, math
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MultipleLocator, MaxNLocator
import oracle, metrics

# ----------------------------------------------------------------------------- style
INK, INK2, GRID, AXIS, SURF = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
S = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
POLICIES = ["ROUND_ROBIN", "BANDWIDTH", "AGING"]
PNAME = {"ROUND_ROBIN": "RR", "BANDWIDTH": "BA-EFT", "AGING": "BA-EFT + aging"}
PCOL = {"ROUND_ROBIN": S[0], "BANDWIDTH": S[1], "AGING": S[2]}
SCEN = ["small", "large", "mixed", "stream"]
SNAME = {"small": "Të vegjël", "large": "Të mëdhenj", "mixed": "Të përzier", "stream": "Fluks i vazhdueshëm"}
SHORT = {"small": "Të vegjël", "large": "Të mëdhenj", "mixed": "Të përzier", "stream": "Fluksi"}
NET, NET_L, CPU, CPU_L = "#6a4ce2", "#b5a6f1", "#008a17", "#80c48b"
WIDTH = 6.3  # inches; the report text block is 6.38 in wide

plt.rcParams.update({
    "font.family": ["Segoe UI", "Segoe UI Symbol", "DejaVu Sans"], "font.size": 8.5,
    "axes.titlesize": 9, "axes.labelsize": 8.5,
    "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.edgecolor": AXIS, "axes.linewidth": 0.8, "xtick.major.size": 0, "ytick.major.size": 0,
    "xtick.major.pad": 4, "ytick.major.pad": 4,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.75, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.fontsize": 8, "legend.handlelength": 1.2,
    "pdf.fonttype": 42, "ps.fonttype": 42, "mathtext.fontset": "stixsans",
    "savefig.dpi": 300, "figure.dpi": 100,
})

def dec(x, d=2):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")

def comma(d):
    return FuncFormatter(lambda v, _: dec(v, d))

def save(fig, out, name):
    for ext in ("pdf", "png"):
        fig.savefig(out / f"{name}.{ext}", facecolor=SURF, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)

def _scale(ax):
    fig = ax.figure
    bb = ax.get_position()
    w_pt, h_pt = bb.width * fig.get_figwidth() * 72, bb.height * fig.get_figheight() * 72
    return np.diff(ax.get_xlim())[0] / w_pt, np.diff(ax.get_ylim())[0] / h_pt

def rounded_bar(ax, base, length, center, thick, color, vertical=True, r_pt=2.2, gap_pt=0.0, zorder=3):
    """Bar from base to base+length with a rounded data-end and a square baseline (data units)."""
    xr, yr = _scale(ax)
    lr, tr = (yr, xr) if vertical else (xr, yr)
    end = base + length - gap_pt * lr
    if end <= base:
        return
    rl, rt = min(r_pt * lr, end - base), min(r_pt * tr, thick / 2)
    k = 0.5523
    a, b = center - thick / 2, center + thick / 2
    pts = [(a, base), (a, end - rl), (a, end - rl + k * rl), (a + rt - k * rt, end), (a + rt, end),
           (b - rt, end), (b - rt + k * rt, end), (b, end - rl + k * rl), (b, end - rl), (b, base), (a, base)]
    codes = [MPath.MOVETO, MPath.LINETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4, MPath.LINETO,
             MPath.CURVE4, MPath.CURVE4, MPath.CURVE4, MPath.LINETO, MPath.CLOSEPOLY]
    if not vertical:
        pts = [(y, x) for x, y in pts]
    ax.add_patch(PathPatch(MPath(pts, codes), facecolor=color, edgecolor="none", zorder=zorder))

def handles(items, kind="patch"):
    out = []
    for label, color in items:
        if kind == "line":
            out.append(Line2D([], [], color=color, lw=2, label=label))
        else:
            out.append(Rectangle((0, 0), 1, 1, facecolor=color, edgecolor="none", label=label))
    return out

def panel_title(ax, text):
    ax.set_title(text, loc="left", fontsize=8.5, color=INK, fontweight="semibold", pad=4)

# ----------------------------------------------------------------------------- data
def load_summary(path):
    keep = ("scenario", "policy", "threshold_s")
    with open(path, newline="") as f:
        return {(r["scenario"], r["policy"]): {k: (v if k in keep else float(v)) for k, v in r.items()}
                for r in csv.DictReader(f)}

def load_sweep(path):
    out = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            out[r["scenario"]].append({k: (v if k in ("scenario", "policy") else float(v)) for k, v in r.items()})
    return out

def overtaken(rows):
    disp = {r["id"]: k for k, r in enumerate(sorted(rows, key=lambda r: r["dispatch_s"]))}
    cpu = {r["id"]: k for k, r in enumerate(sorted(rows, key=lambda r: r["cpu_start_s"]))}
    return {r["id"] for r in rows if any(disp[q["id"]] > disp[r["id"]] and cpu[q["id"]] < cpu[r["id"]] for q in rows)}

# ----------------------------------------------------------------------------- fig 2: break-even
def fig_breakeven(W, out):
    fig = plt.figure(figsize=(WIDTH, 2.45))
    ax = fig.add_axes([0.075, 0.2, 0.58, 0.64])
    s = np.logspace(np.log10(30e3), np.log10(14e6), 400)
    for l, col in (("A", S[0]), ("B", S[1])):
        ax.plot(s / 1e3, [oracle.tr(x, l) for x in s], color=col, lw=2, solid_capstyle="round")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.axvline(250, color=INK2, lw=1.1, ls=(0, (4, 3)), zorder=1)
    ax.text(270, 4.2, "S* = 250 kB", fontsize=7.2, color=INK2, va="center")
    ax.set_xlim(30, 14000); ax.set_ylim(0.015, 8)
    ax.set_xticks([50, 100, 250, 1000, 4000, 12000], ["50 kB", "100 kB", "250 kB", "1 MB", "4 MB", "12 MB"])
    ax.set_yticks([0.02, 0.05, 0.1, 0.25, 0.5, 1, 2, 5], ["0,02", "0,05", "0,1", "0,25", "0,5", "1", "2", "5"])
    ax.minorticks_off()
    ax.set_xlabel("Madhësia e skedarit hyrës S (shkallë logaritmike)")
    ax.set_ylabel(r"$D_{\ell}(S) = \tau_{\ell} + \lambda_{\ell}$  (s)")
    sizes = sorted({j["bytes"] for sc in W.values() for j in sc})
    ax.scatter([x / 1e3 for x in sizes], [0.0175] * len(sizes), marker="|", s=36, color=INK2, lw=1, zorder=4)
    ax.text(1150, 0.0235, "madhësitë e skedarëve në ngarkesa", fontsize=6.4, color=INK2, va="bottom")
    ax.legend(handles=handles([("Lidhja A  (20 Mb/s, 10 ms)", S[0]), ("Lidhja B  (100 Mb/s, 90 ms)", S[1])], "line"),
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, borderaxespad=0.2)
    ax2 = fig.add_axes([0.765, 0.2, 0.2, 0.64])
    share = [sum(oracle.tr(j["bytes"], "A") < oracle.tr(j["bytes"], "B") for j in W[sc]) / len(W[sc]) for sc in SCEN]
    y = np.arange(len(SCEN))[::-1]
    ax2.set_xlim(0, 1); ax2.set_ylim(-0.6, len(SCEN) - 0.4)
    for yy, v in zip(y, share):
        if v > 0:
            rounded_bar(ax2, 0, v, yy, 0.46, S[0], vertical=False, r_pt=0)
        if v < 1:
            rounded_bar(ax2, v, 1 - v, yy, 0.46, S[1], vertical=False, r_pt=0)
        ax2.text(1.04, yy, f"{v * 100:.0f}%", va="center", fontsize=7, color=INK)
    ax2.set_yticks(y, [SHORT[s] for s in SCEN], fontsize=7.4)
    ax2.set_xticks([0, 0.5, 1], ["0", "50%", "100%"])
    ax2.grid(axis="y", visible=False)
    ax2.set_title("Punët ku A është më e shpejtë\n(kur të dyja lidhjet janë të lira)", fontsize=7.2, color=INK, loc="left", pad=3)
    save(fig, out, "fig02-pika-e-barazimit")

# ----------------------------------------------------------------------------- fig 6: decomposition
def fig_decomposition(summary, out):
    comps = [("mean_link_wait_s", "Pritja për lidhje  Wᴸ", NET_L), ("mean_transfer_s", "Transferimi  D = τ + λ", NET),
             ("mean_cpu_wait_s", "Pritja për CPU  Wᶜ", CPU_L), ("mean_cpu_s", "Ekzekutimi  p", CPU)]
    fig = plt.figure(figsize=(WIDTH, 2.95))
    ax = fig.add_axes([0.075, 0.21, 0.915, 0.65])
    xs, pos, centers = [], 0.0, []
    for sc in SCEN:
        start = pos
        for pol in POLICIES:
            xs.append((sc, pol, pos)); pos += 1
        centers.append(((start + pos - 1) / 2, SNAME[sc])); pos += 1.0
    ax.set_xlim(-0.6, pos - 1.4)
    top = max(summary[(sc, pol)]["mean_completion_s"] for sc, pol, _ in xs)
    ax.set_ylim(0, math.ceil(top / 2) * 2 + 0.5)
    ax.yaxis.set_major_locator(MultipleLocator(2)); ax.yaxis.set_major_formatter(comma(0))
    ax.grid(axis="x", visible=False)
    for sc, pol, x in xs:
        row, y = summary[(sc, pol)], 0.0
        for i, (key, _, col) in enumerate(comps):
            last = i == len(comps) - 1
            rounded_bar(ax, y, row[key], x, 0.62, col, r_pt=2.2 if last else 0.0, gap_pt=0 if last else 1.0)
            y += row[key]
        ax.text(x, y + 0.18, dec(row["mean_completion_s"], 2), ha="center", va="bottom", fontsize=7.4, color=INK)
    ax.set_xticks([x for _, _, x in xs], [PNAME[p].replace("BA-EFT + aging", "+ aging") for _, p, _ in xs], fontsize=7.4)
    for c, name in centers:
        ax.text(c, -0.2, name, transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=8.5,
                color=INK, fontweight="semibold")
    ax.set_ylabel(r"Koha mesatare e përfundimit $\bar{F}$ (s)")
    ax.legend(handles=handles([(n, c) for _, n, c in comps]), ncol=4, loc="lower left",
              bbox_to_anchor=(0, 1.02), borderaxespad=0, columnspacing=1.4)
    save(fig, out, "fig06-dekompozimi")

# ----------------------------------------------------------------------------- fig 7: ECDF
def fig_ecdf(runs, out):
    fig, axes = plt.subplots(1, 4, figsize=(WIDTH, 2.4), sharey=True)
    fig.subplots_adjust(left=0.075, right=0.99, bottom=0.21, top=0.79, wspace=0.2)
    for ax, sc in zip(axes, SCEN):
        hi = 0
        same = np.allclose(sorted(r["completion_s"] for r in runs[(sc, "BANDWIDTH")]),
                           sorted(r["completion_s"] for r in runs[(sc, "AGING")]))
        for pol in POLICIES:
            v = np.sort([r["completion_s"] for r in runs[(sc, pol)]])
            y = np.arange(1, len(v) + 1) / len(v)
            lw = 3.2 if (pol == "BANDWIDTH" and same) else 1.6
            ax.step(np.r_[0, v], np.r_[0, y], where="post", color=PCOL[pol], lw=lw, solid_joinstyle="round")
            hi = max(hi, v.max())
        if same:
            ax.text(0.97, 0.06, "BA-EFT ≡ + aging", transform=ax.transAxes, ha="right", fontsize=6.6, color=INK2)
        panel_title(ax, SNAME[sc])
        ax.set_xlim(0, hi * 1.04); ax.set_ylim(0, 1.02)
        ax.xaxis.set_major_locator(MaxNLocator(3, integer=True))
        ax.yaxis.set_major_locator(MultipleLocator(0.25))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(round(v * 100))}%"))
        ax.xaxis.set_major_formatter(comma(0))
        ax.axhline(0.95, color=INK2, lw=0.9, ls=(0, (4, 3)), zorder=1)
    axes[0].text(0.02, 0.94, "P95", transform=axes[0].get_yaxis_transform(), fontsize=6.6, color=INK2, va="top")
    axes[0].set_ylabel("Pjesa e punëve me F ≤ x")
    fig.supxlabel("Koha e përfundimit F (s)", fontsize=8.5, color=INK2, y=0.02)
    fig.legend(handles=handles([(PNAME[p], PCOL[p]) for p in POLICIES], "line"), ncol=3,
               loc="upper left", bbox_to_anchor=(0.07, 1.0))
    save(fig, out, "fig07-shperndarja")

# ----------------------------------------------------------------------------- fig 8: Gantt
def fig_gantt(runs, out, threshold=2.0):
    fig, axes = plt.subplots(2, 1, figsize=(WIDTH, 3.6), sharex=True)
    fig.subplots_adjust(left=0.105, right=0.99, bottom=0.11, top=0.87, hspace=0.42)
    lanes, hb = {"A": 2.4, "B": 1.2, "CPU": 0.0}, 0.56
    hl, other = S[0], "#c9ced6"
    for ax, pol in zip(axes, ["BANDWIDTH", "AGING"]):
        rows = runs[("stream", pol)]
        for r in rows:
            c, z = (hl, 4) if r["id"] == 0 else (other, 3)
            ax.add_patch(Rectangle((r["dispatch_s"], lanes[r["link"]] - hb / 2), r["transmission_s"], hb,
                                   facecolor=c, edgecolor=SURF, lw=0.5, zorder=z))
            ax.add_patch(Rectangle((r["cpu_start_s"], lanes["CPU"] - hb / 2), r["cpu_s"], hb,
                                   facecolor=c, edgecolor=SURF, lw=0.5, zorder=z))
        j0 = next(r for r in rows if r["id"] == 0)
        y = lanes[j0["link"]] + hb / 2 + 0.16
        ax.plot([j0["arrival_s"], j0["dispatch_s"]], [y, y], color=hl, lw=1.2, solid_capstyle="butt")
        ax.plot([j0["arrival_s"]] * 2, [y - 0.08, y + 0.08], color=hl, lw=1.2)
        ax.text((j0["arrival_s"] + j0["dispatch_s"]) / 2, y + 0.06, f"puna 0 pret {dec(j0['link_wait_s'], 2)} s",
                ha="center", va="bottom", fontsize=7, color=INK)
        ax.annotate("", xy=(j0["received_s"], lanes["CPU"] + hb / 2 + 0.02),
                    xytext=(j0["dispatch_s"] + j0["transmission_s"], lanes[j0["link"]] - hb / 2 - 0.02),
                    arrowprops=dict(arrowstyle="-|>", color=hl, lw=0.9, mutation_scale=7, shrinkA=0, shrinkB=0), zorder=5)
        ax.text(j0["cpu_start_s"] + j0["cpu_s"] / 2, lanes["CPU"] + hb / 2 + 0.06,
                f"F₀ = {dec(j0['completion_s'], 2)} s", ha="center", va="bottom", fontsize=7, color=INK)
        if pol == "AGING":
            ax.axvline(threshold, color=INK2, lw=1.1, ls=(0, (4, 3)), zorder=6)
            ax.text(threshold + 0.06, lanes["A"] + hb / 2 + 0.2, "θ = 2 s", fontsize=7, color=INK2, va="center")
        ax.set_yticks([lanes["A"], lanes["B"], lanes["CPU"]], ["Lidhja A\n20 Mb/s", "Lidhja B\n100 Mb/s", "CPU\n1 000 MIPS"], fontsize=7.2)
        ax.set_ylim(-0.45, 3.05)
        ax.grid(axis="y", visible=False)
        mean = np.mean([r["completion_s"] for r in rows]); wmax = max(r["link_wait_s"] for r in rows)
        ax.set_title(PNAME[pol] + r"   ·   $\bar{F}$ = " + dec(mean, 3) + r" s,   $W^{L}_{\max}$ = " + dec(wmax, 2) + " s",
                     loc="left", fontsize=8.5, color=INK, fontweight="semibold", pad=3)
    axes[1].set_xlim(0, 9.4)
    axes[1].xaxis.set_major_locator(MultipleLocator(1)); axes[1].xaxis.set_major_formatter(comma(0))
    axes[1].set_xlabel("Koha e simuluar (s)")
    fig.legend(handles=handles([("Puna 0  (12 MB, 2 400 MI)", hl), ("64 punë të shkurtra  (1 MB, 100 MI)", other)]),
               ncol=2, loc="upper left", bbox_to_anchor=(0.1, 1.0))
    save(fig, out, "fig08-gantt-fluksi")

# ----------------------------------------------------------------------------- fig 9: optimality gap
def gap_table(W):
    data = {}
    for sc in SCEN:
        jobs = W[sc]
        lbm, lbc = metrics.lb_mean_completion(jobs)[0], metrics.lb_makespan(jobs)[0]
        for pol in POLICIES:
            mean, span = metrics.nominal_values(jobs, pol)
            data[(sc, pol)] = (100 * (mean / lbm - 1), 100 * (span / lbc - 1), mean, span, lbm, lbc)
    return data

def fig_gap(out, W):
    data = gap_table(W)
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.35), sharey=True)
    fig.subplots_adjust(left=0.165, right=0.97, bottom=0.12, top=0.86, wspace=0.12)
    rows, heads = [], []
    y = 0.0
    for sc in SCEN:
        heads.append((sc, y)); y -= 0.95
        for pol in POLICIES:
            rows.append((sc, pol, y)); y -= 1
        y -= 0.25
    titles = [r"Koha mesatare e përfundimit  $\bar{F}$", r"Makespan  $C_{\max}$"]
    for k, ax in enumerate(axes):
        hi = max(data[(sc, p)][k] for sc in SCEN for p in POLICIES)
        ax.set_xlim(0, hi * 1.2); ax.set_ylim(y + 0.55, 0.45)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v)}%"))
        ax.xaxis.set_major_locator(MultipleLocator(50))
        ax.grid(axis="y", visible=False)
        for sc, pol, yy in rows:
            v = data[(sc, pol)][k]
            if v > 0.05:
                rounded_bar(ax, 0, v, yy, 0.7, PCOL[pol], vertical=False)
            else:
                ax.plot([0, 0], [yy - 0.35, yy + 0.35], color=PCOL[pol], lw=2.4, solid_capstyle="butt", zorder=4)
            ax.text(v + hi * 0.02, yy, f"{v:.1f}%".replace(".", ","), va="center", fontsize=6.8, color=INK)
        panel_title(ax, titles[k])
    axes[0].set_yticks([yy for *_, yy in rows], [PNAME[p] for _, p, _ in rows], fontsize=7)
    for sc, yy in heads:
        axes[0].text(-0.035, yy - 0.1, SNAME[sc], transform=axes[0].get_yaxis_transform(), ha="right", va="center",
                     fontsize=7.6, color=INK, fontweight="semibold")
    fig.supxlabel("Largësia nga kufiri i poshtëm (%)  —  0% do të thotë optimum i provuar", fontsize=8, color=INK2, y=0.01)
    fig.legend(handles=handles([(PNAME[p], PCOL[p]) for p in POLICIES]), ncol=3, loc="upper left", bbox_to_anchor=(0.16, 1.0))
    save(fig, out, "fig09-hendeku")

# ----------------------------------------------------------------------------- fig 10: sensitivity
def pareto(points):
    pts = sorted(points)
    front, best = [], math.inf
    for x, y in pts:
        if y < best - 1e-12:
            front.append((x, y)); best = y
    return front

def fig_pareto(sweep, summary, out):
    fig, axes = plt.subplots(1, 3, figsize=(WIDTH, 2.6))
    fig.subplots_adjust(left=0.075, right=0.99, bottom=0.2, top=0.77, wspace=0.32)
    for ax, sc in zip(axes, ["stream", "large", "mixed"]):
        pts = sorted(sweep[sc], key=lambda r: r["threshold_s"])
        bw = summary[(sc, "BANDWIDTH")]
        allpts = [(p["max_link_wait_s"], p["mean_completion_s"]) for p in pts] + [(bw["max_link_wait_s"], bw["mean_completion_s"])]
        front = pareto(allpts)
        fx, fy = zip(*front)
        ax.step(fx + (fx[-1] * 1.5,), fy + (fy[-1],), where="post", color=INK2, lw=0.9, ls=(0, (3, 2)), zorder=2)
        x = [p["max_link_wait_s"] for p in pts]; y = [p["mean_completion_s"] for p in pts]
        ax.scatter(x, y, s=24, color=PCOL["AGING"], edgecolor=SURF, linewidth=1.2, zorder=4)
        ax.scatter([bw["max_link_wait_s"]], [bw["mean_completion_s"]], s=36, marker="D", color=PCOL["BANDWIDTH"],
                   edgecolor=SURF, linewidth=1.2, zorder=5)
        if sc == "stream":
            for p in pts:
                t = p["threshold_s"]
                xy = (p["max_link_wait_s"], p["mean_completion_s"])
                if t in (0.25, 1.0):
                    ax.annotate("θ = " + dec(t, 2 if t == 0.25 else 0), xy, xytext=(6, 0), textcoords="offset points",
                                fontsize=6.6, color=INK2, va="center")
                elif t == 2.0:
                    ax.annotate("θ = 2", xy, xytext=(4, -6), textcoords="offset points",
                                fontsize=6.6, color=INK2, ha="left", va="top")
                elif t in (3.0, 4.0):
                    ax.annotate("θ = " + dec(t, 0), xy, xytext=(-4, -5), textcoords="offset points",
                                fontsize=6.6, color=INK2, ha="right", va="top")
        panel_title(ax, SNAME[sc])
        xs, ys = [a for a, _ in allpts], [b for _, b in allpts]
        dx, dy = (max(xs) - min(xs)) or 1, (max(ys) - min(ys)) or 1
        ax.set_xlim(min(xs) - 0.12 * dx, max(xs) + 0.25 * dx); ax.set_ylim(min(ys) - 0.15 * dy, max(ys) + 0.15 * dy)
        xstep, ystep, yd = {"stream": (0.5, 0.5, 1), "large": (0.2, 0.1, 1), "mixed": (0.1, 0.05, 2)}[sc]
        ax.xaxis.set_major_locator(MultipleLocator(xstep)); ax.yaxis.set_major_locator(MultipleLocator(ystep))
        ax.xaxis.set_major_formatter(comma(1)); ax.yaxis.set_major_formatter(comma(yd))
    axes[0].set_ylabel(r"$\bar{F}$ (s)")
    fig.supxlabel(r"Pritja maksimale për lidhje  $W^{L}_{\max}$ (s)", fontsize=8.5, color=INK2, y=0.02)
    h = [Line2D([], [], color=PCOL["AGING"], marker="o", lw=0, markersize=5.5, markeredgecolor=SURF, label="BA-EFT + aging, θ = 0,25 … 10 s"),
         Line2D([], [], color=PCOL["BANDWIDTH"], marker="D", lw=0, markersize=5, markeredgecolor=SURF, label="BA-EFT (θ → ∞)"),
         Line2D([], [], color=INK2, lw=0.9, ls=(0, (3, 2)), label="kufiri i Paretos")]
    fig.legend(handles=h, ncol=3, loc="upper left", bbox_to_anchor=(0.07, 1.0))
    save(fig, out, "fig10-ndjeshmeria")

# ----------------------------------------------------------------------------- fig 11: prediction
def fig_prediction(runs, out):
    fig, axes = plt.subplots(1, 4, figsize=(WIDTH, 2.3))
    fig.subplots_adjust(left=0.075, right=0.99, bottom=0.21, top=0.79, wspace=0.3)
    for ax, sc in zip(axes, SCEN):
        rows = runs[(sc, "BANDWIDTH")]
        over = overtaken(rows)
        hi = max(max(r["finish_s"], r["predicted_finish_s"]) for r in rows) * 1.05
        ax.plot([0, hi], [0, hi], color=AXIS, lw=0.9, zorder=1)
        for flag, col, mk, size in ((False, S[0], "o", 16), (True, S[1], "^", 22)):
            pts = [(r["predicted_finish_s"], r["finish_s"]) for r in rows if (r["id"] in over) == flag]
            if pts:
                px, py = zip(*pts)
                ax.scatter(px, py, s=size, marker=mk, color=col, edgecolor=SURF, linewidth=0.8, zorder=3)
        ax.set_xlim(0, hi); ax.set_ylim(0, hi); ax.set_aspect("equal")
        step = 5 if hi > 10 else 2
        for axis in (ax.xaxis, ax.yaxis):
            axis.set_major_locator(MultipleLocator(step)); axis.set_major_formatter(comma(0))
        panel_title(ax, SNAME[sc])
        ax.text(0.97, 0.04, f"{len(over)}/{len(rows)} të parakaluara", transform=ax.transAxes, ha="right", fontsize=6.4, color=INK2)
    axes[0].set_ylabel("Përfundimi i matur C (s)")
    fig.supxlabel("Përfundimi i parashikuar Ĉ në çastin e dërgimit (s)  ·  politika BA-EFT", fontsize=8.5, color=INK2, y=0.02)
    h = [Line2D([], [], color=S[0], marker="o", lw=0, markersize=5, markeredgecolor=SURF, label="pa parakalim"),
         Line2D([], [], color=S[1], marker="^", lw=0, markersize=5.5, markeredgecolor=SURF, label="e parakaluar nga një dërgim i mëvonshëm")]
    fig.legend(handles=h, ncol=2, loc="upper left", bbox_to_anchor=(0.07, 1.0))
    save(fig, out, "fig11-parashikimi")

# ----------------------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    p.add_argument("--out")
    p.add_argument("--only", nargs="*")
    a = p.parse_args()
    root = Path(a.root)
    out = Path(a.out) if a.out else root / "docs" / "figurat"
    out.mkdir(parents=True, exist_ok=True)
    runs = metrics.load_tasks(str(root / "results" / "tasks.csv"))
    summary = load_summary(root / "results" / "summary.csv")
    sweep = load_sweep(root / "results" / "threshold-sweep.csv")
    W = oracle.workloads()
    import diagrams
    jobs = dict(diagrams.JOBS(out))
    jobs.update({
        "breakeven": lambda: fig_breakeven(W, out),
        "decomposition": lambda: fig_decomposition(summary, out),
        "ecdf": lambda: fig_ecdf(runs, out),
        "gantt": lambda: fig_gantt(runs, out),
        "gap": lambda: fig_gap(out, W),
        "pareto": lambda: fig_pareto(sweep, summary, out),
        "prediction": lambda: fig_prediction(runs, out),
    })
    for name, fn in jobs.items():
        if not a.only or name in a.only:
            fn()
            print("wrote", name)

if __name__ == "__main__":
    main()
