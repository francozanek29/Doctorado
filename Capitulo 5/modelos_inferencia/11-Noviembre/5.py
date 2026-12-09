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
    scaled_variable_1 = (variable_1-305)/(334-305)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-20.742)/5.45665
    scaled_variable_4 = (variable_4-67.4757)/19.7179
    y_1_1 = tanh (-0.566349+ ((2*scaled_variable_1-1)*1.03172)+ ((2*scaled_variable_2-1)*-0.163815)+ (scaled_variable_3*0.899408)+ (scaled_variable_4*-0.180771))
    y_1_2 = tanh (-0.178569+ ((2*scaled_variable_1-1)*0.0166649)+ ((2*scaled_variable_2-1)*0.672946)+ (scaled_variable_3*-0.0392636)+ (scaled_variable_4*-0.0199208))
    y_1_3 = tanh (-0.57418+ ((2*scaled_variable_1-1)*1.21629)+ ((2*scaled_variable_2-1)*-0.228791)+ (scaled_variable_3*0.894114)+ (scaled_variable_4*-0.489393))
    y_1_4 = tanh (-0.279436+ ((2*scaled_variable_1-1)*-0.000656275)+ ((2*scaled_variable_2-1)*-1.83554)+ (scaled_variable_3*-0.00179352)+ (scaled_variable_4*-0.00996112))
    y_1_5 = tanh (2.83126+ ((2*scaled_variable_1-1)*-0.0139106)+ ((2*scaled_variable_2-1)*-4.47151)+ (scaled_variable_3*-0.0693206)+ (scaled_variable_4*-0.116045))
    scaled_variable_5 =  (-0.931974+ (y_1_1*-1.191)+ (y_1_2*-7.22545)+ (y_1_3*0.980233)+ (y_1_4*-3.13398)+ (y_1_5*-1.37207))
    demanda_media = 128.47477554336805
    demanda_desviacion = 26.606620494828164
    demanda_estandarizada = 2.5191944242986017 * scaled_variable_5 + (0.30131502263469706)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
