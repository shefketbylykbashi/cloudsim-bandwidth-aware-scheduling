"""Architecture, model, flowchart and sequence diagrams for the report (Albanian labels)."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon, Rectangle, Circle
import figures as F

INK, INK2, SURF = F.INK, F.INK2, F.SURF
UP_FC, UP_EC = "#f3f5f7", "#9aa5b1"          # upstream CloudSim
EXT_FC, EXT_EC = "#e9f2fd", "#257de0"        # lab12 extension (slot-1 tint)
OUT_FC = "#ffffff"
BAND = "#fafafa"
FLOW = "#257de0"
NET, NET_L, CPU, CPU_L = F.NET, F.NET_L, F.CPU, F.CPU_L
DEC_FC, DEC_EC = "#fff8e6", "#c99700"

def canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.set_aspect("equal"); ax.axis("off")
    return fig, ax

def box(ax, x, y, w, h, title, lines=(), kind="up", tfs=7.6, fs=6.6, title_top=False, lh=0.14):
    fc, ec = {"up": (UP_FC, UP_EC), "ext": (EXT_FC, EXT_EC), "out": (OUT_FC, UP_EC)}[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.05", fc=fc, ec=ec, lw=0.9, zorder=2))
    if title_top:
        top = y + h - 0.07
    else:
        block = 0.13 + lh * len(lines)
        top = y + h / 2 + block / 2 + 0.01
    ax.text(x + w / 2, top, title, ha="center", va="top", fontsize=tfs, fontweight="semibold", color=INK, zorder=3)
    for k, line in enumerate(lines):
        ax.text(x + w / 2, top - 0.155 - lh * k, line, ha="center", va="top", fontsize=fs, color=INK2, zorder=3)

def arrow(ax, p, q, color=INK2, lw=0.9, ls="-", head=True, z=4, ms=7):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>" if head else "-", mutation_scale=ms, color=color, lw=lw,
                                 linestyle=ls, shrinkA=0, shrinkB=0, zorder=z))

def poly(ax, pts, color=INK2, lw=0.9, ls="-", head=True, z=4):
    for a, b in zip(pts[:-2], pts[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="projecting")
    arrow(ax, pts[-2], pts[-1], color=color, lw=lw, ls=ls, head=head, z=z)

def step(ax, x, y, n, r=0.083):
    ax.add_patch(Circle((x, y), r, fc=FLOW, ec=SURF, lw=1.2, zorder=6))
    ax.text(x, y - 0.004, str(n), ha="center", va="center", fontsize=6.3, color="white", fontweight="bold", zorder=7)

def band(ax, y, h, x0, x1, label, sub, fc=BAND):
    ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=fc, ec="#e1e5ea", lw=0.7, zorder=0))
    ax.text(x0 + 0.08, y + h / 2 + 0.07, label, ha="left", va="center", fontsize=6.8, color=INK, fontweight="semibold", linespacing=1.15)
    ax.text(x0 + 0.08, y + h / 2 - 0.12 * (label.count("\n") + 1), sub, ha="left", va="top", fontsize=6.0, color=INK2)

# --------------------------------------------------------------------------- fig 4: logical architecture
def fig_architecture(out):
    W, H = 6.3, 5.6
    fig, ax = canvas(W, H)
    X1 = 6.0        # right edge of bands; the return path runs at X1 + 0.12
    L = 1.15        # content starts here (band labels on the left)
    bands = [(4.66, 0.86, "EKSPERIMENTI", "lab12 · kodi i përdoruesit", BAND),
             (3.04, 1.54, "POLITIKA E\nPLANIFIKIMIT", "lab12 · kontributi", "#f4f8fe"),
             (2.26, 0.7, "RRJETI", "CloudSim", BAND),
             (1.04, 1.14, "BURIMET E\nCLOUD-IT", "CloudSim", BAND),
             (0.62 - 0.52, 0.86, "MOTORI DES", "CloudSim core", BAND)]
    for y, h, lab, sub, fc in bands:
        band(ax, y, h, 0.02, X1, lab, sub, fc)
    cw = X1 - L - 0.08   # content width
    # experiment layer
    box(ax, L, 4.75, 1.45, 0.68, "Workloads · Job", ["4 skenarë · 137 punë", "(aⱼ, Sⱼ, mⱼ) deterministike"], "ext")
    box(ax, L + 1.57, 4.75, 1.55, 0.68, "NetworkExample4", ["CloudSim.init(…, 10⁻⁶)", "krijon DC, Vm, brokerin"], "ext")
    box(ax, L + 3.24, 4.75, cw - 3.24, 0.68, "Results · Measurement", ["Wᴸ, D, Wᶜ, p, F, Ĉ", "tasks.csv · summary.csv"], "ext")
    # policy layer
    box(ax, L, 3.68, 1.5, 0.76, "SchedulingBroker", ["◁ DatacenterBroker", "DISPATCH · RETURN"], "ext")
    box(ax, L + 1.65, 3.68, 1.78, 0.76, "Scheduler", ["RR | BA-EFT | BA-EFT + aging", "vlerësuesi Ĉ · pragu θ · afatorja T"], "ext")
    box(ax, L + 3.58, 3.68, cw - 3.58, 0.76, "Link (enum)", ["A: 20 Mb/s, 10 ms", "B: 100 Mb/s, 90 ms"], "ext")
    box(ax, L, 3.12, 1.5, 0.42, "Ingress_A", ["◁ SimEntity · vonon τ"], "ext", tfs=7.1, fs=6.3)
    box(ax, L + 1.65, 3.12, 1.5, 0.42, "Ingress_B", ["◁ SimEntity · vonon τ"], "ext", tfs=7.1, fs=6.3)
    arrow(ax, (L + 1.5, 4.06), (L + 1.65, 4.06))
    arrow(ax, (L + 3.43, 4.06), (L + 3.58, 4.06), head=False, ls=(0, (2, 2)))
    # network layer
    box(ax, L, 2.34, 2.5, 0.54, "NetworkTopology", ["addLink(Ingressℓ, DC, Bℓ, λℓ) · Floyd–Warshall · float32"], "up", tfs=7.1, fs=6.1)
    box(ax, L + 2.65, 2.34, cw - 2.65, 0.54, "SimEntity.send", ["shton vetëm λ(src, dst); Bℓ nuk përdoret"], "up", tfs=7.1, fs=6.1)
    # cloud resources
    box(ax, L, 1.12, 1.3, 0.95, "Datacenter_0", ["x86 · Linux · Xen", "VmAllocation-", "PolicySimple"], "up", fs=6.2)
    box(ax, L + 1.42, 1.12, 1.5, 0.95, "Host_0", ["1 PE × 1 000 MIPS", "2 048 MB · 10⁶ MB", "VmSchedulerTimeShared"], "up", fs=6.2)
    box(ax, L + 3.04, 1.12, cw - 3.04, 0.95, "Vm_0", ["1 000 MIPS · 512 MB", "CloudletScheduler-", "SpaceShared (FIFO)"], "up", fs=6.2)
    # DES core
    box(ax, L, 0.2, 1.62, 0.62, "CloudSim", ["ora · FutureQueue · DeferredQueue"], "up", tfs=7.1, fs=6.1)
    box(ax, L + 1.74, 0.2, 1.55, 0.62, "SimEntity · SimEvent", ["processEvent · schedule · send"], "up", tfs=7.1, fs=6.1)
    box(ax, L + 3.41, 0.2, cw - 3.41, 0.62, "CIS", ["regjistri i burimeve"], "up", tfs=7.1, fs=6.1)
    # runtime path
    blue = dict(color=FLOW, lw=1.3)
    arrow(ax, (L + 0.4, 3.68), (L + 0.4, 3.54), **blue)
    poly(ax, [(L + 1.15, 3.68), (L + 1.15, 3.61), (L + 2.2, 3.61), (L + 2.2, 3.54)], **blue)
    step(ax, L + 0.22, 3.61, 1)
    arrow(ax, (L + 0.4, 3.12), (L + 0.4, 2.88), **blue)
    arrow(ax, (L + 2.2, 3.12), (L + 2.2, 2.88), **blue)
    step(ax, L + 0.22, 3.0, 2)
    arrow(ax, (L + 2.5, 2.61), (L + 2.65, 2.61), **blue)
    poly(ax, [(L + 3.6, 2.34), (L + 3.6, 2.18), (L + 0.65, 2.18), (L + 0.65, 2.07)], **blue)
    step(ax, L + 1.05, 2.18, 3)
    arrow(ax, (L + 1.3, 1.6), (L + 1.42, 1.6), **blue)
    arrow(ax, (L + 2.92, 1.6), (L + 3.04, 1.6), **blue)
    step(ax, L + 3.04 + (cw - 3.04) / 2, 1.2, 4)
    xr = L - 0.1
    poly(ax, [(L, 1.3), (xr, 1.3), (xr, 3.85), (L, 3.85)], **blue)
    ax.text(xr - 0.05, 1.72, "CLOUDLET_RETURN", rotation=90, fontsize=5.8, color=FLOW, va="center", ha="right")
    step(ax, xr, 2.62, 5)
    poly(ax, [(L + 0.22, 4.44), (L + 0.22, 4.6), (L + 3.9, 4.6), (L + 3.9, 4.75)], **blue)
    step(ax, L + 3.4, 4.6, 6)
    # legend (two rows below the layers)
    fig.set_figheight(H + 0.62)
    ax.set_ylim(-0.62, H)
    x = 0.05
    for t, fc, ec in [("lab12 (zgjerimi i grupit)", EXT_FC, EXT_EC), ("CloudSim 7.0.1 (i pandryshuar)", UP_FC, UP_EC)]:
        ax.add_patch(FancyBboxPatch((x, -0.2), 0.2, 0.13, boxstyle="round,pad=0,rounding_size=0.02", fc=fc, ec=ec, lw=0.8))
        ax.text(x + 0.27, -0.135, t, fontsize=6.3, va="center", color=INK2); x += 1.75
    ax.plot([x, x + 0.22], [-0.135, -0.135], color=FLOW, lw=1.3)
    ax.text(x + 0.28, -0.135, "rruga e një pune gjatë ekzekutimit", fontsize=6.3, va="center", color=INK2)
    ax.text(0.05, -0.43, "1 DISPATCH → TRANSMITTED pas τ    2 sendNow(CLOUDLET_SUBMIT)    3 + λ nga matrica e vonesave    "
            "4 FIFO në Vm_0    5 CLOUDLET_RETURN    6 regjistrimi i matjes", fontsize=6.0, va="center", color=INK2)
    F.save(fig, out, "fig04-arkitektura")

# --------------------------------------------------------------------------- fig 1: topology + timing
def fig_topology_timing(out):
    W, H = 6.3, 4.22
    fig, ax = canvas(W, H)
    ax.text(0.05, H - 0.04, "(a) Topologjia e rrjetit dhe burimet", fontsize=8, fontweight="semibold", va="top")
    y0 = 2.05
    box(ax, 0.06, y0 + 0.28, 1.2, 1.05, "Brokeri", ["SchedulingBroker", "radha Q(t)", "Scheduler (Ĉ)"], "ext")
    box(ax, 1.78, y0 + 0.9, 1.15, 0.6, "Ingress_A", [r"τ = 8S / (20·10⁶)"], "ext")
    box(ax, 1.78, y0 + 0.1, 1.15, 0.6, "Ingress_B", [r"τ = 8S / (100·10⁶)"], "ext")
    box(ax, 4.28, y0 + 0.06, 1.98, 1.5, "Datacenter_0", [], "up", title_top=True)
    box(ax, 4.4, y0 + 0.15, 1.74, 1.08, "Host_0", ["1 PE · 1 000 MIPS · 2 048 MB"], "up", tfs=7, fs=6.0, title_top=True)
    box(ax, 4.52, y0 + 0.24, 1.5, 0.52, "Vm_0 · 1 000 MIPS", ["SpaceShared · FIFO"], "out", tfs=6.8, fs=6.0)
    c = dict(color=NET, lw=1.2)
    poly(ax, [(1.26, y0 + 0.95), (1.52, y0 + 0.95), (1.52, y0 + 1.2), (1.78, y0 + 1.2)], **c)
    poly(ax, [(1.26, y0 + 0.66), (1.52, y0 + 0.66), (1.52, y0 + 0.4), (1.78, y0 + 0.4)], **c)
    poly(ax, [(2.93, y0 + 1.2), (3.95, y0 + 1.2), (3.95, y0 + 0.95), (4.28, y0 + 0.95)], **c)
    poly(ax, [(2.93, y0 + 0.4), (3.95, y0 + 0.4), (3.95, y0 + 0.66), (4.28, y0 + 0.66)], **c)
    ax.text(3.44, y0 + 1.25, "A: 20 Mb/s\nλ = 10 ms", fontsize=6.3, color=INK, ha="center", va="bottom", linespacing=1.1)
    ax.text(3.44, y0 + 0.35, "B: 100 Mb/s\nλ = 90 ms", fontsize=6.3, color=INK, ha="center", va="top", linespacing=1.1)
    ax.text(1.52, y0 + 1.62, "serializimi τ\n(brokeri + Ingress)", fontsize=6.0, color=INK2, ha="center", va="bottom", linespacing=1.1)
    ax.text(3.44, y0 + 1.62, "përhapja λ\n(NetworkTopology)", fontsize=6.0, color=INK2, ha="center", va="bottom", linespacing=1.1)
    # (b) timing of one job
    ax.text(0.05, 1.78, "(b) Jetëgjatësia e punës j dhe dekompozimi i kohës së përfundimit", fontsize=8, fontweight="semibold", va="top")
    t = {"a": 0.5, "s": 1.6, "st": 2.75, "r": 3.25, "sig": 4.3, "C": 6.0}
    yb, hb = 0.66, 0.32
    segs = [("a", "s", NET_L, r"$W^{L}_{j}$ pritja për lidhje", INK), ("s", "st", NET, r"$\tau_{j\ell}$ transmetimi", "white"),
            ("st", "r", "#8f7ae8", r"$\lambda_{\ell}$", "white"), ("r", "sig", CPU_L, r"$W^{C}_{j}$ pritja për CPU", INK),
            ("sig", "C", CPU, r"$p_j = m_j / \mu$ ekzekutimi", "white")]
    for u, v, col, lab, tc in segs:
        ax.add_patch(Rectangle((t[u], yb), t[v] - t[u] - 0.025, hb, fc=col, ec="none", zorder=3))
        ax.text((t[u] + t[v]) / 2, yb + hb / 2, lab, fontsize=6.5, ha="center", va="center", color=tc, zorder=4)
    ax.plot([0.3, 6.2], [yb - 0.02, yb - 0.02], color="#c2c2c2", lw=0.8, zorder=1)
    marks = [("a", r"$a_j$", "mbërritja"), ("s", r"$s_j$", "dërgimi"), ("st", r"$s_j+\tau$", "lirohet ℓ"),
             ("r", r"$r_j$", "te DC"), ("sig", r"$\sigma_j$", "nis CPU"), ("C", r"$C_j$", "përfundon")]
    for k, sym, lab in marks:
        ax.plot([t[k], t[k]], [yb - 0.07, yb - 0.02], color=INK2, lw=0.8)
        ax.text(t[k], yb - 0.1, sym, fontsize=7, ha="center", va="top", color=INK)
        ax.text(t[k], yb - 0.29, lab, fontsize=6.0, ha="center", va="top", color=INK2)
    def bracket(x0, x1, y, text):
        ax.plot([x0, x0, x1, x1], [y - 0.05, y, y, y - 0.05], color=INK, lw=0.8)
        ax.text((x0 + x1) / 2, y + 0.03, text, fontsize=7, ha="center", va="bottom", color=INK)
    bracket(t["s"], t["r"] - 0.025, yb + hb + 0.09, r"$D_{j\ell} = \tau_{j\ell} + \lambda_{\ell}$")
    bracket(t["a"], t["C"] - 0.025, yb + hb + 0.42, r"$F_j = C_j - a_j = W^{L}_{j} + D_{j\ell} + W^{C}_{j} + p_j$")
    F.save(fig, out, "fig01-topologjia-dhe-modeli-kohor")

# --------------------------------------------------------------------------- fig 3: flowchart
def diamond(ax, cx, cy, w, h, text, fs=6.8):
    ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)],
                         closed=True, fc=DEC_FC, ec=DEC_EC, lw=0.9, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK, zorder=3, linespacing=1.15)

def proc(ax, cx, cy, w, h, title, lines=(), kind="ext", fs=6.3, tfs=7.0):
    box(ax, cx - w / 2, cy - h / 2, w, h, title, lines, kind, tfs=tfs, fs=fs)

def terminal(ax, cx, cy, w, h, text):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={h / 2}",
                                fc="#eef0f3", ec=UP_EC, lw=0.9, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=6.9, color=INK, zorder=3, fontweight="semibold")

def fig_flowchart(out):
    W, H = 6.3, 6.2
    fig, ax = canvas(W, H)
    cx, bw = 3.3, 3.9
    def lab(x, y, s, ha="left"):
        ax.text(x, y, s, fontsize=6.6, color=INK2, ha=ha, va="center", fontweight="semibold")
    terminal(ax, cx, 5.98, 3.9, 0.32, "Ngjarje DISPATCH në çastin t  (mbërritje e re ose lirim i një lidhjeje)")
    proc(ax, cx, 5.44, bw, 0.46, "Q(t) ← punët e mbërritura në pritje;   L(t) ← lidhjet e lira",
         ["lidhja ℓ është e lirë kur  freeℓ ≤ t + ε,   ε = 10⁻⁹ s"])
    arrow(ax, (cx, 5.82), (cx, 5.67))
    diamond(ax, cx, 4.78, 2.3, 0.6, "Q(t) = ∅  ose  L(t) = ∅ ?")
    arrow(ax, (cx, 5.21), (cx, 5.08))
    terminal(ax, 5.62, 4.78, 1.2, 0.32, "Prit ngjarjen tjetër")
    arrow(ax, (cx + 1.15, 4.78), (5.02, 4.78)); lab(4.5, 4.88, "Po")
    diamond(ax, cx, 3.98, 1.9, 0.54, "Politika?")
    arrow(ax, (cx, 4.48), (cx, 4.25)); lab(cx + 0.08, 4.38, "Jo")
    proc(ax, 1.0, 3.98, 1.52, 0.7, "Round-robin", ["ℓ e lirë → koka e", "radhës FIFO të ℓ"], fs=6.2)
    arrow(ax, (cx - 0.95, 3.98), (1.76, 3.98)); lab(1.86, 4.08, "RR")
    diamond(ax, cx, 3.1, 2.6, 0.64, "aging  dhe  t − a(j₀) ≥ θ ?\n(j₀ = puna më e vjetër në Q)", fs=6.5)
    arrow(ax, (cx, 3.71), (cx, 3.42)); lab(cx + 0.08, 3.56, "BA-EFT / aging")
    proc(ax, 5.62, 3.1, 1.2, 0.5, "K ← {j₀} × L(t)", ["prioritet = true"], fs=6.2)
    arrow(ax, (cx + 1.3, 3.1), (5.02, 3.1)); lab(4.62, 3.2, "Po")
    proc(ax, cx, 2.42, 2.2, 0.34, "K ← Q(t) × L(t)", [])
    arrow(ax, (cx, 2.78), (cx, 2.59)); lab(cx + 0.08, 2.69, "Jo")
    proc(ax, cx, 1.66, bw, 0.84, "Për çdo (j, ℓ) ∈ K: vlerëso Ĉⱼℓ",
         ["Rⱼℓ = t + τⱼℓ + λℓ ;   φ ← 0",
          "për k ∈ T me rₖ ≤ Rⱼℓ (sipas rₖ):  φ ← max(φ, rₖ) + pₖ",
          "Ĉⱼℓ = max(φ, Rⱼℓ) + pⱼ"], fs=6.2)
    arrow(ax, (cx, 2.25), (cx, 2.08))
    poly(ax, [(5.62, 2.85), (5.62, 1.66), (cx + bw / 2, 1.66)])
    proc(ax, cx, 0.95, bw, 0.36, "(j*, ℓ*) = argmin leksikografik  (Ĉⱼℓ, Rⱼℓ, aⱼ, id, ℓ)", [])
    arrow(ax, (cx, 1.24), (cx, 1.13))
    proc(ax, cx, 0.36, bw, 0.5, "Dërgo j* në ℓ*",
         ["freeℓ* ← t + τ ;  T ← T ∪ {j*} ;  TRANSMITTED dhe DISPATCH në t + τ"], fs=6.1)
    arrow(ax, (cx, 0.77), (cx, 0.61))
    poly(ax, [(1.0, 3.63), (1.0, 0.36), (cx - bw / 2, 0.36)])
    poly(ax, [(cx - bw / 2, 0.22), (0.12, 0.22), (0.12, 4.78), (cx - 1.15, 4.78)], color=FLOW, lw=1.1)
    ax.text(0.19, 1.6, "përsërit derisa Q(t) ose L(t) të zbrazet", rotation=90, fontsize=6.2, color=FLOW, va="center")
    F.save(fig, out, "fig03-algoritmi")

# --------------------------------------------------------------------------- fig 5: sequence
def fig_sequence(out):
    W, H = 6.3, 5.35
    fig, ax = canvas(W, H)
    lanes = [("SchedulingBroker", 1.2, "ext"), ("Scheduler", 2.3, "ext"), ("Ingress_ℓ", 3.35, "ext"),
             ("Datacenter_0", 4.42, "up"), ("Vm_0 (SpaceShared)", 5.58, "up")]
    top = 5.1
    for name, x, kind in lanes:
        box(ax, x - 0.5, top - 0.16, 1.0, 0.3, name, [], kind, tfs=6.7)
        ax.plot([x, x], [0.12, top - 0.16], color="#c2c2c2", lw=0.8, ls=(0, (3, 2)), zorder=1)
    X = {n: x for n, x, _ in lanes}
    def act(lane, y0, y1, kind="ext"):
        fc, ec = (EXT_FC, EXT_EC) if kind == "ext" else (UP_FC, UP_EC)
        ax.add_patch(Rectangle((X[lane] - 0.05, y1), 0.1, y0 - y1, fc=fc, ec=ec, lw=0.7, zorder=3))
    def msg(a, b, y, text, dashed=False, fs=6.3, dy=0.035):
        right = X[b] > X[a]
        xa, xb = X[a] + (0.05 if right else -0.05), X[b] + (-0.05 if right else 0.05)
        arrow(ax, (xa, y), (xb, y), color=INK, lw=0.9, ls=(0, (3, 2)) if dashed else "-", z=5)
        ax.text((xa + xb) / 2, y + dy, text, fontsize=fs, ha="center", va="bottom", color=INK, zorder=6)
    def self_msg(a, y, text, h=0.15):
        x = X[a] + 0.05
        ax.plot([x, x + 0.22, x + 0.22], [y, y, y - h], color=INK, lw=0.9, zorder=5)
        arrow(ax, (x + 0.22, y - h), (x, y - h), color=INK, lw=0.9, z=5)
        ax.text(x + 0.28, y - h / 2, text, fontsize=6.2, va="center", ha="left", color=INK)
    def tlabel(y, text):
        ax.text(0.05, y, text, fontsize=7, color=INK, va="center", ha="left")
        ax.plot([0.42, 0.55], [y, y], color=INK2, lw=0.7)
    act("Datacenter_0", 4.72, 4.56, "up"); act("SchedulingBroker", 4.6, 4.12)
    msg("Datacenter_0", "SchedulingBroker", 4.62, "VM_CREATE_ACK  (origjina e matjes, t = 0)")
    tlabel(4.62, r"$t=0$")
    self_msg("SchedulingBroker", 4.46, "submitCloudlets(): programon DISPATCH në çdo aⱼ")
    # loop fragment
    ax.add_patch(Rectangle((0.62, 2.92), 3.4, 1.12, fc="none", ec=INK2, lw=0.8, zorder=2))
    ax.add_patch(Polygon([(0.62, 4.04), (1.04, 4.04), (1.04, 3.93), (0.97, 3.86), (0.62, 3.86)], closed=True, fc="#eef0f3", ec=INK2, lw=0.8, zorder=2))
    ax.text(0.66, 3.95, "loop", fontsize=6.2, color=INK, va="center", fontweight="semibold", zorder=3)
    ax.text(1.32, 3.95, "[Q(t) ≠ ∅ dhe L(t) ≠ ∅]", fontsize=6.1, color=INK, va="center", zorder=7,
            bbox=dict(boxstyle="square,pad=0.1", fc=SURF, ec="none"))
    act("SchedulingBroker", 4.02, 2.98); act("Scheduler", 3.76, 3.42)
    msg("SchedulingBroker", "Scheduler", 3.72, "dispatch(t)")
    tlabel(3.72, r"$t=s_j$")
    msg("Scheduler", "SchedulingBroker", 3.46, "(j, ℓ, Ĉⱼℓ, prioritet)", dashed=True)
    msg("SchedulingBroker", "Ingress_ℓ", 3.22, "TRANSMITTED pas τⱼℓ")
    self_msg("SchedulingBroker", 3.1, "DISPATCH pas τⱼℓ (lirimi i ℓ)", h=0.13)
    # transmitted at ingress
    act("Ingress_ℓ", 2.66, 2.44)
    tlabel(2.6, r"$s_j+\tau_{j\ell}$")
    msg("Ingress_ℓ", "Datacenter_0", 2.6, "CLOUDLET_SUBMIT")
    ax.text((X["Ingress_ℓ"] + X["Datacenter_0"]) / 2, 2.55, "+ λℓ  (NetworkTopology)", fontsize=6.0, color=INK2, ha="center", va="top")
    # datacenter -> vm
    act("Datacenter_0", 2.14, 1.92, "up"); act("Vm_0 (SpaceShared)", 2.08, 0.96, "up")
    tlabel(2.08, r"$r_j$")
    msg("Datacenter_0", "Vm_0 (SpaceShared)", 2.08, "cloudletSubmit (FIFO)")
    ax.text(X["Vm_0 (SpaceShared)"] + 0.1, 1.86, "në radhë", fontsize=6.0, color=INK2, va="center")
    ax.plot([X["Vm_0 (SpaceShared)"] - 0.05, X["Vm_0 (SpaceShared)"] + 0.05], [1.68, 1.68], color=CPU, lw=1.6, zorder=6)
    tlabel(1.68, r"$\sigma_j$")
    ax.text(X["Vm_0 (SpaceShared)"] + 0.1, 1.33, "ekzekuton\npⱼ = mⱼ / μ", fontsize=6.0, color=INK2, va="center")
    act("Datacenter_0", 1.04, 0.74, "up")
    msg("Vm_0 (SpaceShared)", "Datacenter_0", 0.98, "VM_DATACENTER_EVENT", dashed=True)
    tlabel(0.98, r"$C_j$")
    act("SchedulingBroker", 0.86, 0.22)
    msg("Datacenter_0", "SchedulingBroker", 0.8, "CLOUDLET_RETURN")
    ax.text(X["SchedulingBroker"] + 0.1, 0.5, "Measurement(dispatch, submissionTime, execStartTime, execFinishTime)\n"
            "pas n kthimeve: clearDatacenters(), finishExecution()", fontsize=6.0, color=INK2, va="center")
    F.save(fig, out, "fig05-sekuenca-e-ngjarjeve")

def JOBS(out):
    return {"topology": lambda: fig_topology_timing(out), "flowchart": lambda: fig_flowchart(out),
            "architecture": lambda: fig_architecture(out), "sequence": lambda: fig_sequence(out)}
