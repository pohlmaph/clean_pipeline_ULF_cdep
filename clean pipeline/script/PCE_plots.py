# -*- coding: utf-8 -*-
"""
Created on Mon Nov 30 11:37:44 2026

@author: marsg
"""
import numpy as np

from matplotlib.pyplot import subplots
from matplotlib.pyplot import figure
from matplotlib import pyplot as plt
import pandas as pd



from pandas import DataFrame

import bin_extraction as ex
import fixed_P_plot as fpp
import processing_functions as prc 


#reverse function
def p_E(e_max,p_12,e):
    
    p=1/(((e_max-1)/(e-1))-1)*p_12
    # if p>=20 or p<0:
    #     return 0
    #else: 
    return(p)


def Pint_II(C,E,radical,cutoff=True, clims=[0,25]): #cutoff = [lower cut, upper cut]
    P_values = np.zeros_like(C, dtype=float)
   
    
    # Loop over each combination of c and p#
    #print(C)
    meshC=C[0,:]# X as output from meshgrid (order important for array orientation) 
    meshE=E[:,0]# Y 
    #print(C)
    #print(E)
    
    #keep outside the loop, otherwise it keeps the kernel busy for a while
    # get interpolated E_max and P_1/2 values
    E_max_params = fpp.E_max_int(radical,plot=False)[0]
    P_12_params =  fpp.P_12_int(radical,plot=False)[0]
    
    for i in range(len(meshE)):
        for j in range(len(meshC)):
            Enhancement = meshE[i]
            concentration = meshC[j]
            #print(concentration)
            
            #removes all values > |E_max|
            
               # print(E_max)
               # print(Enhancement)                     
            # interpolate values for the given concentration
            E_max= fpp.E_max_int.func(concentration,*E_max_params)
            P_12= prc.lin_fit.lin_func(concentration,*P_12_params)
            #print(E_max)
            #print(P_12)
            
            # print('i:', i)
            # print('j:',j)
            #print('_')
            
            
            # Calculate required power
            
            p= p_E(E_max,P_12,-Enhancement)
            
            
            # Cuts off data outside range (not necessary for 2D colormap plot)
            # should be True for 3D surface/wireframe plots !
                        
            if cutoff==True:
                if abs(Enhancement)>=abs(E_max):
                    P_values[i,j] = clims[1]
        
                else: 
                    if p< clims[0]: P_values[i, j] = clims[1] # Often the error message refers to here. 
                        # The reason is, that the iteration order from the maual for loops must match the array shape.
                        #if i tries to fill the result in the wrong direction it runs out of bounds
                        #solution: just change the order in the accessor from  [i, j] to [j,i]
                        # this often happens when x and y are flipped or the ratio of len(x) and len(y) turns over.    
                        #Note that p is set to cutoff[1] for both positive and negative outliers. Might be different in different contexts.  
                    elif p>clims[1]: P_values[i, j] = clims[1]
                    else: P_values[i, j] = p
            elif cutoff==False:
                if abs(Enhancement)>abs(E_max):
                    P_values[i,j] = clims[1]+1# this is the difference between P_int_I and O_intII 
                    # Actually this value should be assigned to None. But None raised problems with the min_iterator,so the None assignment is introduced later. 
                    # Fix this by integrating the min finder in the big P_int loop or adapt the iterator to deal with None.
                else: P_values[i, j] = p
    return P_values, clims

#%% 2D P-CE color+contour plot


def PCE_colormap(radical, ax=None):
    
    own_fig= ax is None
    
    if own_fig: Fig,ax= subplots(figsize=(16,9))

    e=np.arange(0,180,0.1)
    c=np.arange(0.25,10,0.01)
    C,E =np.meshgrid(c,e)
    
    #cutoff=[0,100]
    
    Z,clims10=Pint_II(C,E,radical,cutoff=True,clims=[0,10000])# check if P_int applies the cutoff 
    
    levels=list(np.arange(1,6,1))+list(np.arange(10,120,10))+list(np.arange(200,500,100))# defines the position of the levels, level spacing is given by the last argument
    # levels.append(200)
    # levels.append(300)
    # levels.append(400)
    # levels.append(500)
    
    E_max_params = fpp.E_max_int(radical,plot=False)[0]
    E_max_int= np.abs(fpp.E_max_int.func(c,*E_max_params))
    ax.plot(c,E_max_int, color='red', label= 'E_max_border')
    
    #determine the minimum in C-direction, ie. at fixed E (min of E(P) is always also a min of E(c))
    #recheck
    #min_iterator
    
    xdata=[]
    ydata=[]
    min_idx=[]
    for i in range(Z.shape[0]):
        if E[i,0] >=E_max_int[-1]*0.95:
            pass
        else:
            sl=Z[i,:]
            ydata.append(E[i,0])
            m=np.argmin(sl)
            min_idx.append(m)
            #print(sl)
            xdata.append(C[0,m])
        
    #print('minima=',minima)
    #print(ydata)
    ax.plot(xdata,ydata,color='Green',label='Minima of P(C) at fixed E')
    #ax.legend(loc='upper right')
    
    #min_dict=dict(zip(xdata,ydata))
    #np.save(Radical_name+'_min_dict_ABS.npy',min_dict)
    
    for i in range(Z.shape[0]):
        for j in range(Z.shape[1]):
            
            if Z[i,j] == clims10[1]:
                Z[i,j]=None
        else: pass
    
    from matplotlib import colors,pyplot
    pcm= ax.pcolormesh(C,E,Z,cmap='coolwarm',norm=colors.LogNorm(vmin=3,vmax=200),shading='auto',rasterized=True)
    #if own_fig: Fig.colorbar(pcm,ax=ax, extend='max')
    
    cmap = pyplot.get_cmap('inferno')# colormap for height lines
    #level_colors= [cmap(value) for value in np.linspace(0,1,len(levels))] 
    
    ax.contour(C,E,Z,levels,colors='black',alpha=0.6,rasterized=True)
    #axe10.axvline(2, label='2 mM concentration', color='yellow')
    ax.set_xlabel('X: concentration in mM')
    ax.set_ylabel('Y: Enhancement |E|')
    ax.set_title('Z: Power P')
    #ax.text(1,E_max_int[-1]*0.95,'E_max limit',color='red')#
    
    
    
    if own_fig:
        Fig.suptitle(radical, fontsize=15)
        Fig.tight_layout
    return pcm 
