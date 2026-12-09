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
    y_1_1 = tanh (-2.89768+ ((2*scaled_variable_1-1)*-0.0294922)+ ((2*scaled_variable_2-1)*-2.95139)+ (scaled_variable_3*0.0289312)+ (scaled_variable_4*0.0118821))
    y_1_2 = tanh (-0.718674+ ((2*scaled_variable_1-1)*0.0196092)+ ((2*scaled_variable_2-1)*-0.785751)+ (scaled_variable_3*-0.037824)+ (scaled_variable_4*-0.052462))
    scaled_variable_5 =  (0.205675+ (y_1_1*1.46803)+ (y_1_2*-1.92669))
    demanda_media = 139.54362886424732
    demanda_desviacion = 25.950852026394873
    demanda_estandarizada = 2.406799589334209 * scaled_variable_5 + (0.0441554340715753)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
