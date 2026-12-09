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
    scaled_variable_1 = (variable_1-152)/(181-152)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-12.7792)/5.24723
    scaled_variable_4 = (variable_4-76.675)/16.5307
    y_1_1 = tanh (6.71732+ ((2*scaled_variable_1-1)*0.0646302)+ ((2*scaled_variable_2-1)*-11.7562)+ (scaled_variable_3*0.0679396)+ (scaled_variable_4*-0.437275))
    y_1_2 = tanh (-1.5022+ ((2*scaled_variable_1-1)*4.14375)+ ((2*scaled_variable_2-1)*-0.0922843)+ (scaled_variable_3*3.72201)+ (scaled_variable_4*3.71494))
    y_1_3 = tanh (-2.13768+ ((2*scaled_variable_1-1)*-1.31211)+ ((2*scaled_variable_2-1)*1.49958)+ (scaled_variable_3*-1.60603)+ (scaled_variable_4*2.96405))
    scaled_variable_5 =  (0.0734625+ (y_1_1*-0.43433)+ (y_1_2*-0.0952937)+ (y_1_3*-0.0560576))
    demanda_media = 142.69848983680555
    demanda_desviacion = 27.531070677027145
    demanda_estandarizada = 2.3508711578735015 * scaled_variable_5 + (0.31108525577034574)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
