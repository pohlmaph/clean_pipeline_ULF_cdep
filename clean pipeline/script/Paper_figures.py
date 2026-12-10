# -*- coding: utf-8 -*-
"""
Created on Tue Oct 13 19:05:02 2026

@author: marsg
"""
import pit2 as pit2
import bin_extraction as ex
from matplotlib.pyplot import subplots
import matplotlib
from matplotlib import pyplot, rcParams
import load_default_params as ldp

import fit_cf as fcf
import coupling_factors as cf


def plot_param(radicals,param,ax,bl_mode='constant',bl_constant=23,title=None,passed_colors= ldp.spider_colors,exclude=None,**kwargs):
    
    for k,radical in enumerate(radicals):
        
        
        
        
        
        #extracts data from multiple csv_files into one single iterable dataFrame: ex_dF
    
        fnames,conc=ex.load_files(radical)# loads the file
        
        
        if param== ' E_max': 
            ex_dF= ex.get_Emax(radical,bl_mode= bl_mode, bl_constant=bl_constant,bl_scale=True)
            if radical in exclude: continue
        else: ex_dF= ex.extract_cwise(param,conc,fnames,out=False)
        concs=list(ex_dF.index)# This overwrites concs with the sorted list matching the dataframe order.
        
        x= concs
        y= ex_dF['values']
    
      
        # This is the plotting line. Note that errorbar also includes the standard line plot associoated with ax.plot
        pit2.pit(ax,title,x,y,yerror=ex_dF['dev'],label=radical[:-4],color=passed_colors[k],**kwargs)
        
#%% 3x1 plot


def plot_3x1(radicals,exclude=None):
    fig,axe= subplots(1,3,figsize=(12,5),dpi=300)
    pyplot.rcParams.update({"font.size": 13,'xtick.labelsize':11,'ytick.labelsize':11,'axes.titlesize':13})
    
    plot_param(radicals,' E_max',axe[0],bl_mode='old',title= r'$\mathrm{E_{max}}$',exclude=exclude)
    plot_param(radicals,' P1/2',axe[1],bl_mode='old',title= r'$\mathrm{P_{1/2}}$ in W?') #are these really Watts
    plot_param(radicals,' b1',axe[2],bl_mode='old',title= r'linewidth in $\mu$T?')
    # rcParams["axes.labelsize"] = 12
    # rcParams["axes.titlesize"] = 12
    
    axe[2].legend(fontsize=9)
#%% 

    
def Fig_lf(radicals,passed_colors=ldp.spider_colors,**kwargs):
    Fig,axes=subplots(1,2,figsize=(12,5),dpi=300)
    
    Fig2,axe2=subplots(figsize=(9,5),dpi=300)
    Fig2.suptitle('maximum saturation factors')

    Fig3,axes3= subplots(1,2,figsize=(10,4), dpi=300,sharey=True)
    axes3=axes3.reshape(-1)
    
    radical_selection=['4-Oxo-14N-TEMPO_old','14N-TEMPO_old']
    for k,radical in enumerate(radical_selection):
        
        
        #
        axe,perc=fcf.fit_cf(radical,
                   ax=axes[0],
                   ax2=axe2,
                   ax3=axes3[k],
                   passed_color=passed_colors[k],
                   bl_scale=False,
                   exclude =True,
                   N_relax =False,
                   x_offset=(k)*0.2, 
                   skip_radicals=ldp.skip_radicals,#<------------ skip_radicals can be set globally in MAIN. This is not used here! remove ldp. for the global one.
                   show_cf=True,
                   T10_mean=ldp.T10_values[radical], #T10_values[radical]
                   T1_field = 't_hyp',
                   label=radical[:-4],#radical+r' |$T_{1,0} = $'+str(T10_values[radical])+' ms'
                   text=False,
                   *kwargs
                   )
        
    for i,radical in enumerate(radicals):    
        fnames,conc_ul=ex.load_files(radical)
        ex_dF= ex.extract_cwise('t_hyp',conc_ul,fnames,out=False)
        concs=list(ex_dF.index)
        
        T1s=ex_dF['values']
        if radical in list(ldp.T10_values.keys()):
            T1_0_exp= ldp.T10_values[radical]
            
        lfs=[cf.leakage_factor(T1,T1_0_exp) for T1 in T1s]    
        
        
        
        #lf= fcf.fit_cf.lf
        #axes[1].plot(lf.keys(),lf.values(),label=radical,color=passed_colors[k],marker='o')
        
        
        axes[1].plot(concs,lfs,label=radical[:-4],color=ldp.color_dict[radical],marker='o')
        axes[1].set_ylabel('leakage factor',fontsize=13)
        axes[1].set_xlabel('concentration in mM',fontsize=13)
        axes[1].legend()

    from matplotlib import pyplot, rcParams

    
    #rcParams["axes.labelsize"] = 15
        
    return Fig
    

    
    
    
    


        