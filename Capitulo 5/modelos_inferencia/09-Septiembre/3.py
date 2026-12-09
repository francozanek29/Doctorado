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
    y_1_1 = tanh (-0.121099+ ((2*scaled_variable_1-1)*0.00780032)+ ((2*scaled_variable_2-1)*-0.561995)+ (scaled_variable_3*0.0121588)+ (scaled_variable_4*0.0020026))
    y_1_2 = tanh (0.410525+ ((2*scaled_variable_1-1)*-0.00527932)+ ((2*scaled_variable_2-1)*1.74605)+ (scaled_variable_3*-0.0451127)+ (scaled_variable_4*-0.0108282))
    y_1_3 = tanh (3.85284+ ((2*scaled_variable_1-1)*0.0176552)+ ((2*scaled_variable_2-1)*-6.34288)+ (scaled_variable_3*0.0211535)+ (scaled_variable_4*-0.00947749))
    scaled_variable_5 =  (0.700682+ (y_1_1*7.82678)+ (y_1_2*3.26716)+ (y_1_3*-1.0967))
    demanda_media = 125.57046059027778
    demanda_desviacion = 22.642006832919154
    demanda_estandarizada = 2.4896203068909863 * scaled_variable_5 + (0.23388118592133975)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
