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
    y_1_1 = tanh (-0.553283+ ((2*scaled_variable_1-1)*-0.00825347)+ ((2*scaled_variable_2-1)*-1.57942)+ (scaled_variable_3*-0.00877335)+ (scaled_variable_4*-0.0359927))
    y_1_2 = tanh (0.425901+ ((2*scaled_variable_1-1)*0.0129748)+ ((2*scaled_variable_2-1)*0.557102)+ (scaled_variable_3*0.00380194)+ (scaled_variable_4*0.0125634))
    y_1_3 = tanh (-4.19484+ ((2*scaled_variable_1-1)*0.0783311)+ ((2*scaled_variable_2-1)*7.14441)+ (scaled_variable_3*0.0677325)+ (scaled_variable_4*0.132599))
    scaled_variable_5 =  (2.65962+ (y_1_1*-3.76577)+ (y_1_2*-9.27608)+ (y_1_3*0.972117))
    demanda_media = 127.30825218413979
    demanda_desviacion = 23.262713316449112
    demanda_estandarizada = 2.5014708821112897 * scaled_variable_5 + (0.36576764284171726)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
