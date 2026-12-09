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
    scaled_variable_1 = (variable_1-274)/(304-274)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-18.8122)/6.22717
    scaled_variable_4 = (variable_4-61.7234)/20.6871
    y_1_1 = tanh (0.49531+ ((2*scaled_variable_1-1)*-0.0764207)+ ((2*scaled_variable_2-1)*0.390975)+ (scaled_variable_3*-1.11003)+ (scaled_variable_4*-0.0691122))
    y_1_2 = tanh (1.13519+ ((2*scaled_variable_1-1)*-0.0895803)+ ((2*scaled_variable_2-1)*-2.73093)+ (scaled_variable_3*0.407131)+ (scaled_variable_4*-0.290898))
    scaled_variable_5 =  (0.252786+ (y_1_1*-0.194319)+ (y_1_2*-0.369279))
    demanda_media = 128.57915727459016
    demanda_desviacion = 25.02204741070894
    demanda_estandarizada = 3.1103769696596117 * scaled_variable_5 + (-0.057355709188526866)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
