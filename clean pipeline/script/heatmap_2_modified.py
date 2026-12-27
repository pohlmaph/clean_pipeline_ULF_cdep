# -*- coding: utf-8 -*-
"""
Created on Sat Sep 12 15:38:35 2026

@author: marsg

Modified: uncertainties are now propagated and printed in the heatmap cells.
"""

from math import floor, log10

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

import bin_extraction as ex
import processing_functions as prc
import fit_cf as fcf
import load_default_params as ldp


def _ok(x):
    """True if x is a usable number (not None / NaN)."""
    return x is not None and not pd.isna(x)


def generate_dF(radicals, short_labels,
                sel_params=[' E_max', ' P1/2', ' b1', ' T1', ' T2', ' cf', ' se_rate'],
                norm_to=-1, exclude_rules=None, target_conc=2.0, exclude_rad=None,
                bl_mode='old', bl_scale=False, show_fit_plots=False,
                ref_err="own"):
    """
    Generate absolute and normalized DataFrames dynamically, including
    uncertainties.

    Parameters
    ----------
    exclude_rules : dict, optional
        Mapping of radical names to fit exclusion options,
        e.g., {'4-Hydroxy-14N-TEMPO_old': -1}
    target_conc : float
        Concentration value to extract for the point-wise parameters
        (E_max, P1/2, b1, ...). T1, T2, cf and se_rate come from fits over
        all concentrations and do not depend on it.
    exclude_rad : list, optional
        Radicals skipped for ' E_max', ' cf' and ' se_rate' (shown as n/a).
    ref_err : {"own", "zero"}
        Uncertainty shown for the normalization (reference) row.
        "own":  the reference's own relative uncertainty, i.e. 1 ± p0.
                This is a display convention: it tells the reader how
                uncertain the reference value is, which is exactly the part
                that enters (in quadrature) into every other row's error.
        "zero": strict error propagation of x0/x0, which is exactly 1 and
                therefore has zero uncertainty.
    show_fit_plots : bool
        fit_cf creates three figures per radical. By default they are drawn
        into a throw-away figure which is closed again. Set True to get the
        original behaviour (separate figures per radical).

    Returns
    -------
    dF_abs, dF_norm, dF_abs_err, dF_norm_err : pandas.DataFrame
        Absolute values, values normalized to the `norm_to` row, absolute
        uncertainties, and propagated uncertainties of the normalized values.

    Notes
    -----
    Percent errors are collected for every parameter. For the ratio
    R = x / x0 (independent x, x0) relative errors add in quadrature:

        sigma_R = R * sqrt((perc_x/100)^2 + (perc_x0/100)^2)

    For the reference row x0/x0 = 1 exactly (numerator and denominator are
    the same measurement, i.e. fully correlated), so strict propagation gives
    0 (ref_err="zero"). With ref_err="own" the reference's own relative
    uncertainty is shown instead, to make visible that TEMPO itself is not
    known exactly.
    If x and x0 share a systematic error (same calibration / baseline
    correction), this is a conservative (too large) estimate.
    """
    if exclude_rules is None:
        exclude_rules = {}
    if exclude_rad is None:
        exclude_rad = []

    dF_abs = pd.DataFrame(index=short_labels)
    dF_norm = pd.DataFrame(index=short_labels)
    dF_abs_err = pd.DataFrame(index=short_labels)
    dF_norm_err = pd.DataFrame(index=short_labels)

    # ---------------------------------------------------------------------
    # coupling-factor fits: run once per radical and reuse for ' cf' and
    # ' se_rate' (they come from the same fit)
    # ---------------------------------------------------------------------
    fit_cache = {}

    def get_fit(radical):
        """Return (params, perc) of the fit_cf fit; (None, None) if skipped."""
        if radical in fit_cache:
            return fit_cache[radical]

        if show_fit_plots:
            plot_kw = {}
            tmp_fig = None
        else:
            tmp_fig, tmp_axes = plt.subplots(1, 3)
            plot_kw = dict(ax=tmp_axes[0], ax2=tmp_axes[1], ax3=tmp_axes[2])

        try:
            _, params, perc = fcf.fit_cf(
                radical,
                bl_mode=bl_mode,
                bl_constant=23,
                bl_scale=bl_scale,

                passed_color=ldp.color_dict[radical],
                exclude=True,
                guess=False,
                N_relax=False,

                skip_radicals=exclude_rad,
                show_cf=False,
                T10_mean=ldp.T10_values[radical],
                T1_field='t_hyp',
                fix_zeta=None,
                label=radical[:-4],
                text=False,
                **plot_kw
            )
        finally:
            if tmp_fig is not None:
                plt.close(tmp_fig)

        # fit_cf returns params=[None, None] and perc=None for skipped radicals
        if perc is None or params is None or any(p is None for p in params):
            result = (None, None)
        else:
            result = (list(params), list(perc))
        fit_cache[radical] = result
        return result

    # ---------------------------------------------------------------------
    for param in sel_params:
        values_abs = []
        errors_abs = []   # PERCENT errors (None if not available)

        for radical in radicals:
            fnames, conc_ul = ex.load_files(radical)
            ex_dF = ex.extract_cwise(param, conc_ul, fnames, out=False, bl_corr='on')
            concs = list(ex_dF.index)

            # Dynamic exclusion rule lookup
            exclude_val = exclude_rules.get(radical, None)

            value, perc_err = None, None

            if param in [' cf', ' se_rate']:
                smz_params, smz_perc = get_fit(radical)
                if smz_params is not None:
                    if param == ' cf':
                        value, perc_err = smz_params[-1], smz_perc[-1]
                    else:
                        # n is currently set to 6 as only 14N are in the game
                        # -> adapt for 15N. A constant factor does not change
                        # the percent error.
                        value, perc_err = smz_params[0] * 6, smz_perc[0]

            elif param in [' T1', ' T2']:
                value, _, perc = prc.get_r(radical, concs, ex_dF['values'],
                                           plot=False, exclude=exclude_val)
                perc_err = perc[0]          # [0] = slope -> relaxivity r

            elif target_conc not in concs:
                print(f"{radical}: target concentration {target_conc} "
                      f"not available for {param}")

            elif param == ' E_max':
                # percent error is taken from the file; the values are
                # tp90/baseline corrected, which leaves the relative error
                # unchanged
                ex_dF = ex.get_Emax(radical, bl_mode=bl_mode, bl_scale=bl_scale)
                value = ex_dF['values'].loc[target_conc]
                perc_err = ex_dF['perc'].loc[target_conc]
                if radical in exclude_rad:
                    value, perc_err = None, None

            else:
                value = ex_dF['values'].loc[target_conc]
                perc_err = ex_dF['perc'].loc[target_conc]

            # a percent error is a magnitude (fit slopes can be negative)
            if _ok(perc_err):
                perc_err = abs(perc_err)

            values_abs.append(value)
            errors_abs.append(perc_err)

        # -----------------------------------------------------------------
        # Absolute errors, normalization and error propagation
        # -----------------------------------------------------------------
        n = len(values_abs)
        ref = norm_to % n                     # also works for norm_to = -1
        x0, p0 = values_abs[ref], errors_abs[ref]

        if ref_err not in ("own", "zero"):
            raise ValueError('ref_err must be "own" or "zero".')

        abs_err, norm_vals, norm_err = [], [], []
        for i, (v, p) in enumerate(zip(values_abs, errors_abs)):

            # absolute uncertainty from percent error
            abs_err.append(abs(v) * p / 100 if _ok(v) and _ok(p) else None)

            # normalized value + propagated uncertainty
            if _ok(v) and _ok(x0) and x0 != 0:
                r = v / x0
                norm_vals.append(r)
                if i == ref:
                    if ref_err == "own" and _ok(p0):
                        norm_err.append(abs(r) * p0 / 100)   # 1 ± own rel. error
                    else:
                        norm_err.append(0.0)                 # x0/x0 = 1 exactly
                elif _ok(p) and _ok(p0):
                    norm_err.append(abs(r) * np.hypot(p / 100, p0 / 100))
                else:
                    norm_err.append(None)
            else:
                norm_vals.append(None)
                norm_err.append(None)

        dF_abs[param] = pd.Series(values_abs, index=short_labels, dtype=float)
        dF_abs_err[param] = pd.Series(abs_err, index=short_labels, dtype=float)
        dF_norm[param] = pd.Series(norm_vals, index=short_labels, dtype=float)
        dF_norm_err[param] = pd.Series(norm_err, index=short_labels, dtype=float)

    return dF_abs, dF_norm, dF_abs_err, dF_norm_err


def fmt_pm(val, err, sig=2, fmt=".3g", err_mode="abs"):
    """
    Format a value with its uncertainty.

    err_mode="abs"  -> 'val±err'  (err rounded to `sig` significant figures,
                       val rounded to the same decimal place)
    err_mode="perc" -> 'val±x%'   (x = |err/val|*100 rounded to `sig`
                       significant figures, val formatted with `fmt`)

    `err` is always the ABSOLUTE uncertainty. If it is missing or zero (e.g.
    the reference row) only the value is shown.
    """
    if not _ok(val):
        return None
    if not _ok(err) or err == 0:
        return format(val, fmt)

    if err_mode == "perc" and val != 0:
        perc = abs(err / val) * 100
        return f"{format(val, fmt)}±{perc:.{sig}g}%"

    decimals = max(0, sig - 1 - floor(log10(abs(err))))
    return f"{val:.{decimals}f}±{err:.{decimals}f}"


def plot_mosaic_heatmap(
    df_abs,
    df_norm,
    df_abs_err=None,
    df_norm_err=None,
    absolute=False,
    cmap="coolwarm",
    figsize=None,
    show_values=True,
    fmt_norm=".3g",
    fmt_abs=".3g",
    par_names=None,
    vmin=0.8,
    vmax=1.2,
    norm_y_offset=0.18,
    abs_y_offset=-0.12,
    norm_fontsize=7,
    abs_fontsize=8,
    target_conc=2,
    err_sig=2,
    auto_text_color=False,
    set_text_color='white',
    err_mode="abs",
):
    """
    Plot a scalable mosaic-style heatmap with uncertainties.

    Parameters
    ----------
    df_abs : pandas.DataFrame
        Absolute parameter values.

    df_norm : pandas.DataFrame
        Normalized parameter values (same shape/index/columns as df_abs).

    df_abs_err, df_norm_err : pandas.DataFrame or None
        Absolute uncertainties of df_abs and propagated uncertainties of
        df_norm. If None, values are shown without uncertainties.

    absolute : bool
        If False, plot normalized values (with errors).
        If True, plot absolute values with normalized values
        shown above/below them (both with errors).

    cmap : str
        Matplotlib colormap.

    figsize : tuple or None
        Figure size. If None, determined automatically.

    show_values : bool
        Whether to show values inside cells.

    fmt_norm, fmt_abs : str
        Format strings used when no uncertainty is available.

    par_names : list or None
        Labels for the x-axis. If None, df_norm.columns are used.

    vmin, vmax : float
        Limits of the heatmap colour scale.

    norm_y_offset, abs_y_offset : float
        Vertical positions of the annotations.

    norm_fontsize, abs_fontsize : int
        Font sizes of the annotations.

    err_sig : int
        Significant figures used for the uncertainties.

    err_mode : {"abs", "perc"}
        "abs":  show uncertainties as absolute values, e.g. 13.95±0.70
        "perc": show uncertainties in percent, e.g. 13.95±5.0%
        (applies to both the absolute and the normalized numbers)

    auto_text_color : bool
        Use black text on light cells and white text on dark cells (and grey
        'n/a' for missing values) instead of always white.
    """

    # ---------------------------------------------------------
    # Check DataFrames
    # ---------------------------------------------------------

    frames = {"df_abs": df_abs, "df_norm": df_norm,
              "df_abs_err": df_abs_err, "df_norm_err": df_norm_err}
    for name, frame in frames.items():
        if frame is None:
            continue
        if frame.shape != df_norm.shape:
            raise ValueError(f"{name} and df_norm must have the same shape.")
        if not frame.index.equals(df_norm.index):
            raise ValueError(f"{name} and df_norm must have the same row labels.")
        if not frame.columns.equals(df_norm.columns):
            raise ValueError(f"{name} and df_norm must have the same column labels.")

    if err_mode not in ("abs", "perc"):
        raise ValueError('err_mode must be "abs" or "perc".')

    # ---------------------------------------------------------
    # Dimensions and figure size
    # ---------------------------------------------------------

    n_rows, n_cols = df_norm.shape

    if figsize is None:
        # wider cells than the original (1.25) to make room for "val±err" labels
        figsize = (
            max(6, n_cols * 1.9),
            max(4, n_rows * 1.0)
        )

    fig, ax = plt.subplots(figsize=figsize, dpi=300)

    # ---------------------------------------------------------
    # Title
    # ---------------------------------------------------------

    if absolute:
        fig.suptitle(
            f"Experimental parameter values at {str(target_conc)} mM",
            x=0.45,
            ha="center"
        )
    else:
        fig.suptitle(
            "parameter values normalized to TEMPO",
            x=0.45,
            ha="center"
        )

    # ---------------------------------------------------------
    # Draw heatmap (colour always encodes the normalized values)
    # ---------------------------------------------------------

    heatmap_data = df_norm.astype(float).values

    im = ax.imshow(
        heatmap_data,
        cmap=cmap,
        aspect="equal",
        vmin=vmin,
        vmax=vmax
    )

    # ---------------------------------------------------------
    # X-axis
    # ---------------------------------------------------------

    ax.set_xticks(np.arange(n_cols))

    if par_names is None:
        x_labels = df_norm.columns
    else:
        if len(par_names) != n_cols:
            raise ValueError(
                f"par_names contains {len(par_names)} labels, "
                f"but the DataFrame has {n_cols} columns."
            )
        x_labels = par_names

    ax.set_xticklabels(x_labels, fontsize=9)

    # ---------------------------------------------------------
    # Y-axis
    # ---------------------------------------------------------

    ax.set_yticks(np.arange(n_rows))
    ax.set_yticklabels(df_norm.index, fontsize=9)

    ax.set_xlabel("Parameters", fontsize=11)

    # ---------------------------------------------------------
    # Mosaic grid
    # ---------------------------------------------------------

    ax.set_xticks(np.arange(-0.5, n_cols, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n_rows, 1), minor=True)

    ax.grid(which="minor", color="white", linewidth=3)
    ax.tick_params(which="minor", bottom=False, left=False)

    # ---------------------------------------------------------
    # Make sure the complete matrix is visible
    # ---------------------------------------------------------

    ax.set_xlim(-0.5, n_cols - 0.5)
    ax.set_ylim(n_rows - 0.5, -0.5)

    # ---------------------------------------------------------
    # Annotations (value ± uncertainty)
    # ---------------------------------------------------------

    cmap_obj = plt.get_cmap(cmap)
    color_norm = plt.Normalize(vmin=vmin, vmax=vmax)

    def text_color(i, j):
        if not auto_text_color:
            return set_text_color
        val = df_norm.iloc[i, j]
        if not _ok(val):
            return "grey"                      # 'n/a' on the white background
        r, g, b, _ = cmap_obj(color_norm(val))
        return "black" if (0.299 * r + 0.587 * g + 0.114 * b) > 0.6 else "white"

    if show_values:

        for i in range(n_rows):
            for j in range(n_cols):

                n_err = df_norm_err.iloc[i, j] if df_norm_err is not None else None
                n_txt = fmt_pm(df_norm.iloc[i, j], n_err, sig=err_sig, fmt=fmt_norm, err_mode=err_mode)

                # Normalized plot
                if not absolute:
                    ax.text(
                        j, i, n_txt,
                        ha="center", va="center",
                        color=text_color(i, j),
                        fontsize=norm_fontsize,
                        fontweight="bold"
                    )

                # Absolute plot
                else:
                    a_err = df_abs_err.iloc[i, j] if df_abs_err is not None else None
                    a_txt = fmt_pm(df_abs.iloc[i, j], a_err, sig=err_sig, fmt=fmt_abs, err_mode=err_mode)

                    # Normalized value
                    ax.text(
                        j, i + norm_y_offset, n_txt,
                        ha="center", va="center",
                        color=text_color(i, j),
                        fontsize=norm_fontsize
                    )

                    # Absolute value
                    ax.text(
                        j, i + abs_y_offset, a_txt,
                        ha="center", va="center",
                        color=text_color(i, j),
                        fontsize=abs_fontsize,
                        fontweight="bold"
                    )

    # ---------------------------------------------------------
    # Colorbar
    # ---------------------------------------------------------

    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label("colour value relative to TEMPO")

    # ---------------------------------------------------------
    # Layout
    # ---------------------------------------------------------

    # plt.tight_layout()

    plt.show()

    return fig, ax


# Example usage:
# dF_abs, dF_norm, dF_abs_err, dF_norm_err = generate_dF(radicals, short_labels, ...)
# plot_mosaic_heatmap(dF_abs, dF_norm,
#                     df_abs_err=dF_abs_err, df_norm_err=dF_norm_err,
#                     absolute=True, target_conc=2.0)
