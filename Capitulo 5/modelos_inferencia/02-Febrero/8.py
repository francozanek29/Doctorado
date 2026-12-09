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
    scaled_variable_1 = (variable_1-32)/(59-32)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-22.2989)/4.41394
    scaled_variable_4 = (variable_4-76.5219)/15.8365
    y_1_1 = tanh (-3.64402+ ((2*scaled_variable_1-1)*2.01801)+ ((2*scaled_variable_2-1)*4.46328)+ (scaled_variable_3*-0.403205)+ (scaled_variable_4*-2.29961))
    y_1_2 = tanh (0.543534+ ((2*scaled_variable_1-1)*-1.01136)+ ((2*scaled_variable_2-1)*-0.749706)+ (scaled_variable_3*0.151879)+ (scaled_variable_4*-0.759981))
    y_1_3 = tanh (4.61996+ ((2*scaled_variable_1-1)*0.0930112)+ ((2*scaled_variable_2-1)*-7.05222)+ (scaled_variable_3*0.276331)+ (scaled_variable_4*0.23252))
    y_1_4 = tanh (1.36949+ ((2*scaled_variable_1-1)*-1.60251)+ ((2*scaled_variable_2-1)*1.25073)+ (scaled_variable_3*0.0751194)+ (scaled_variable_4*-0.307409))
    y_1_5 = tanh (0.459521+ ((2*scaled_variable_1-1)*-0.101661)+ ((2*scaled_variable_2-1)*2.08826)+ (scaled_variable_3*0.0582321)+ (scaled_variable_4*0.0401615))
    y_1_6 = tanh (-0.164606+ ((2*scaled_variable_1-1)*0.303543)+ ((2*scaled_variable_2-1)*0.316143)+ (scaled_variable_3*-0.317786)+ (scaled_variable_4*0.187884))
    y_1_7 = tanh (-1.44337+ ((2*scaled_variable_1-1)*3.0857)+ ((2*scaled_variable_2-1)*-2.35914)+ (scaled_variable_3*-0.515018)+ (scaled_variable_4*-3.07959))
    y_1_8 = tanh (0.411903+ ((2*scaled_variable_1-1)*-0.115023)+ ((2*scaled_variable_2-1)*0.456941)+ (scaled_variable_3*0.122592)+ (scaled_variable_4*-0.0197985))
    scaled_variable_5 =  (1.62091+ (y_1_1*-0.162069)+ (y_1_2*-0.703919)+ (y_1_3*-0.688353)+ (y_1_4*0.353185)+ (y_1_5*2.10366)+ (y_1_6*-2.53862)+ (y_1_7*-0.121388)+ (y_1_8*-6.10458))
    demanda_media = 134.61861867559523
    demanda_desviacion = 26.324459508053014
    demanda_estandarizada = 2.545674298820823 * scaled_variable_5 + (0.17188885959920905)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
