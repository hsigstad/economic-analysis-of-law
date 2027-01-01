"""Generate the optimal-enforcement figure for chapter 11 (criminal law).

Emits three files in this directory:
  fig_optimal_enforcement.pdf   — vector, used by the PDF (LaTeX) book build
  fig_optimal_enforcement.png   — full-res raster, for reference
  fig_optimal_enforcement.html  — a self-contained <figure> with the PNG inlined
                                  as a data-URI, #+INCLUDE'd by the criminal-law
                                  chapter so the single-file HTML book needs no
                                  external asset.

The picture makes the "how much to deter" tradeoff without calculus: total
social cost is the sum of a rising enforcement cost and a falling expected harm
from crime, and is smallest at an interior enforcement level x*. No derivatives
appear — the optimum is simply the bottom of the U.

Re-run after editing the figure:  python3 figures/make_fig_optimal_enforcement.py
"""
import base64, io, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

# Total social cost of crime as a function of enforcement effort x:
#   enforcement cost  = c * x           (more policing/monitoring costs more)
#   expected harm     = H0 * e^{-k x}   (more enforcement deters more crime)
# Total is U-shaped and minimized at an interior x*.
c   = 100.0
H0, k = 67400.0, 0.244
x = np.linspace(12, 35, 400)
enforce = c * x
harm    = H0 * np.exp(-k * x)
total   = enforce + harm
xstar   = np.log(k * H0 / c) / k        # bottom of the U  (~20.9)

fig, ax = plt.subplots(figsize=(6.2, 4.3))
ax.plot(x, harm,    color="#E8A33D", lw=2.4, label="expected harm from crime")
ax.plot(x, enforce, color="#2A9D8F", lw=2.4, label="enforcement cost")
ax.plot(x, total,   color="black",   lw=2.4, label="total social cost")

tmin = c * xstar + H0 * np.exp(-k * xstar)
ax.plot([xstar, xstar], [0, tmin], color="black", ls="--", lw=1.2)
ax.set_xlim(12, 35); ax.set_ylim(0, 5000)
ax.set_xticks([xstar]); ax.set_xticklabels([r"$x^{*}$"])
ax.set_xlabel("Enforcement effort  ($x$)")
ax.set_ylabel("€")
ax.legend(frameon=True, fontsize=9, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()

import os
OUT = os.path.dirname(os.path.abspath(__file__))
fig.savefig(f"{OUT}/fig_optimal_enforcement.pdf")
fig.savefig(f"{OUT}/fig_optimal_enforcement.png", dpi=150)

# Self-contained HTML snippet: reduce the PNG to a small palette and inline it as
# a data-URI so the deployed single-file book carries no external asset.
buf = io.BytesIO()
fig.savefig(buf, format="png", dpi=150)
buf.seek(0)
small = Image.open(buf).convert("P", palette=Image.ADAPTIVE, colors=64)
obuf = io.BytesIO()
small.save(obuf, format="png", optimize=True)
b64 = base64.b64encode(obuf.getvalue()).decode()

alt = ("Total social cost of crime, the sum of rising enforcement cost and "
       "falling expected harm from crime, minimized at enforcement level x*")
cap = ('Total social cost of crime&mdash;the sum of enforcement cost and the '
       'expected harm from crime&mdash;is smallest at an interior enforcement '
       'level <em>x*</em>, where spending more on detection would cost more than '
       'the additional harm it prevents.')
html = (f'<figure class="book-figure" style="text-align:center;margin:1.5em 0;">\n'
        f'<img alt="{alt}" style="max-width:100%;height:auto;" '
        f'src="data:image/png;base64,{b64}">\n'
        f'<figcaption style="font-size:0.9em;opacity:0.75;margin-top:0.4em;">{cap}</figcaption>\n'
        f'</figure>\n')
with open(f"{OUT}/fig_optimal_enforcement.html", "w") as fh:
    fh.write(html)

print("x* =", round(xstar, 2), "| total min €", round(tmin), "| html", len(html), "bytes")
