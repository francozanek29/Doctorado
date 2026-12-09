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
    y_1_1 = tanh (-0.0902692+ ((2*scaled_variable_1-1)*-0.131379)+ ((2*scaled_variable_2-1)*-0.487292)+ (scaled_variable_3*-0.0069597)+ (scaled_variable_4*0.0319193))
    y_1_2 = tanh (3.77998+ ((2*scaled_variable_1-1)*0.0192564)+ ((2*scaled_variable_2-1)*3.55526)+ (scaled_variable_3*0.0189372)+ (scaled_variable_4*-0.125997))
    scaled_variable_5 =  (0.841787+ (y_1_1*-1.49585)+ (y_1_2*-1.1652))
    demanda_media = 131.3760012511727
    demanda_desviacion = 26.63309515913722
    demanda_estandarizada = 2.4312232436035655 * scaled_variable_5 + (0.22104072822371898)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
