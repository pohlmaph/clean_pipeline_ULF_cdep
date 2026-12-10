# -*- coding: utf-8 -*-
"""
Created on Wed Dec  9 11:28:38 2026

@author: marsg
"""

def set_figure_fontsize(fig, fontsize,scale_text,legend_fs=None):
    for ax in fig.axes:
        # Axis labels
        ax.xaxis.label.set_size(fontsize)
        ax.yaxis.label.set_size(fontsize)

        # Tick labels
        ax.tick_params(axis='both', labelsize=fontsize)

        # Title
        ax.title.set_size(fontsize)

        # Legend
        legend = ax.get_legend()
        if legend_fs==None: legend_fs=fontsize
        if legend:
            for text in legend.get_texts():
                text.set_fontsize(legend_fs)
            legend.get_title().set_fontsize(fontsize)

        # Text annotations
        if scale_text==True:
            for text in ax.texts:
                text.set_fontsize(fontsize)

    # Figure-level title
    if fig._suptitle:
        fig._suptitle.set_fontsize(fontsize)