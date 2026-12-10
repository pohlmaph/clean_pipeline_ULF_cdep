import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
#from matplotlib.patches import Rectangle


import fixed_P_plot as fpp
import ECP_plots as ECP
import PCE_plots as PCE


radical='4-Oxo-14N-TEMPO_old'


plt.rcParams.update({"font.size": 15})
fig = plt.figure(figsize=(14, 11))

# Jede Zeile bekommt ihr eigenes GridSpec -> unabhängige Breiten/Höhen pro Panel
gs_top = fig.add_gridspec(1, 3, width_ratios=[1, 1.35, 0.03], left=0.07, right=0.95,
                          top=0.96, bottom=0.5, wspace=0.2)
gs_bot = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.0, 0.03], left=0.05, right=0.95,
                          top=0.42, bottom=0.07, wspace= 0.3)

# ---------- (a) Kalibrierkurven ----------
ax_a = fig.add_subplot(gs_top[0, 0])

fpp.power_sweep_fit(radical,20,ax=ax_a,title=None)



# Pa = np.linspace(0, 50, 200)
# for c in CONCS:
#     ax_a.plot(Pa, E_model(c, Pa), label=f"{c} mM")
# #ax_a.axvspan(0, CAL_P_MAX, color="red", alpha=0.4)
# #ax_a.text(CAL_P_MAX / 2, 5, "calibration range", ha="center", fontsize=7)
# ax_a.set(xlabel="Power in W", ylabel="E (1-E)", xlim=(-2, 50), ylim=(0, 145))
# ax_a.legend(loc="lower right", fontsize=7)
# ax_a.set_title("(a)", loc="left", fontweight="bold")

# ---------- (b) 3D-Fläche ----------


ax_b = fig.add_subplot(gs_top[0, 1], projection="3d")

sfc=ECP.ECP_plot(radical,ax=ax_b, use_plotly=False,interpolated=True)

cax_b = fig.add_subplot(gs_top[0, 2])
fig.colorbar(sfc, cax=cax_b,extend='max')
 
 
# ax_b.plot_surface(C, P, Z, cmap="coolwarm", rstride=6, cstride=6,
#                   linewidth=0.2, edgecolor="k", alpha=0.95)
# ax_b.set(xlabel="Concentration", ylabel="Power", zlabel="E")
# ax_b.view_init(elev=28, azim=-125)
# ax_b.set_title("(b)", loc="left", fontweight="bold")

# ---------- (c) Draufsicht: Power vs. c, Farbe = E ----------

ax_c = fig.add_subplot(gs_bot[0, 0])
pcm=ECP.ECP_colormap(radical,ax=ax_c,title=None)




# cf = ax_c.contourf(C, P, Z, levels=np.linspace(10, 140, 40), cmap="coolwarm", extend="max")
# ax_c.contour(C, P, Z, levels=np.linspace(10, 140, 14), colors="k", linewidths=0.6, alpha=0.7)
# ax_c.plot(c_opt_c, P_grid, "g-", label="Maxima of E(C) at fixed P")
# ax_c.set(xlabel="X: concentration in mM", ylabel="Y: Power", title="Z: E")
# ax_c.legend(loc="upper right", fontsize=7)

# ---------- (d) Seitenansicht: E vs. c, Farbe = Power (log) ----------
ax_d = fig.add_subplot(gs_bot[0, 1])

pcm=PCE.PCE_colormap(radical, ax=ax_d)

cax_d = fig.add_subplot(gs_bot[0, 2])
fig.colorbar(pcm, cax=cax_d,extend='max')

# levels = np.logspace(-1, np.log10(np.nanmax(Pz)), 40)
# cf_d = ax_d.contourf(Ce, Ee, Pz, levels=levels, cmap="coolwarm", norm=LogNorm(), extend="max")
# ax_d.contour(Ce, Ee, Pz, levels=np.logspace(-0.5, 2, 14), colors="k", linewidths=0.6, alpha=0.7)
# ax_d.plot(c_grid, e_max(c_grid), "r-", lw=2, label="E_max_border")
# valid = ~np.isnan(P_required(c_opt_d, E_grid))
# ax_d.plot(c_opt_d[valid], E_grid[valid], "g-", label="Minima of P(C) at fixed E")
# ax_d.set(xlabel="X: concentration in mM", ylabel="Y: E (1-E)", ylim=(0, 170),
#          title="Z: required power")
# ax_d.legend(loc="upper right", fontsize=7)
#fig.colorbar(cf_d, ax=ax_d, pad=0.02, label="Power in W")

#fig.savefig("2x2_figure.png", dpi=300)
#fig.savefig("2x2_figure.svg",dpi=300)   # SVG/PDF: Annotations & Pfeile später in Inkscape/PowerPoint

#fig.tight_layout()
plt.show()
