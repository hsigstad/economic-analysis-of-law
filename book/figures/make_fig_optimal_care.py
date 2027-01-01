"""Generate the strict-liability optimal-care figure for chapter 12.

Emits three files in this directory:
  fig_optimal_care.pdf   — vector, used by the PDF (LaTeX) book build
  fig_optimal_care.png   — full-res raster, for reference
  fig_optimal_care.html  — a self-contained <figure> with the PNG inlined as a
                           data-URI, #+INCLUDE'd by chapters/12_tort_law.org so
                           the single-file HTML book needs no external asset.

Re-run after editing the figure:  python3 figures/make_fig_optimal_care.py
"""
import base64, io, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

# Reproduce the slide's strict-liability total-cost graph, in the book's A-notation.
# Same functional shape as the lecture figure: linear audit cost + exponential expected harm.
w = 100.0
C, k = 67400.0, 0.244          # p(x)*A ≈ C e^{-k x}  (fit to the slide curve)
x = np.linspace(12, 35, 400)
audit = w * x
harm  = C * np.exp(-k * x)
total = audit + harm
xstar = np.log(k * C / w) / k  # argmin of total  (~20.9)

fig, ax = plt.subplots(figsize=(6.2, 4.3))
ax.plot(x, harm,  color="#E8A33D", lw=2.4, label=r"$p(x)\,A$ = expected harm")
ax.plot(x, audit, color="#2A9D8F", lw=2.4, label=r"$wx$ = audit cost")
ax.plot(x, total, color="black",   lw=2.4, label=r"$wx + p(x)\,A$ = total cost")

tmin = w * xstar + C * np.exp(-k * xstar)
ax.plot([xstar, xstar], [0, tmin], color="black", ls="--", lw=1.2)
ax.set_xlim(12, 35); ax.set_ylim(0, 5000)
ax.set_xticks([15, xstar, 25, 30, 35]); ax.set_xticklabels(["15", r"$x^{*}$", "25", "30", "35"])
ax.set_xlabel("Accounts verified  ($x$)")
ax.set_ylabel("€")
ax.legend(frameon=True, fontsize=9, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()

import os
OUT = os.path.dirname(os.path.abspath(__file__))
fig.savefig(f"{OUT}/fig_optimal_care.pdf")
fig.savefig(f"{OUT}/fig_optimal_care.png", dpi=150)

# Build the self-contained HTML snippet: reduce the PNG to a small palette and
# inline it as a data-URI so the deployed single-file book carries no external asset.
buf = io.BytesIO()
fig.savefig(buf, format="png", dpi=150)
buf.seek(0)
small = Image.open(buf).convert("P", palette=Image.ADAPTIVE, colors=64)
obuf = io.BytesIO()
small.save(obuf, format="png", optimize=True)
b64 = base64.b64encode(obuf.getvalue()).decode()

alt = "Total expected cost wx + p(x)A, the sum of rising audit cost and falling expected harm, minimized at x*"
cap = ('Total expected cost <em>wx</em>&nbsp;+&nbsp;<em>p(x)A</em> is smallest where the '
       'rising audit cost meets the falling expected harm, at <em>x*</em>&nbsp;&#8776;&nbsp;21 accounts.')
html = (f'<figure class="book-figure" style="text-align:center;margin:1.5em 0;">\n'
        f'<img alt="{alt}" style="max-width:100%;height:auto;" '
        f'src="data:image/png;base64,{b64}">\n'
        f'<figcaption style="font-size:0.9em;opacity:0.75;margin-top:0.4em;">{cap}</figcaption>\n'
        f'</figure>\n')
with open(f"{OUT}/fig_optimal_care.html", "w") as fh:
    fh.write(html)

print("x* =", round(xstar, 2), "| total min €", round(tmin), "| html", len(html), "bytes")
