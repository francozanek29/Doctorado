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
    y_1_1 = tanh (-1.02508+ ((2*scaled_variable_1-1)*1.98229)+ ((2*scaled_variable_2-1)*-0.00504256)+ (scaled_variable_3*-1.65391)+ (scaled_variable_4*-2.31573))
    y_1_2 = tanh (2.88576+ ((2*scaled_variable_1-1)*0.0596849)+ ((2*scaled_variable_2-1)*-4.57211)+ (scaled_variable_3*0.0245058)+ (scaled_variable_4*-0.0565802))
    y_1_3 = tanh (-0.194087+ ((2*scaled_variable_1-1)*-0.0791267)+ ((2*scaled_variable_2-1)*-1.87327)+ (scaled_variable_3*0.0379697)+ (scaled_variable_4*0.0252813))
    y_1_4 = tanh (-2.27715+ ((2*scaled_variable_1-1)*0.0327968)+ ((2*scaled_variable_2-1)*-1.86287)+ (scaled_variable_3*-0.0119229)+ (scaled_variable_4*-0.0776579))
    y_1_5 = tanh (1.12479+ ((2*scaled_variable_1-1)*0.0646984)+ ((2*scaled_variable_2-1)*-1.65738)+ (scaled_variable_3*-0.00672836)+ (scaled_variable_4*-0.047489))
    scaled_variable_5 =  (0.611214+ (y_1_1*-0.148207)+ (y_1_2*-1.46004)+ (y_1_3*-1.22361)+ (y_1_4*1.62649)+ (y_1_5*2.7229))
    demanda_media = 128.57915727459016
    demanda_desviacion = 25.02204741070894
    demanda_estandarizada = 3.1103769696596117 * scaled_variable_5 + (-0.057355709188526866)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
