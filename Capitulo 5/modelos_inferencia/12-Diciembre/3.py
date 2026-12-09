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
    scaled_variable_1 = (variable_1-335)/(365-335)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-22.7534)/5.02763
    scaled_variable_4 = (variable_4-72.162)/17.4865
    y_1_1 = tanh (2.97057+ ((2*scaled_variable_1-1)*0.086986)+ ((2*scaled_variable_2-1)*-4.5259)+ (scaled_variable_3*-0.0747425)+ (scaled_variable_4*-0.0594743))
    y_1_2 = tanh (0.102047+ ((2*scaled_variable_1-1)*0.033998)+ ((2*scaled_variable_2-1)*-0.622682)+ (scaled_variable_3*-0.00226652)+ (scaled_variable_4*-0.00198293))
    y_1_3 = tanh (0.263013+ ((2*scaled_variable_1-1)*-0.0188931)+ ((2*scaled_variable_2-1)*1.77565)+ (scaled_variable_3*-0.00496237)+ (scaled_variable_4*-0.0298672))
    scaled_variable_5 =  (-0.441546+ (y_1_1*-1.25629)+ (y_1_2*7.64589)+ (y_1_3*3.34199))
    demanda_media = 131.3760012511727
    demanda_desviacion = 26.63309515913722
    demanda_estandarizada = 2.4312232436035655 * scaled_variable_5 + (0.22104072822371898)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
