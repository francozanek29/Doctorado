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
    scaled_variable_1 = (variable_1-305)/(334-305)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-20.742)/5.45665
    scaled_variable_4 = (variable_4-67.4757)/19.7179
    y_1_1 = tanh (4.76779+ ((2*scaled_variable_1-1)*0.0531083)+ ((2*scaled_variable_2-1)*4.4242)+ (scaled_variable_3*-0.0259412)+ (scaled_variable_4*0.0068539))
    y_1_2 = tanh (-0.261688+ ((2*scaled_variable_1-1)*-0.254512)+ ((2*scaled_variable_2-1)*0.653103)+ (scaled_variable_3*0.135588)+ (scaled_variable_4*0.0828284))
    scaled_variable_5 =  (1.18656+ (y_1_1*-1.1537)+ (y_1_2*1.00111))
    demanda_media = 128.47477554336805
    demanda_desviacion = 26.606620494828164
    demanda_estandarizada = 2.5191944242986017 * scaled_variable_5 + (0.30131502263469706)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
