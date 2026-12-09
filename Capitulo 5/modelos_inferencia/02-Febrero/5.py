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
    scaled_variable_1 = (variable_1-32)/(59-32)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-22.2989)/4.41394
    scaled_variable_4 = (variable_4-76.5219)/15.8365
    y_1_1 = tanh (-2.86127+ ((2*scaled_variable_1-1)*-1.00617)+ ((2*scaled_variable_2-1)*0.0315236)+ (scaled_variable_3*2.28867)+ (scaled_variable_4*0.953404))
    y_1_2 = tanh (0.20144+ ((2*scaled_variable_1-1)*0.261266)+ ((2*scaled_variable_2-1)*-0.318329)+ (scaled_variable_3*-0.103614)+ (scaled_variable_4*-0.194474))
    y_1_3 = tanh (-1.78147+ ((2*scaled_variable_1-1)*-2.09354)+ ((2*scaled_variable_2-1)*0.491754)+ (scaled_variable_3*-0.21996)+ (scaled_variable_4*1.3577))
    y_1_4 = tanh (-3.26511+ ((2*scaled_variable_1-1)*-0.031868)+ ((2*scaled_variable_2-1)*-2.58687)+ (scaled_variable_3*-0.0317136)+ (scaled_variable_4*0.122057))
    y_1_5 = tanh (1.5319+ ((2*scaled_variable_1-1)*-0.0700972)+ ((2*scaled_variable_2-1)*6.6116)+ (scaled_variable_3*-0.406658)+ (scaled_variable_4*-0.413814))
    scaled_variable_5 =  (1.46466+ (y_1_1*-0.0764639)+ (y_1_2*-1.16915)+ (y_1_3*-0.222458)+ (y_1_4*1.67132)+ (y_1_5*0.260154))
    demanda_media = 134.61861867559523
    demanda_desviacion = 26.324459508053014
    demanda_estandarizada = 2.545674298820823 * scaled_variable_5 + (0.17188885959920905)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
