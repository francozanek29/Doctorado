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
    scaled_variable_1 = (variable_1-182)/(212-182)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-12.9834)/5.76757
    scaled_variable_4 = (variable_4-72.7392)/18.6126
    y_1_1 = tanh (0.258873+ ((2*scaled_variable_1-1)*-0.220836)+ ((2*scaled_variable_2-1)*-0.461327)+ (scaled_variable_3*0.00924565)+ (scaled_variable_4*-0.500052))
    y_1_2 = tanh (0.529627+ ((2*scaled_variable_1-1)*-0.28933)+ ((2*scaled_variable_2-1)*-1.26438)+ (scaled_variable_3*0.148857)+ (scaled_variable_4*-0.43906))
    y_1_3 = tanh (0.329961+ ((2*scaled_variable_1-1)*-0.12595)+ ((2*scaled_variable_2-1)*0.162252)+ (scaled_variable_3*-0.0330825)+ (scaled_variable_4*-0.428839))
    scaled_variable_5 =  (0.293491+ (y_1_1*2.71088)+ (y_1_2*-1.96045)+ (y_1_3*-1.44586))
    demanda_media = 133.04336458333333
    demanda_desviacion = 25.76744144179894
    demanda_estandarizada = 2.644519447299952 * scaled_variable_5 + (0.7276677220366523)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
