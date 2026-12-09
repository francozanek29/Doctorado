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
    y_1_1 = tanh (8.00885+ ((2*scaled_variable_1-1)*-9.49451)+ ((2*scaled_variable_2-1)*-0.743066)+ (scaled_variable_3*-0.234077)+ (scaled_variable_4*0.115738))
    y_1_2 = tanh (1.72299+ ((2*scaled_variable_1-1)*0.572628)+ ((2*scaled_variable_2-1)*-0.125633)+ (scaled_variable_3*-0.0444753)+ (scaled_variable_4*-0.545906))
    y_1_3 = tanh (6.52839+ ((2*scaled_variable_1-1)*0.060105)+ ((2*scaled_variable_2-1)*-11.6469)+ (scaled_variable_3*0.0871859)+ (scaled_variable_4*-0.297703))
    scaled_variable_5 =  (-0.585755+ (y_1_1*-0.303436)+ (y_1_2*0.842303)+ (y_1_3*-0.338013))
    demanda_media = 133.43681975512433
    demanda_desviacion = 27.78466256235121
    demanda_estandarizada = 2.822546425532821 * scaled_variable_5 + (0.7657706908309198)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
