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
    scaled_variable_1 = (variable_1-1)/(31-1)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-23.411)/4.77212
    scaled_variable_4 = (variable_4-71.6557)/17.5612
    y_1_1 = tanh (-1.46078+ ((2*scaled_variable_1-1)*3.7658)+ ((2*scaled_variable_2-1)*1.13343)+ (scaled_variable_3*-1.32274)+ (scaled_variable_4*-2.1361))
    y_1_2 = tanh (2.25119+ ((2*scaled_variable_1-1)*-1.04612)+ ((2*scaled_variable_2-1)*-0.43498)+ (scaled_variable_3*-0.0694337)+ (scaled_variable_4*1.02929))
    y_1_3 = tanh (0.489979+ ((2*scaled_variable_1-1)*-0.618734)+ ((2*scaled_variable_2-1)*-1.53014)+ (scaled_variable_3*0.00234179)+ (scaled_variable_4*0.315773))
    scaled_variable_5 =  (-0.182214+ (y_1_1*-0.162419)+ (y_1_2*0.295718)+ (y_1_3*-0.602875))
    demanda_media = 139.54362886424732
    demanda_desviacion = 25.950852026394873
    demanda_estandarizada = 2.406799589334209 * scaled_variable_5 + (0.0441554340715753)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
