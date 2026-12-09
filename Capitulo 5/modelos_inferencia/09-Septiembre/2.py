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
    y_1_1 = tanh (-1.64202+ ((2*scaled_variable_1-1)*-0.433338)+ ((2*scaled_variable_2-1)*-8.64237)+ (scaled_variable_3*0.035552)+ (scaled_variable_4*0.658136))
    y_1_2 = tanh (-8.16933+ ((2*scaled_variable_1-1)*0.0965528)+ ((2*scaled_variable_2-1)*13.6817)+ (scaled_variable_3*0.0172052)+ (scaled_variable_4*0.102657))
    scaled_variable_5 =  (0.0792696+ (y_1_1*-0.143277)+ (y_1_2*0.341))
    demanda_media = 125.57046059027778
    demanda_desviacion = 22.642006832919154
    demanda_estandarizada = 2.4896203068909863 * scaled_variable_5 + (0.23388118592133975)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
