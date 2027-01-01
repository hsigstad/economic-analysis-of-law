"""Generate the marginal-benefit-vs-marginal-cost figures for chapter 12.

Emits two figure families (each as .pdf / .png / self-contained .html), all in
this directory:

  fig_marginal_general.*  — schematic MB/MC picture for the main prose section
                            "Finding the optimum: marginal benefit vs. marginal
                            cost" (abstract axes, no numbers).
  fig_marginal_care.*     — the concrete auditor version for the Auditor
                            Precaution worked example: euros gained by verifying
                            one more account vs. the flat €100 cost, crossing at
                            x* ≈ 21.

The concrete curve reuses the SAME parameters as make_fig_optimal_care.py so the
two example figures are mutually consistent: the marginal benefit is the slope of
the expected-harm curve there, and its crossing with w = €100 sits at the same
x* where the total-cost curve bottoms out.

Re-run after editing:  python3 figures/make_fig_marginal_care.py
"""
import base64, io, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
BENEFIT = "#E8A33D"   # orange — marginal benefit (matches expected-harm curve)
COST    = "#2A9D8F"   # teal   — marginal cost (matches audit-cost curve)


def _emit(fig, base, alt, cap):
    """Save pdf + png, and a self-contained <figure> HTML with the PNG inlined."""
    fig.savefig(f"{OUT}/{base}.pdf")
    fig.savefig(f"{OUT}/{base}.png", dpi=150)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    buf.seek(0)
    small = Image.open(buf).convert("P", palette=Image.ADAPTIVE, colors=64)
    obuf = io.BytesIO()
    small.save(obuf, format="png", optimize=True)
    b64 = base64.b64encode(obuf.getvalue()).decode()
    html = (f'<figure class="book-figure" style="text-align:center;margin:1.5em 0;">\n'
            f'<img alt="{alt}" style="max-width:100%;height:auto;" '
            f'src="data:image/png;base64,{b64}">\n'
            f'<figcaption style="font-size:0.9em;opacity:0.75;margin-top:0.4em;">{cap}</figcaption>\n'
            f'</figure>\n')
    with open(f"{OUT}/{base}.html", "w") as fh:
        fh.write(html)
    plt.close(fig)


# --- Schematic figure for the main prose ------------------------------------
# Marginal benefit falls with care (diminishing returns); marginal cost is flat
# at w. Optimal care x* is where they cross. Abstract axes, no numbers.
x = np.linspace(0.04, 1.0, 400)
mb = 10.0 * np.exp(-3.0 * x)          # falling marginal benefit
w_gen = 10.0 * np.exp(-3.0 * 0.5)     # flat marginal cost; sets crossing at x*=0.5
xstar_gen = 0.5

fig, ax = plt.subplots(figsize=(6.2, 4.3))
ax.plot(x, mb, color=BENEFIT, lw=2.4,
        label=r"marginal benefit of care $= -p'(x)\,A$")
ax.axhline(w_gen, color=COST, lw=2.4, label=r"marginal cost of care $= w$")
ax.plot([xstar_gen, xstar_gen], [0, w_gen], color="black", ls="--", lw=1.2)
ax.set_xlim(0, 1); ax.set_ylim(0, 10)
ax.set_xticks([xstar_gen]); ax.set_xticklabels([r"$x^{*}$"])
ax.set_yticks([w_gen]); ax.set_yticklabels([r"$w$"])
ax.set_xlabel("Care  ($x$)")
ax.set_ylabel("€ per additional unit of care")
ax.legend(frameon=True, fontsize=9, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
_emit(fig, "fig_marginal_general",
      "Falling marginal benefit of care crossing the flat marginal cost w at x*",
      "Optimal care <em>x*</em> is where the falling marginal benefit of care meets "
      "its flat marginal cost <em>w</em>. Below <em>x*</em> an extra unit of care pays "
      "for itself; above it, it does not.")


# --- Concrete auditor figure for the worked example -------------------------
# Same params as make_fig_optimal_care.py: expected harm p(x)A = C e^{-k x}, so
# the benefit of one more account (its slope) is k C e^{-k x}; cost is w = €100.
w = 100.0
C, k = 67400.0, 0.244
xa = np.linspace(12, 35, 400)
mben = k * C * np.exp(-k * xa)        # € harm avoided by one more account
xstar = np.log(k * C / w) / k         # ~20.9, matches the total-cost minimum

fig, ax = plt.subplots(figsize=(6.2, 4.3))
ax.plot(xa, mben, color=BENEFIT, lw=2.4,
        label="benefit of one more account (fall in expected harm)")
ax.axhline(w, color=COST, lw=2.4, label=r"cost of one more account ($w$ = €100)")
ax.plot([xstar, xstar], [0, w], color="black", ls="--", lw=1.2)
ax.set_xlim(12, 35); ax.set_ylim(0, 900)
ax.set_xticks([15, xstar, 25, 30, 35]); ax.set_xticklabels(["15", r"$x^{*}$", "25", "30", "35"])
ax.set_xlabel("Accounts verified  ($x$)")
ax.set_ylabel("€ per additional account")
ax.legend(frameon=True, fontsize=9, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
_emit(fig, "fig_marginal_care",
      "Benefit of verifying one more account falls with x and crosses the flat "
      "€100 cost at x* of about 21",
      "The benefit of verifying one more account—the expected harm it avoids—falls "
      "as more accounts are checked, crossing the flat €100 cost at "
      "<em>x*</em>&nbsp;&#8776;&nbsp;21. Each account up to the 21st still pays for itself.")

print("general x* =", xstar_gen, "| auditor x* =", round(xstar, 2))
