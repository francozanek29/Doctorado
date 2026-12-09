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
    scaled_variable_1 = (variable_1-274)/(304-274)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-18.8122)/6.22717
    scaled_variable_4 = (variable_4-61.7234)/20.6871
    y_1_1 = tanh (1.31655+ ((2*scaled_variable_1-1)*-0.944242)+ ((2*scaled_variable_2-1)*-0.437433)+ (scaled_variable_3*-1.37158)+ (scaled_variable_4*-0.230533))
    y_1_2 = tanh (1.2075+ ((2*scaled_variable_1-1)*-0.00697836)+ ((2*scaled_variable_2-1)*-2.751)+ (scaled_variable_3*0.407679)+ (scaled_variable_4*-0.256006))
    y_1_3 = tanh (-0.308067+ ((2*scaled_variable_1-1)*-0.557639)+ ((2*scaled_variable_2-1)*-0.995373)+ (scaled_variable_3*1.75376)+ (scaled_variable_4*-0.0585056))
    scaled_variable_5 =  (0.265882+ (y_1_1*-0.100276)+ (y_1_2*-0.367325)+ (y_1_3*0.0920673))
    demanda_media = 128.57915727459016
    demanda_desviacion = 25.02204741070894
    demanda_estandarizada = 3.1103769696596117 * scaled_variable_5 + (-0.057355709188526866)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
