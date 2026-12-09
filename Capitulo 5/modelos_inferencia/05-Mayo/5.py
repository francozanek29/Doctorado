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
    scaled_variable_1 = (variable_1-121)/(151-121)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-14.5262)/4.17368
    scaled_variable_4 = (variable_4-83.0171)/11.6871
    y_1_1 = tanh (3.83111+ ((2*scaled_variable_1-1)*0.039723)+ ((2*scaled_variable_2-1)*-6.67463)+ (scaled_variable_3*-0.0232897)+ (scaled_variable_4*-0.0836526))
    y_1_2 = tanh (0.485881+ ((2*scaled_variable_1-1)*-0.0112816)+ ((2*scaled_variable_2-1)*0.583234)+ (scaled_variable_3*0.00804972)+ (scaled_variable_4*0.0240566))
    y_1_3 = tanh (-9.40108+ ((2*scaled_variable_1-1)*-8.09898)+ ((2*scaled_variable_2-1)*0.0332025)+ (scaled_variable_3*0.0422986)+ (scaled_variable_4*-0.00835838))
    y_1_4 = tanh (0.592337+ ((2*scaled_variable_1-1)*-0.0181276)+ ((2*scaled_variable_2-1)*1.58808)+ (scaled_variable_3*0.0284884)+ (scaled_variable_4*0.0742083))
    y_1_5 = tanh (4.93655+ ((2*scaled_variable_1-1)*-5.50629)+ ((2*scaled_variable_2-1)*-0.53728)+ (scaled_variable_3*-0.10394)+ (scaled_variable_4*-0.258507))
    scaled_variable_5 =  (0.914536+ (y_1_1*-0.783974)+ (y_1_2*-8.07309)+ (y_1_3*-1.83399)+ (y_1_4*3.3232)+ (y_1_5*-0.396315))
    demanda_media = 133.43681975512433
    demanda_desviacion = 27.78466256235121
    demanda_estandarizada = 2.822546425532821 * scaled_variable_5 + (0.7657706908309198)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
