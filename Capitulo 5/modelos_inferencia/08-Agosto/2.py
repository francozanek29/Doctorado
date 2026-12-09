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
    scaled_variable_1 = (variable_1-213)/(243-213)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-15.6478)/6.47039
    scaled_variable_4 = (variable_4-64.3515)/21.1327
    y_1_1 = tanh (-2.3417+ ((2*scaled_variable_1-1)*1.64928)+ ((2*scaled_variable_2-1)*-7.73402)+ (scaled_variable_3*-0.0460918)+ (scaled_variable_4*0.344638))
    y_1_2 = tanh (8.62051+ ((2*scaled_variable_1-1)*0.0607972)+ ((2*scaled_variable_2-1)*-14.5915)+ (scaled_variable_3*-0.0226892)+ (scaled_variable_4*-0.167125))
    scaled_variable_5 =  (0.0391382+ (y_1_1*-0.102839)+ (y_1_2*-0.36766))
    demanda_media = 127.30825218413979
    demanda_desviacion = 23.262713316449112
    demanda_estandarizada = 2.5014708821112897 * scaled_variable_5 + (0.36576764284171726)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
