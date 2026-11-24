# -*- coding: utf-8 -*-
"""
Created on Mon Nov 23 10:31:32 2026

@author: marsg
"""

import bin_extraction as ex
from matplotlib.pyplot import subplots

import load_default_params as ldp
import coupling_factors as cf

from numpy import linspace

from processing_functions import lin_fit



def trityl_fit(bl_mode='constant',bl_constant=25,T1_field='t_hyp'):

    Fig,axe=subplots(figsize=(16,9),dpi=300)
    
    radical='Oxo71-Trityl'
    fnames,conc_ul=ex.load_files(radical)# loads the file
    
    ex_dF1=ex.get_Emax(radical,bl_mode=bl_mode,bl_constant=bl_constant)
    E_max=list(ex_dF1['values'])
    concs=list(ex_dF1.index)# This overwrites concs with the sorted list matching the dataframe order.
    
    if T1_field=='B_0':
         ex_dF2= ex.extract_cwise(' T1',conc_ul,fnames,out=False)
    if T1_field=='t_hyp':
         ex_dF2= ex.extract_cwise('t_hyp',conc_ul,fnames,out=False)
    
    # print('intial concs', concs)
    T1s=ex_dF2['values']
    
    if radical in list(ldp.T10_values.keys()):
        T1_0_exp= ldp.T10_values[radical]
    else: 
        print('radical is not listed in ldp.T10_values')
    
    T1_0_exp=2000
     
    lfs_exp=[cf.leakage_factor(T1,T1_0_exp) for T1 in T1s]
    
    #lf interpolation
    
    plot_concs=linspace(0,20,101)
                        
    
    T_inv= [1/value for value in list(T1s)]
     
    x_opt,y_opt,fit_params,errors,perc,rsquare = lin_fit(concs,T_inv)
    
    T1_int= [1/value for value in lin_fit.lin_func(plot_concs,*fit_params)]
    
    
    lf_int= [cf.leakage_factor(T1,T1_0_exp) for T1 in T1_int]
    
    E_max_sim= [-638.891*0.5*value for value in lf_int]
    
    
    # def fzeta(lf,zeta):
    #     fzeta=lf*zeta
    #     return zeta
        
    
    axe.scatter(concs,E_max)
    axe.plot(plot_concs,E_max_sim)
    
    return
    
    
    



    