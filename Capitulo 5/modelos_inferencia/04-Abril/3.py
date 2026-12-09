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
    scaled_variable_1 = (variable_1-91)/(120-91)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-17.9337)/4.16437
    scaled_variable_4 = (variable_4-82.4655)/12.9043
    y_1_1 = tanh (3.7927+ ((2*scaled_variable_1-1)*0.00672444)+ ((2*scaled_variable_2-1)*-6.39755)+ (scaled_variable_3*-0.0219123)+ (scaled_variable_4*-0.022801))
    y_1_2 = tanh (0.459744+ ((2*scaled_variable_1-1)*-0.00500757)+ ((2*scaled_variable_2-1)*1.67941)+ (scaled_variable_3*-0.0100917)+ (scaled_variable_4*0.0171634))
    y_1_3 = tanh (0.174589+ ((2*scaled_variable_1-1)*0.00656981)+ ((2*scaled_variable_2-1)*0.560893)+ (scaled_variable_3*-0.000572818)+ (scaled_variable_4*0.00816557))
    scaled_variable_5 =  (1.03661+ (y_1_1*-1.18667)+ (y_1_2*3.57534)+ (y_1_3*-8.59005))
    demanda_media = 124.32621527777778
    demanda_desviacion = 22.937777417501582
    demanda_estandarizada = 2.372309182775522 * scaled_variable_5 + (0.2546142381591887)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
