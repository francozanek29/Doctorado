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
    scaled_variable_1 = (variable_1-60)/(90-60)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-20.5528)/4.20795
    scaled_variable_4 = (variable_4-82.9395)/13.5099
    y_1_1 = tanh (-1.97606+ ((2*scaled_variable_1-1)*-1.01069)+ ((2*scaled_variable_2-1)*1.46045)+ (scaled_variable_3*1.47623)+ (scaled_variable_4*-0.521185))
    y_1_2 = tanh (-3.25693+ ((2*scaled_variable_1-1)*-1.97089)+ ((2*scaled_variable_2-1)*0.93538)+ (scaled_variable_3*0.297972)+ (scaled_variable_4*-0.1647))
    y_1_3 = tanh (-0.670221+ ((2*scaled_variable_1-1)*-2.49265)+ ((2*scaled_variable_2-1)*2.04887)+ (scaled_variable_3*3.44502)+ (scaled_variable_4*3.25877))
    y_1_4 = tanh (2.67596+ ((2*scaled_variable_1-1)*-1.68749)+ ((2*scaled_variable_2-1)*1.60062)+ (scaled_variable_3*0.550745)+ (scaled_variable_4*0.342163))
    y_1_5 = tanh (0.0689535+ ((2*scaled_variable_1-1)*-1.30717)+ ((2*scaled_variable_2-1)*-0.0708494)+ (scaled_variable_3*0.217112)+ (scaled_variable_4*0.171285))
    y_1_6 = tanh (-1.29464+ ((2*scaled_variable_1-1)*-0.99729)+ ((2*scaled_variable_2-1)*0.361683)+ (scaled_variable_3*0.122833)+ (scaled_variable_4*-0.478083))
    y_1_7 = tanh (-1.58412+ ((2*scaled_variable_1-1)*-0.209731)+ ((2*scaled_variable_2-1)*-0.196924)+ (scaled_variable_3*-0.150104)+ (scaled_variable_4*0.638016))
    y_1_8 = tanh (-1.36787+ ((2*scaled_variable_1-1)*-1.96673)+ ((2*scaled_variable_2-1)*0.694392)+ (scaled_variable_3*0.22249)+ (scaled_variable_4*-0.237906))
    y_1_9 = tanh (0.470114+ ((2*scaled_variable_1-1)*-0.0354831)+ ((2*scaled_variable_2-1)*1.59196)+ (scaled_variable_3*0.00495792)+ (scaled_variable_4*0.00320841))
    y_1_10 = tanh (0.341719+ ((2*scaled_variable_1-1)*-3.41433)+ ((2*scaled_variable_2-1)*-0.161256)+ (scaled_variable_3*0.344815)+ (scaled_variable_4*0.223007))
    y_1_11 = tanh (-3.39965+ ((2*scaled_variable_1-1)*-0.0370935)+ ((2*scaled_variable_2-1)*5.39898)+ (scaled_variable_3*-0.0417126)+ (scaled_variable_4*-0.101203))
    y_1_12 = tanh (-3.62083+ ((2*scaled_variable_1-1)*-1.16601)+ ((2*scaled_variable_2-1)*0.756402)+ (scaled_variable_3*-0.0217444)+ (scaled_variable_4*-0.775646))
    y_1_13 = tanh (0.514199+ ((2*scaled_variable_1-1)*0.648467)+ ((2*scaled_variable_2-1)*-0.984124)+ (scaled_variable_3*0.0827759)+ (scaled_variable_4*1.10505))
    y_1_14 = tanh (-0.545305+ ((2*scaled_variable_1-1)*5.9012)+ ((2*scaled_variable_2-1)*0.310433)+ (scaled_variable_3*-0.354405)+ (scaled_variable_4*-0.184299))
    y_1_15 = tanh (0.213707+ ((2*scaled_variable_1-1)*-0.86629)+ ((2*scaled_variable_2-1)*0.646317)+ (scaled_variable_3*0.159227)+ (scaled_variable_4*-0.0189205))
    y_1_16 = tanh (6.17523+ ((2*scaled_variable_1-1)*6.1251)+ ((2*scaled_variable_2-1)*0.221084)+ (scaled_variable_3*-1.06921)+ (scaled_variable_4*-1.10045))
    y_1_17 = tanh (0.717099+ ((2*scaled_variable_1-1)*-1.6486)+ ((2*scaled_variable_2-1)*-0.0025699)+ (scaled_variable_3*-1.88123)+ (scaled_variable_4*-0.592008))
    scaled_variable_5 =  (-0.615537+ (y_1_1*-0.15867)+ (y_1_2*-4.25205)+ (y_1_3*-0.14092)+ (y_1_4*-1.59238)+ (y_1_5*9.44752)+ (y_1_6*2.23613)+ (y_1_7*-1.76625)+ (y_1_8*-2.50655)+ (y_1_9*2.72093)+ (y_1_10*-6.4703)+ (y_1_11*0.88988)+ (y_1_12*2.12315)+ (y_1_13*-0.505525)+ (y_1_14*-2.80764)+ (y_1_15*-4.61648)+ (y_1_16*-0.947777)+ (y_1_17*-0.231431))
    demanda_media = 132.72372530241935
    demanda_desviacion = 25.907874161208102
    demanda_estandarizada = 2.7819727528211478 * scaled_variable_5 + (0.31284985588345543)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
