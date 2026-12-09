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
    scaled_variable_1 = (variable_1-244)/(273-244)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-17.272)/5.88214
    scaled_variable_4 = (variable_4-60.0288)/18.5681
    y_1_1 = tanh (-2.93954+ ((2*scaled_variable_1-1)*-0.0111932)+ ((2*scaled_variable_2-1)*-2.51197)+ (scaled_variable_3*0.0265279)+ (scaled_variable_4*0.0340886))
    y_1_2 = tanh (-0.174704+ ((2*scaled_variable_1-1)*-0.0343335)+ ((2*scaled_variable_2-1)*-1.36216)+ (scaled_variable_3*0.0396594)+ (scaled_variable_4*0.00267516))
    y_1_3 = tanh (-0.1914+ ((2*scaled_variable_1-1)*0.169505)+ ((2*scaled_variable_2-1)*1.55718)+ (scaled_variable_3*0.549924)+ (scaled_variable_4*-2.04629))
    y_1_4 = tanh (3.71237+ ((2*scaled_variable_1-1)*0.0332398)+ ((2*scaled_variable_2-1)*-6.02326)+ (scaled_variable_3*0.00109334)+ (scaled_variable_4*-0.01673))
    y_1_5 = tanh (1.24083+ ((2*scaled_variable_1-1)*0.0245063)+ ((2*scaled_variable_2-1)*-1.8336)+ (scaled_variable_3*0.02118)+ (scaled_variable_4*0.0152011))
    scaled_variable_5 =  (0.994462+ (y_1_1*2.00235)+ (y_1_2*-1.32984)+ (y_1_3*0.0602212)+ (y_1_4*-1.34967)+ (y_1_5*2.39699))
    demanda_media = 125.57046059027778
    demanda_desviacion = 22.642006832919154
    demanda_estandarizada = 2.4896203068909863 * scaled_variable_5 + (0.23388118592133975)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
