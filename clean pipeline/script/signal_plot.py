# -*- coding: utf-8 -*-
"""
Created on Thu Apr 30 09:50:21 2026

@author: marsg
"""

from matplotlib.pyplot import subplots
import load_default_params as ldp
import bin_extraction as ex
import pandas as pd
from numpy import average

from matplotlib import pyplot as plt


def signal_plot(radicals, old=True,number=None,bl_constant=23,bl_scale=False,passed_colors=ldp.spider_colors,**kwargs):
    
    #plt.rcParams.update({"font.size": 17})
    fig = plt.figure(figsize=(14, 8))

    # Jede Zeile bekommt ihr eigenes GridSpec -> unabhängige Breiten/Höhen pro Panel
    gs_top = fig.add_gridspec(1, 3, width_ratios=[1, 1,1], left=0.05, right=0.95,
                              top=0.96, bottom=0.57, wspace=0.3)
    gs_bot = fig.add_gridspec(1, 4, width_ratios=[1.0,0.1,0.1, 1.0], left=0.05, right=0.95,
                              top=0.43, bottom=0.07, wspace= 0.4)
    
    axea=fig.add_subplot(gs_top[0, 0])
    axeb=fig.add_subplot(gs_top[0, 1])
    axec=fig.add_subplot(gs_top[0, 2])
    axed=fig.add_subplot(gs_bot[0, 0])
    axee=fig.add_subplot(gs_bot[0, 1])
    axef=fig.add_subplot(gs_bot[0, 2])
    axeg=fig.add_subplot(gs_bot[0, 3])
    
    axes=fig.axes
    print(axes)
    
    for ax in axes: 
        ax.set_xlabel('concentration')
        ax.set_xlim(0,8)
    
    #Fig,axes=subplots(2,3,figsize=(16,9))
    #axes=axes.reshape(-1)
    
    #Fig.suptitle('old='+str(old)+'| bl_mode='+bl_mode)
    
    for ax in axes: 
        ax.set_xlabel('concentration')
        ax.set_xlim(0,8)
    dF=pd.DataFrame()
    labels=ldp.gen_short_labels(radicals,old=old)
    
    k=0
        
    for k, radical in enumerate(radicals):
        
        fnames,conc=ex.load_files(radical)
         
        # this was a test to check if for oxo-15 the baseline causes the problems.looks like its true.
        #if radical=='4-Oxo-15N-TEMPO_old': bl_constant=30
        
        
       
    
        ex_dF= ex.extract_cwise(' E_max',conc,fnames,out=False,bl_corr='off',signal=True) 
        concs=list(ex_dF.index)# This overwrites concs with the sorted list matching the dataframe order.
        I_vals = ex.extract_cwise.I_vals
        
        ex_dF2= ex.extract_cwise(' baseline',conc,fnames,out=False,bl_corr='off',signal=True)
        
        ex_dF3= ex.extract_cwise(' E_max',conc,fnames,out=False,bl_corr='on',signal=True) 
        
        ex_dF4= ex.get_Emax(radical,bl_mode='constant',bl_scale=bl_scale) 
        
        x1_dF= ex.extract_cwise(' x1',conc,fnames) 
               
        
        axes[0].errorbar(concs,ex_dF['values'],yerr= ex_dF['dev'],label=radical,color=passed_colors[k])
        axes[0].set_ylabel('E_max')
        axes[0].set_title('E_max (I normalized to baseline)')
        axes[0].set_ylim(-300,0)
        
        axes[1].errorbar(concs,ex_dF3['values'],yerr= ex_dF['dev'],label=radical,color=passed_colors[k])
        axes[1].set_ylabel('E_max ')
        axes[1].set_title('E_max (I normalized to averaged baseline)')
        axes[1].set_ylim(-300,0)
        
        axes[2].errorbar(concs,ex_dF4['values'],yerr= ex_dF['dev'],label=radical,color=passed_colors[k])
        axes[2].set_ylabel('E_max ')
        axes[2].set_title(f'E_max (I normalized to constant baseline (value={bl_constant}))')
        axes[2].set_ylim(-300,0)
        
        axes[3].plot(concs,ex_dF2['values'],label=radical,color=passed_colors[k])
        axes[3].set_ylabel('baseline')
        axes[3].set_title ('baseline')
        axes[3].set_ylim(5,30)
        
        axes[-3].axhline(average(ex_dF2['values']),color=passed_colors[k])
        axes[-3].set_title ('average')
        axes[-3].xaxis.set_visible(False)
        #axes[4].axhline(bl_constant,color='red',linewidth=2)
        #axes[4].text(4,22.5,'constant\nbaseline',color='red')
        axes[-3].set_ylim(5,30)
        
        axes[-2].axhline(average(x1_dF['values']),color=passed_colors[k])
        axes[-2].set_title(r'$B_p$ ')
        axes[-2].xaxis.set_visible(False)
        
        axes[-1].plot(concs,I_vals,label=radical,marker='o',color=passed_colors[k])
        axes[-1].set_ylabel('not normalized signal')
        axes[-1].set_title ('not normalized signal')
        axes[-1].set_ylim(-6000,0)
        
        
        
        
        
        
        #dF[labels[k]]=ex_dF['values']
        
        k=k+1
    axes[3].legend(fontsize=8)
    #print(dF) 
    #dF.to_csv('single_plot'+str(number))
    #fig.tight_layout()
    
    