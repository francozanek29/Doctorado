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
    scaled_variable_1 = (variable_1-60)/(90-60)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-20.5528)/4.20795
    scaled_variable_4 = (variable_4-82.9395)/13.5099
    y_1_1 = tanh (4.33249+ ((2*scaled_variable_1-1)*0.0825048)+ ((2*scaled_variable_2-1)*3.937)+ (scaled_variable_3*0.0436715)+ (scaled_variable_4*0.00392431))
    y_1_2 = tanh (2.27875+ ((2*scaled_variable_1-1)*-0.916212)+ ((2*scaled_variable_2-1)*-0.0704186)+ (scaled_variable_3*-1.38503)+ (scaled_variable_4*-0.885693))
    y_1_3 = tanh (0.11169+ ((2*scaled_variable_1-1)*-0.078189)+ ((2*scaled_variable_2-1)*-0.327859)+ (scaled_variable_3*-0.106829)+ (scaled_variable_4*-0.0608667))
    scaled_variable_5 =  (0.604108+ (y_1_1*-1.15618)+ (y_1_2*0.598287)+ (y_1_3*-1.75621))
    demanda_media = 132.72372530241935
    demanda_desviacion = 25.907874161208102
    demanda_estandarizada = 2.7819727528211478 * scaled_variable_5 + (0.31284985588345543)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
