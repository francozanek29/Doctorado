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
    scaled_variable_1 = (variable_1-121)/(151-121)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-14.5262)/4.17368
    scaled_variable_4 = (variable_4-83.0171)/11.6871
    y_1_1 = tanh (0.591748+ ((2*scaled_variable_1-1)*0.000847835)+ ((2*scaled_variable_2-1)*-1.21471)+ (scaled_variable_3*0.065468)+ (scaled_variable_4*-0.313215))
    y_1_2 = tanh (0.564874+ ((2*scaled_variable_1-1)*0.0713812)+ ((2*scaled_variable_2-1)*-0.524177)+ (scaled_variable_3*0.0100831)+ (scaled_variable_4*-0.177689))
    scaled_variable_5 =  (-1.03876+ (y_1_1*-2.11593)+ (y_1_2*3.44568))
    demanda_media = 133.43681975512433
    demanda_desviacion = 27.78466256235121
    demanda_estandarizada = 2.822546425532821 * scaled_variable_5 + (0.7657706908309198)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
