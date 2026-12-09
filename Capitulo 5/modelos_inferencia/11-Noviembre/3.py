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
    y_1_1 = tanh (-0.637274+ ((2*scaled_variable_1-1)*-1.12696)+ ((2*scaled_variable_2-1)*-0.166331)+ (scaled_variable_3*0.863274)+ (scaled_variable_4*0.795241))
    y_1_2 = tanh (-0.244703+ ((2*scaled_variable_1-1)*-0.193858)+ ((2*scaled_variable_2-1)*0.564526)+ (scaled_variable_3*0.104068)+ (scaled_variable_4*0.313215))
    y_1_3 = tanh (-0.53124+ ((2*scaled_variable_1-1)*-0.135929)+ ((2*scaled_variable_2-1)*1.21825)+ (scaled_variable_3*0.0554003)+ (scaled_variable_4*0.310227))
    scaled_variable_5 =  (0.3202+ (y_1_1*0.648127)+ (y_1_2*-2.34602)+ (y_1_3*1.87674))
    demanda_media = 128.47477554336805
    demanda_desviacion = 26.606620494828164
    demanda_estandarizada = 2.5191944242986017 * scaled_variable_5 + (0.30131502263469706)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
