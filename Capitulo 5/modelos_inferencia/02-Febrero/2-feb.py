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
    y_1_1 = tanh (-0.590244+ ((2*scaled_variable_1-1)*-0.0418581)+ ((2*scaled_variable_2-1)*0.626102)+ (scaled_variable_3*-2.21183)+ (scaled_variable_4*0.549174))
    y_1_2 = tanh (0.686521+ ((2*scaled_variable_1-1)*0.510427)+ ((2*scaled_variable_2-1)*-1.87051)+ (scaled_variable_3*-0.224128)+ (scaled_variable_4*-0.578549))
    scaled_variable_5 =  (0.100352+ (y_1_1*-0.138263)+ (y_1_2*-0.419995))
    demanda_media = 134.61861867559523
    demanda_desviacion = 26.324459508053014
    demanda_estandarizada = 2.545674298820823 * scaled_variable_5 + (0.17188885959920905)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
