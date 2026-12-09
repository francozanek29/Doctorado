#!/usr/bin/env python3
# Reparametrización algebraica posterior. No constituye un nuevo entrenamiento.

from math import tanh

def expression(inputs) : 

    if type(inputs) != list:
       print('Argument must be a list')
       exit()
    if len(inputs) != 4:
       print('Incorrect number of inputs')
       exit()
    variable_1=inputs[0]
    variable_2=inputs[1]
    variable_3=inputs[2]
    variable_4=inputs[3]
    scaled_variable_1 = (variable_1-244)/(273-244)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-17.272)/5.88214
    scaled_variable_4 = (variable_4-60.0288)/18.5681
    y_1_1 = tanh (2.14368+ ((2*scaled_variable_1-1)*2.03166)+ ((2*scaled_variable_2-1)*-2.00498)+ (scaled_variable_3*-0.204357)+ (scaled_variable_4*-0.154713))
    y_1_2 = tanh (-1.32245+ ((2*scaled_variable_1-1)*-4.0941)+ ((2*scaled_variable_2-1)*1.89438)+ (scaled_variable_3*-0.354846)+ (scaled_variable_4*-0.398555))
    y_1_3 = tanh (2.7924+ ((2*scaled_variable_1-1)*-4.00048)+ ((2*scaled_variable_2-1)*-0.101921)+ (scaled_variable_3*-0.115827)+ (scaled_variable_4*-0.233431))
    y_1_4 = tanh (1.18674+ ((2*scaled_variable_1-1)*4.69076)+ ((2*scaled_variable_2-1)*1.79359)+ (scaled_variable_3*0.838241)+ (scaled_variable_4*1.38701))
    y_1_5 = tanh (-2.18025+ ((2*scaled_variable_1-1)*-3.06427)+ ((2*scaled_variable_2-1)*2.19146)+ (scaled_variable_3*0.853715)+ (scaled_variable_4*0.947576))
    y_1_6 = tanh (-2.37348+ ((2*scaled_variable_1-1)*-1.52542)+ ((2*scaled_variable_2-1)*0.778791)+ (scaled_variable_3*2.02138)+ (scaled_variable_4*0.95021))
    y_1_7 = tanh (-5.01947+ ((2*scaled_variable_1-1)*7.65469)+ ((2*scaled_variable_2-1)*0.201113)+ (scaled_variable_3*0.0933142)+ (scaled_variable_4*0.146614))
    y_1_8 = tanh (2.07435+ ((2*scaled_variable_1-1)*1.04683)+ ((2*scaled_variable_2-1)*-0.66081)+ (scaled_variable_3*-1.5602)+ (scaled_variable_4*-0.617467))
    y_1_9 = tanh (-1.06902+ ((2*scaled_variable_1-1)*-1.24085)+ ((2*scaled_variable_2-1)*0.0596025)+ (scaled_variable_3*0.0936961)+ (scaled_variable_4*0.405364))
    y_1_10 = tanh (-1.3667+ ((2*scaled_variable_1-1)*-0.260729)+ ((2*scaled_variable_2-1)*1.80656)+ (scaled_variable_3*-0.0107008)+ (scaled_variable_4*0.15245))
    y_1_11 = tanh (0.672298+ ((2*scaled_variable_1-1)*0.349554)+ ((2*scaled_variable_2-1)*-0.543816)+ (scaled_variable_3*-0.0365989)+ (scaled_variable_4*-0.304397))
    y_1_12 = tanh (-1.53148+ ((2*scaled_variable_1-1)*2.78708)+ ((2*scaled_variable_2-1)*0.205632)+ (scaled_variable_3*0.146773)+ (scaled_variable_4*-0.0513352))
    y_1_13 = tanh (0.488668+ ((2*scaled_variable_1-1)*0.011461)+ ((2*scaled_variable_2-1)*-5.16628)+ (scaled_variable_3*0.0863243)+ (scaled_variable_4*0.187645))
    y_1_14 = tanh (-0.283894+ ((2*scaled_variable_1-1)*0.0303368)+ ((2*scaled_variable_2-1)*3.68676)+ (scaled_variable_3*-0.0872362)+ (scaled_variable_4*-0.217601))
    y_1_15 = tanh (-3.45776+ ((2*scaled_variable_1-1)*-0.126516)+ ((2*scaled_variable_2-1)*-3.02042)+ (scaled_variable_3*0.0532613)+ (scaled_variable_4*0.0592242))
    y_1_16 = tanh (3.18636+ ((2*scaled_variable_1-1)*-5.61097)+ ((2*scaled_variable_2-1)*-0.22836)+ (scaled_variable_3*-0.224288)+ (scaled_variable_4*0.0650271))
    y_1_17 = tanh (4.67737+ ((2*scaled_variable_1-1)*0.122425)+ ((2*scaled_variable_2-1)*-7.48736)+ (scaled_variable_3*-0.0101776)+ (scaled_variable_4*-0.10487))
    scaled_variable_5 =  (1.44552+ (y_1_1*-0.68156)+ (y_1_2*0.258587)+ (y_1_3*2.18169)+ (y_1_4*-0.194462)+ (y_1_5*-0.294783)+ (y_1_6*0.633514)+ (y_1_7*1.8057)+ (y_1_8*0.785686)+ (y_1_9*-1.19019)+ (y_1_10*-2.85284)+ (y_1_11*-2.8202)+ (y_1_12*2.38753)+ (y_1_13*1.09378)+ (y_1_14*1.44906)+ (y_1_15*1.87858)+ (y_1_16*1.70319)+ (y_1_17*-1.02744))
    demanda_media = 125.57046059027778
    demanda_desviacion = 22.642006832919154
    demanda_estandarizada = 2.4896203068909863 * scaled_variable_5 + (0.23388118592133975)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
