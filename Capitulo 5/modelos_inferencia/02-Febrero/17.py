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
    y_1_1 = tanh (-2.95459+ ((2*scaled_variable_1-1)*0.205696)+ ((2*scaled_variable_2-1)*-2.70766)+ (scaled_variable_3*0.0103704)+ (scaled_variable_4*-0.134102))
    y_1_2 = tanh (2.33571+ ((2*scaled_variable_1-1)*-0.973392)+ ((2*scaled_variable_2-1)*-3.71437)+ (scaled_variable_3*-0.702756)+ (scaled_variable_4*2.35169))
    y_1_3 = tanh (-1.22018+ ((2*scaled_variable_1-1)*1.86232)+ ((2*scaled_variable_2-1)*4.22099)+ (scaled_variable_3*1.53631)+ (scaled_variable_4*3.68235))
    y_1_4 = tanh (-5.37276+ ((2*scaled_variable_1-1)*-6.92525)+ ((2*scaled_variable_2-1)*-0.331931)+ (scaled_variable_3*0.599497)+ (scaled_variable_4*0.523069))
    y_1_5 = tanh (-0.286422+ ((2*scaled_variable_1-1)*0.949887)+ ((2*scaled_variable_2-1)*-1.07509)+ (scaled_variable_3*0.415487)+ (scaled_variable_4*1.33134))
    y_1_6 = tanh (0.80789+ ((2*scaled_variable_1-1)*-0.736263)+ ((2*scaled_variable_2-1)*1.3593)+ (scaled_variable_3*-0.146621)+ (scaled_variable_4*-1.28762))
    y_1_7 = tanh (1.15632+ ((2*scaled_variable_1-1)*-3.10332)+ ((2*scaled_variable_2-1)*1.0661)+ (scaled_variable_3*1.7287)+ (scaled_variable_4*2.93826))
    y_1_8 = tanh (0.715881+ ((2*scaled_variable_1-1)*-0.0457144)+ ((2*scaled_variable_2-1)*-0.390517)+ (scaled_variable_3*-0.193875)+ (scaled_variable_4*0.929744))
    y_1_9 = tanh (0.641524+ ((2*scaled_variable_1-1)*3.99666)+ ((2*scaled_variable_2-1)*1.18782)+ (scaled_variable_3*-1.78775)+ (scaled_variable_4*-1.98314))
    y_1_10 = tanh (0.120514+ ((2*scaled_variable_1-1)*-1.5885)+ ((2*scaled_variable_2-1)*-0.0833676)+ (scaled_variable_3*0.469731)+ (scaled_variable_4*0.610208))
    y_1_11 = tanh (1.71949+ ((2*scaled_variable_1-1)*3.1045)+ ((2*scaled_variable_2-1)*-0.016623)+ (scaled_variable_3*1.63655)+ (scaled_variable_4*1.26751))
    y_1_12 = tanh (3.1346+ ((2*scaled_variable_1-1)*-4.39278)+ ((2*scaled_variable_2-1)*-3.66272)+ (scaled_variable_3*2.38526)+ (scaled_variable_4*3.42663))
    y_1_13 = tanh (-3.29047+ ((2*scaled_variable_1-1)*-4.49277)+ ((2*scaled_variable_2-1)*-0.0349108)+ (scaled_variable_3*0.546911)+ (scaled_variable_4*0.497979))
    y_1_14 = tanh (-1.35543+ ((2*scaled_variable_1-1)*2.67554)+ ((2*scaled_variable_2-1)*0.29224)+ (scaled_variable_3*2.3666)+ (scaled_variable_4*2.04785))
    y_1_15 = tanh (-0.78662+ ((2*scaled_variable_1-1)*-1.49445)+ ((2*scaled_variable_2-1)*0.335473)+ (scaled_variable_3*1.18035)+ (scaled_variable_4*1.5626))
    y_1_16 = tanh (0.799399+ ((2*scaled_variable_1-1)*-0.375283)+ ((2*scaled_variable_2-1)*0.527361)+ (scaled_variable_3*-0.548497)+ (scaled_variable_4*1.23764))
    y_1_17 = tanh (-3.30294+ ((2*scaled_variable_1-1)*1.86002)+ ((2*scaled_variable_2-1)*-0.946143)+ (scaled_variable_3*-2.27038)+ (scaled_variable_4*-2.94327))
    scaled_variable_5 =  (1.18361+ (y_1_1*1.67893)+ (y_1_2*0.21611)+ (y_1_3*0.198644)+ (y_1_4*1.35134)+ (y_1_5*0.867115)+ (y_1_6*1.06003)+ (y_1_7*0.469726)+ (y_1_8*-1.66829)+ (y_1_9*-0.385959)+ (y_1_10*-1.95284)+ (y_1_11*-0.498714)+ (y_1_12*0.309827)+ (y_1_13*-1.92602)+ (y_1_14*-0.492308)+ (y_1_15*0.914708)+ (y_1_16*0.606772)+ (y_1_17*-0.472236))
    demanda_media = 134.61861867559523
    demanda_desviacion = 26.324459508053014
    demanda_estandarizada = 2.545674298820823 * scaled_variable_5 + (0.17188885959920905)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
