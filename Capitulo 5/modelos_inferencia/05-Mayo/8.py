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
    y_1_1 = tanh (-3.75448+ ((2*scaled_variable_1-1)*-0.0510152)+ ((2*scaled_variable_2-1)*6.44042)+ (scaled_variable_3*0.0865482)+ (scaled_variable_4*0.119025))
    y_1_2 = tanh (-2.90041+ ((2*scaled_variable_1-1)*2.33331)+ ((2*scaled_variable_2-1)*0.754965)+ (scaled_variable_3*-0.414704)+ (scaled_variable_4*-0.609487))
    y_1_3 = tanh (3.24955+ ((2*scaled_variable_1-1)*-0.200087)+ ((2*scaled_variable_2-1)*2.80214)+ (scaled_variable_3*0.036162)+ (scaled_variable_4*0.0622798))
    y_1_4 = tanh (3.28227+ ((2*scaled_variable_1-1)*1.32567)+ ((2*scaled_variable_2-1)*-0.532831)+ (scaled_variable_3*0.847553)+ (scaled_variable_4*-0.69466))
    y_1_5 = tanh (2.27801+ ((2*scaled_variable_1-1)*7.85731)+ ((2*scaled_variable_2-1)*0.432926)+ (scaled_variable_3*-0.967404)+ (scaled_variable_4*-0.907873))
    y_1_6 = tanh (-0.564921+ ((2*scaled_variable_1-1)*-0.166636)+ ((2*scaled_variable_2-1)*1.0212)+ (scaled_variable_3*0.0665458)+ (scaled_variable_4*0.0899737))
    y_1_7 = tanh (-0.423419+ ((2*scaled_variable_1-1)*-0.0503388)+ ((2*scaled_variable_2-1)*-1.41094)+ (scaled_variable_3*-0.0312916)+ (scaled_variable_4*-0.0566724))
    y_1_8 = tanh (-4.71843+ ((2*scaled_variable_1-1)*4.68474)+ ((2*scaled_variable_2-1)*0.867926)+ (scaled_variable_3*-0.370318)+ (scaled_variable_4*-0.555787))
    scaled_variable_5 =  (-0.10255+ (y_1_1*0.823858)+ (y_1_2*-1.27852)+ (y_1_3*-1.63137)+ (y_1_4*0.450302)+ (y_1_5*-0.107861)+ (y_1_6*-2.1663)+ (y_1_7*-1.46197)+ (y_1_8*1.10647))
    demanda_media = 133.43681975512433
    demanda_desviacion = 27.78466256235121
    demanda_estandarizada = 2.822546425532821 * scaled_variable_5 + (0.7657706908309198)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
