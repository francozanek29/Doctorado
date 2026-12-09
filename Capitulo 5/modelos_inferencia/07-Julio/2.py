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
    y_1_1 = tanh (-0.530969+ ((2*scaled_variable_1-1)*0.347471)+ ((2*scaled_variable_2-1)*1.09114)+ (scaled_variable_3*-0.00589853)+ (scaled_variable_4*0.530084))
    y_1_2 = tanh (0.750123+ ((2*scaled_variable_1-1)*-0.437572)+ ((2*scaled_variable_2-1)*-1.77155)+ (scaled_variable_3*0.194893)+ (scaled_variable_4*-0.517323))
    scaled_variable_5 =  (-0.13849+ (y_1_1*-1.38328)+ (y_1_2*-1.49784))
    demanda_media = 133.04336458333333
    demanda_desviacion = 25.76744144179894
    demanda_estandarizada = 2.644519447299952 * scaled_variable_5 + (0.7276677220366523)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
