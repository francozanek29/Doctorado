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
    y_1_1 = tanh (-0.782007+ ((2*scaled_variable_1-1)*1.63554)+ ((2*scaled_variable_2-1)*-0.94381)+ (scaled_variable_3*-0.158273)+ (scaled_variable_4*-1.38478))
    y_1_2 = tanh (0.340168+ ((2*scaled_variable_1-1)*0.396546)+ ((2*scaled_variable_2-1)*1.49947)+ (scaled_variable_3*0.193761)+ (scaled_variable_4*-0.450686))
    y_1_3 = tanh (-3.8801+ ((2*scaled_variable_1-1)*0.169665)+ ((2*scaled_variable_2-1)*-3.56834)+ (scaled_variable_3*0.0599684)+ (scaled_variable_4*-0.029562))
    scaled_variable_5 =  (0.881749+ (y_1_1*-0.297546)+ (y_1_2*0.521918)+ (y_1_3*1.23067))
    demanda_media = 134.61861867559523
    demanda_desviacion = 26.324459508053014
    demanda_estandarizada = 2.545674298820823 * scaled_variable_5 + (0.17188885959920905)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
