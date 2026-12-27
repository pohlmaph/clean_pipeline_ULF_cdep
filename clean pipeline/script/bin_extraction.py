# -*- coding: utf-8 -*-
"""
Created on Fri Mar 13 07:12:00 2026

@author: marsg
"""

    
import matplotlib
from pylab import *
import pandas as pd 
import numpy as np
from glob import glob
from scipy.optimize import curve_fit
from pathlib import Path
import os
    
def get_paths():
    
        
    cwdir= Path.cwd()
    
    parent= cwdir.parent
    raw_dir= str(parent/'RAW')
    process_dir=str(parent/'process files')
    
    return raw_dir,process_dir,parent

raw_dir,process_dir,parent=get_paths()
    
def get_radicals(path=False):
    
    #raw_dir=get_paths()[0]
    folders= glob(raw_dir+'\\*')
    radicals=[]
    for folder in folders:
        if '.txt' in folder: continue
        rname=folder[folder.rfind('\\')+1:]
        radicals.append(rname)
        radicals.sort()
    if path==False:    
        return radicals
    elif path==True: 
        return folders


    # sorts the data into groups based on conditions
    # here: to get radicals of the 1st and 2nd generation measurements (1st: 92 uT, 2nd: 700 uT)

def get_old_radicals(radicals):
    old_radicals=[]
    for radical in radicals: 
        
        if radical.find('old')!= -1: 
            old_radicals.append(radical)
    return old_radicals
    



def get_new_radicals(radicals):
    new_radicals=[]
    for radical in radicals: 
        
        if radical.find('old')== -1: 
            new_radicals.append(radical)
    return new_radicals
    


def sort_radicals(old,new,radicals):
    
    if old==True and new ==False:
        output= get_old_radicals(radicals)
        
        print('used 1st generation datasets')
        
    if old==True and new ==True:
        output= radicals
        
        print('used 1st and 2nd generation datasets')
        
    if old == False and new==True: 
        output = get_new_radicals(radicals)
        
        print('used 2nd generation datasets')
        
    return output
            
#%%
    
def load_single_file(radical=get_radicals()[0]):
    radical_path=get_radicals(path=True)
    fnames,concs=load_files(radical)
    parameters= get_pnames(fnames[0]) 
    
    print("parameters:", parameters)
    return radical_path, fnames, concs,parameters,

def load_files(radical, folder='default'):
    
    # takes your custom data folder as optional argument,
    
    
    if folder=='default':
        filenames=glob(str(raw_dir)+'\\'+radical+'\\*charac.csv')
        concs=[]
        files=[]
        for file in filenames: 
            string= file[file.rfind('\\')+1:file.rfind('mM')]
            #print(file)
            #print(string)
            concs.append(float(string))
            files.append(file)
    else: filenames= glob(folder+'*charac.csv')
    
    return filenames,concs

def get_pnames(filename):
    # takes a single filename, e.g. filenames[0]
    
    dF=pd.read_csv(filename)
    
    pnames=list(dF.columns)
    
    return pnames


    
    
def extract_cwise(pname,concs,filenames,out=False,bl_corr='on',save=False,signal=True,bl_constant=23):
    #combines values and errors, but only for one parameter at a time
    #args= locals()
    
    data_list = []
    
    pairs = sorted(zip(concs, filenames))
    concs = [c for c, _ in pairs]
    filenames = [f for _, f in pairs]
        
    #extract baseline -duplicate code with pname = baseline
    
    
        
    bls=[]
    for file in filenames:
        dF = pd.read_csv(file,header=0)
        
        if ' baseline' in dF.columns:
            bls.append(dF[' baseline'].values[0])
            
            
        else: print('baseline value was not passed in csv. file')
            #data_list.append(np.full(len(dF), np.nan))
    
    
    
    for file in filenames:
        dF = pd.read_csv(file,header=0)
    
        if pname in dF.columns:
            data_list.append(dF[pname].values)
        else:
            # create NaN row with correct length
            data_list.append(np.full(len(dF), np.nan))
    
    # sanity check- this is a help for detecting mistakes in the concentrations passed from upstream 
    if len(data_list) != len(concs):
        raise ValueError(
            f"Mismatch: {len(data_list)} files but {len(concs)} concentrations" )
        print(' check if concentration detection or concs passed from upstream are correct')
   
    ex_dF=pd.DataFrame(data_list,index=concs).sort_index()  
    
    # only assign column names if matching
    if len(ex_dF.columns) == 5:
        ex_dF.columns = ['values', 'ubound', 'lbound', 'dev', 'perc']
   
    
   #___________!!!_____________  
    
    
    ### corrections 
    
    #tp90 correction
    
    if pname == ' E_max':
        ex_dF['values']=ex_dF['values']/0.9
        # It is debatable, if we apply the tp90 correction also for the standard deviation,etc. I chose not to, as I interpret the errors as instrument related and not of sample origin. 
        
        
        #baseline correction by average baseline
        if bl_corr=='on':
            
            av=np.average(bls)
             
            ex_dF['values'] = [value * b / av for value, b in zip(ex_dF['values'], bls)]
    
        elif bl_corr=='constant':
            
            c=bl_constant
            ex_dF['values'] = [value * b / c for value, b in zip(ex_dF['values'], bls)]
            
        elif bl_corr=='off': pass
    
        else: print(f'an unmatching keyword bl_corr was passed:bl_corr= {bl_corr}')
        
        if signal== True:
            
            I_vals= [value * b for value, b in zip(ex_dF['values'], bls)]
            extract_cwise.I_vals=I_vals
            
    # TODO: embedd sweep variable correction factor for x1, x2,x3 and        
            
    if save==True:    
        if pname==' P1/2': ex_dF.to_csv(process_dir+ "\\ex_cwise_P_12.csv",sep='\t')
        elif pname !=' P_1/2':ex_dF.to_csv(process_dir+ "\\ex_cwise_{pname}.csv",sep='\t')
    
    
    if out==True: print(ex_dF)
    
    
    return ex_dF
    

def get_Emax(radical,bl_mode='old',bl_constant=23,bl_scale=True):
    
    ## condtions relevant only if bl_mode = 'old':
        
    if bl_mode == 'old':
      
        if radical.find('old')!=-1:
            blc= 'on'
           # print( f"baseline_correction enabled for {radical}")
        else: blc ='off'
    
    elif bl_mode=='on': blc='on'
    elif bl_mode=='off': blc='off'
    elif bl_mode== 'constant': blc= 'constant'
    else: print(f'unknown kw bl_mode={bl_mode} was passed')
    
    fnames,conc_ul=load_files(radical)# loads the file
    
    x1_dF= extract_cwise(' x1',conc_ul,fnames,out=False,)
    scale_list=['4-Oxo-15N-TEMPO_old','4-Amino-15N-TEMPO_old','4-Oxo-14N-TEMPO_old']

    if radical in scale_list and bl_scale==True: 
        Bp_ratio= np.average(x1_dF['values'])/1.91 # averaged Bp for nitroxides-> correct for Bp change 
        
        bl_constant= bl_constant*Bp_ratio
        
        print(f'baseline was scaled to Bp for {radical}') 
    else: print(f'baseline was not scaled to Bp for {radical}') 
    
    ex_dF= extract_cwise(' E_max',conc_ul,fnames,out=False,bl_corr=blc,bl_constant=bl_constant)
    
   
    return ex_dF
    
    
def get_value_dF(filenames,concs,row='values'): # deprecated, but in Line with old pipeline
    
    #takes: list of filenames and list of respective concentrations
    #takes values for all parameters but returns only values or  upper bound, etc. based on the row keyword
    
    data_list=[]
    for file in filenames:
        dF=pd.read_csv(file)
        if row=='values':
            data_list.append(dF.iloc[0])# takes only the first row with values
        if row=='ubound':
            data_list.append(dF.iloc[1])# takes only the second row with values
        if row=='lbound':
            data_list.append(dF.iloc[2])# takes only the third row with values    
        if row=='dev':
            data_list.append(dF.iloc[3])# takes only the fourth row with values
    
    value_dF=pd.DataFrame(data=data_list,index=concs).sort_index()
    value_dF.to_csv(process_dir+'\\value_dF.csv',sep='\t')
    
    return value_dF

