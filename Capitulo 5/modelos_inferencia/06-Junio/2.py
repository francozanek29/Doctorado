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
    y_1_1 = tanh (1.80697+ ((2*scaled_variable_1-1)*-3.88248)+ ((2*scaled_variable_2-1)*-1.08403)+ (scaled_variable_3*-3.096)+ (scaled_variable_4*-4.00184))
    y_1_2 = tanh (7.02513+ ((2*scaled_variable_1-1)*0.0128151)+ ((2*scaled_variable_2-1)*-12.3724)+ (scaled_variable_3*0.0671815)+ (scaled_variable_4*-0.342385))
    scaled_variable_5 =  (0.0756439+ (y_1_1*0.0910551)+ (y_1_2*-0.426971))
    demanda_media = 142.69848983680555
    demanda_desviacion = 27.531070677027145
    demanda_estandarizada = 2.3508711578735015 * scaled_variable_5 + (0.31108525577034574)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
