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
    y_1_1 = tanh (6.825+ ((2*scaled_variable_1-1)*-0.143538)+ ((2*scaled_variable_2-1)*-11.8277)+ (scaled_variable_3*0.10761)+ (scaled_variable_4*-0.190192))
    y_1_2 = tanh (-3.74442+ ((2*scaled_variable_1-1)*-2.08406)+ ((2*scaled_variable_2-1)*2.92192)+ (scaled_variable_3*-0.655784)+ (scaled_variable_4*-2.77874))
    y_1_3 = tanh (-0.0371027+ ((2*scaled_variable_1-1)*-1.36353)+ ((2*scaled_variable_2-1)*1.57504)+ (scaled_variable_3*1.57528)+ (scaled_variable_4*-2.16838))
    y_1_4 = tanh (-0.778674+ ((2*scaled_variable_1-1)*-1.79988)+ ((2*scaled_variable_2-1)*3.14267)+ (scaled_variable_3*-0.749823)+ (scaled_variable_4*-2.65528))
    y_1_5 = tanh (-0.34525+ ((2*scaled_variable_1-1)*-0.762457)+ ((2*scaled_variable_2-1)*0.495215)+ (scaled_variable_3*0.0188621)+ (scaled_variable_4*-0.870809))
    scaled_variable_5 =  (0.111195+ (y_1_1*-0.494631)+ (y_1_2*-0.202299)+ (y_1_3*-0.121655)+ (y_1_4*-0.252522)+ (y_1_5*0.695958))
    demanda_media = 127.30825218413979
    demanda_desviacion = 23.262713316449112
    demanda_estandarizada = 2.5014708821112897 * scaled_variable_5 + (0.36576764284171726)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
