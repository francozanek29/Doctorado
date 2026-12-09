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
    y_1_1 = tanh (-0.278227+ ((2*scaled_variable_1-1)*1.43884)+ ((2*scaled_variable_2-1)*-3.89469)+ (scaled_variable_3*0.697411)+ (scaled_variable_4*1.8955))
    y_1_2 = tanh (-7.8913+ ((2*scaled_variable_1-1)*-0.031354)+ ((2*scaled_variable_2-1)*13.4278)+ (scaled_variable_3*-0.0173133)+ (scaled_variable_4*0.173863))
    scaled_variable_5 =  (0.087322+ (y_1_1*-0.118001)+ (y_1_2*0.357559))
    demanda_media = 124.32621527777778
    demanda_desviacion = 22.937777417501582
    demanda_estandarizada = 2.372309182775522 * scaled_variable_5 + (0.2546142381591887)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
