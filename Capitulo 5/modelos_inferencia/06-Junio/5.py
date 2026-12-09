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
    scaled_variable_1 = (variable_1-152)/(181-152)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-12.7792)/5.24723
    scaled_variable_4 = (variable_4-76.675)/16.5307
    y_1_1 = tanh (1.29215+ ((2*scaled_variable_1-1)*0.584144)+ ((2*scaled_variable_2-1)*-0.343622)+ (scaled_variable_3*-0.393581)+ (scaled_variable_4*-0.191721))
    y_1_2 = tanh (0.875123+ ((2*scaled_variable_1-1)*0.119718)+ ((2*scaled_variable_2-1)*-0.960206)+ (scaled_variable_3*-0.156658)+ (scaled_variable_4*-0.0730742))
    y_1_3 = tanh (3.7108+ ((2*scaled_variable_1-1)*-0.041101)+ ((2*scaled_variable_2-1)*-6.4051)+ (scaled_variable_3*-0.0606487)+ (scaled_variable_4*-0.14199))
    y_1_4 = tanh (2.55922+ ((2*scaled_variable_1-1)*-0.0158312)+ ((2*scaled_variable_2-1)*2.36303)+ (scaled_variable_3*0.110189)+ (scaled_variable_4*0.027666))
    y_1_5 = tanh (-1.18776+ ((2*scaled_variable_1-1)*0.0195861)+ ((2*scaled_variable_2-1)*-2.52378)+ (scaled_variable_3*0.0236977)+ (scaled_variable_4*0.0195571))
    scaled_variable_5 =  (1.14552+ (y_1_1*-1.13541)+ (y_1_2*2.2277)+ (y_1_3*-0.953874)+ (y_1_4*-1.81426)+ (y_1_5*-0.99708))
    demanda_media = 142.69848983680555
    demanda_desviacion = 27.531070677027145
    demanda_estandarizada = 2.3508711578735015 * scaled_variable_5 + (0.31108525577034574)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
