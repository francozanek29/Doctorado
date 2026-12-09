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
    scaled_variable_1 = (variable_1-91)/(120-91)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-17.9337)/4.16437
    scaled_variable_4 = (variable_4-82.4655)/12.9043
    y_1_1 = tanh (0.452449+ ((2*scaled_variable_1-1)*0.108849)+ ((2*scaled_variable_2-1)*3.17667)+ (scaled_variable_3*-0.552387)+ (scaled_variable_4*3.20366))
    y_1_2 = tanh (3.04174+ ((2*scaled_variable_1-1)*0.00287273)+ ((2*scaled_variable_2-1)*-3.38919)+ (scaled_variable_3*0.0131732)+ (scaled_variable_4*-0.172641))
    y_1_3 = tanh (4.71954+ ((2*scaled_variable_1-1)*-0.024936)+ ((2*scaled_variable_2-1)*-7.69348)+ (scaled_variable_3*-0.0594744)+ (scaled_variable_4*-0.219478))
    y_1_4 = tanh (0.976423+ ((2*scaled_variable_1-1)*-11.7196)+ ((2*scaled_variable_2-1)*-0.273285)+ (scaled_variable_3*0.089884)+ (scaled_variable_4*-0.0422486))
    y_1_5 = tanh (0.0344217+ ((2*scaled_variable_1-1)*2.8793)+ ((2*scaled_variable_2-1)*-0.0183777)+ (scaled_variable_3*0.0508986)+ (scaled_variable_4*0.0935675))
    scaled_variable_5 =  (-0.115707+ (y_1_1*-0.137662)+ (y_1_2*0.740628)+ (y_1_3*-0.872201)+ (y_1_4*-0.445705)+ (y_1_5*-0.506027))
    demanda_media = 124.32621527777778
    demanda_desviacion = 22.937777417501582
    demanda_estandarizada = 2.372309182775522 * scaled_variable_5 + (0.2546142381591887)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
