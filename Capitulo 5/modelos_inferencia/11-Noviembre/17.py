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
    y_1_1 = tanh (0.42579+ ((2*scaled_variable_1-1)*0.161835)+ ((2*scaled_variable_2-1)*1.76431)+ (scaled_variable_3*1.05881)+ (scaled_variable_4*1.2874))
    y_1_2 = tanh (0.413893+ ((2*scaled_variable_1-1)*-0.200172)+ ((2*scaled_variable_2-1)*2.00023)+ (scaled_variable_3*1.01922)+ (scaled_variable_4*1.21377))
    y_1_3 = tanh (3.78724+ ((2*scaled_variable_1-1)*5.4173)+ ((2*scaled_variable_2-1)*0.302422)+ (scaled_variable_3*-0.0804856)+ (scaled_variable_4*-0.093345))
    y_1_4 = tanh (-1.42897+ ((2*scaled_variable_1-1)*-6.11094)+ ((2*scaled_variable_2-1)*-0.260773)+ (scaled_variable_3*0.00561906)+ (scaled_variable_4*0.137719))
    y_1_5 = tanh (1.62375+ ((2*scaled_variable_1-1)*-4.56473)+ ((2*scaled_variable_2-1)*-0.0377147)+ (scaled_variable_3*0.0394914)+ (scaled_variable_4*0.0644228))
    y_1_6 = tanh (-1.0436+ ((2*scaled_variable_1-1)*0.165863)+ ((2*scaled_variable_2-1)*-4.8769)+ (scaled_variable_3*-0.23859)+ (scaled_variable_4*-0.157376))
    y_1_7 = tanh (-0.740507+ ((2*scaled_variable_1-1)*-0.265093)+ ((2*scaled_variable_2-1)*1.11401)+ (scaled_variable_3*-0.442293)+ (scaled_variable_4*-0.20976))
    y_1_8 = tanh (-2.72205+ ((2*scaled_variable_1-1)*2.21604)+ ((2*scaled_variable_2-1)*0.0668004)+ (scaled_variable_3*1.20006)+ (scaled_variable_4*0.853288))
    y_1_9 = tanh (-5.38184+ ((2*scaled_variable_1-1)*-8.11175)+ ((2*scaled_variable_2-1)*-0.324127)+ (scaled_variable_3*0.234644)+ (scaled_variable_4*0.244519))
    y_1_10 = tanh (-1.58632+ ((2*scaled_variable_1-1)*-9.92305)+ ((2*scaled_variable_2-1)*-0.327426)+ (scaled_variable_3*-0.158048)+ (scaled_variable_4*-0.145238))
    y_1_11 = tanh (2.98633+ ((2*scaled_variable_1-1)*-2.83436)+ ((2*scaled_variable_2-1)*-0.0746861)+ (scaled_variable_3*-0.626802)+ (scaled_variable_4*-0.182736))
    y_1_12 = tanh (-1.28023+ ((2*scaled_variable_1-1)*-1.80314)+ ((2*scaled_variable_2-1)*-0.244713)+ (scaled_variable_3*-0.00822095)+ (scaled_variable_4*-0.0316657))
    y_1_13 = tanh (4.03159+ ((2*scaled_variable_1-1)*-0.0842475)+ ((2*scaled_variable_2-1)*-6.07993)+ (scaled_variable_3*0.10148)+ (scaled_variable_4*-0.019751))
    y_1_14 = tanh (-0.393299+ ((2*scaled_variable_1-1)*0.983541)+ ((2*scaled_variable_2-1)*0.0397758)+ (scaled_variable_3*-0.174685)+ (scaled_variable_4*-0.29125))
    y_1_15 = tanh (2.68644+ ((2*scaled_variable_1-1)*0.308249)+ ((2*scaled_variable_2-1)*-2.59349)+ (scaled_variable_3*-0.0658303)+ (scaled_variable_4*0.00179136))
    y_1_16 = tanh (-0.921135+ ((2*scaled_variable_1-1)*2.90766)+ ((2*scaled_variable_2-1)*0.0219316)+ (scaled_variable_3*-0.0974936)+ (scaled_variable_4*-0.214156))
    y_1_17 = tanh (-4.13375+ ((2*scaled_variable_1-1)*-0.0028151)+ ((2*scaled_variable_2-1)*-3.42368)+ (scaled_variable_3*0.0118974)+ (scaled_variable_4*-0.0374299))
    scaled_variable_5 =  (0.568717+ (y_1_1*0.893451)+ (y_1_2*-0.886047)+ (y_1_3*-4.33123)+ (y_1_4*2.11841)+ (y_1_5*-2.12541)+ (y_1_6*-0.397408)+ (y_1_7*-0.639977)+ (y_1_8*1.35117)+ (y_1_9*-2.11692)+ (y_1_10*-1.05708)+ (y_1_11*1.65903)+ (y_1_12*-3.76524)+ (y_1_13*-0.803237)+ (y_1_14*3.37144)+ (y_1_15*1.22098)+ (y_1_16*-4.4077)+ (y_1_17*2.04153))
    demanda_media = 128.47477554336805
    demanda_desviacion = 26.606620494828164
    demanda_estandarizada = 2.5191944242986017 * scaled_variable_5 + (0.30131502263469706)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
