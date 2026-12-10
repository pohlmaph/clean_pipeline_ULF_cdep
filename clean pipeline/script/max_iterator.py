# -*- coding: utf-8 -*-
"""
Created on Mon Nov 30 14:21:37 2026

@author: marsg
"""
from matplotlib.pyplot import subplots
import ECP_plots as ECP
import numpy as np

import load_default_params as ldp


def find_c_opt(radical,ax=None,passed_color=None):
    
    own_fig=ax is None

       
    
    
    c_int=np.linspace(0,10,501)# include last item (+1) or set endpoint=False to get even concentrations
    p_int= np.arange(0.5,50.5,0.1)
    
    C_int,P_int =np.meshgrid(c_int,p_int)
    Z_int=ECP.E_int(C_int,P_int,radical)
    
    # max_iterator
    #determine the maximum in C-direction, ie. at fixed P (min of E(C))
    #in addition pulls out the E(2mM) values 
    
    xdata=[]
    ydata=[]
    max_idx=[]
    Ratio=[]
    E_opt=[]
    E_2mM=[]
    for i in range(Z_int.shape[0]):
        # if E[i,0] >=E_max[-1]*0.95: # no border in this plot
        #     pass
        #else:
        sl=Z_int[i,:]# slice containing one row at fixed power. 
        ydata.append(P_int[i,0]) # y of optimum line 
        m=np.argmax(sl)      # find x index of optimum and store in list
        max_idx.append(m)       
        #print(sl)
        xdata.append(C_int[0,m]) #then translate index into value and store
        
        e_opt= sl[m] # accessing order correct? 
        #print(list(C[0,:]))
        e_2mM= sl[list(C_int[0,:]).index(2.0)] #if this line raises an error, this is likely because the meshgrid input c contains uneven values. make sure a clean 2.0 is in there   
        ratio= (e_opt/e_2mM)
        Ratio.append(ratio)
        E_opt.append(e_opt)
        E_2mM.append(e_2mM)
    
    
    if own_fig:
        Fig_ratio,ax= subplots(figsize=(16,9))
        
    ax.plot(p_int,Ratio,label=radical,color=passed_color)
    ax.axvline(2)
    ax.set_xlabel('Power in W',fontsize=17)
    ax.set_ylabel(r'$ \frac{E_{opt}}{E(2mM)}$',fontsize=19)
    ax.legend(fontsize=20,loc='lower right')