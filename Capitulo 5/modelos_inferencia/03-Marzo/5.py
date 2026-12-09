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
    y_1_1 = tanh (-4.07928+ ((2*scaled_variable_1-1)*-2.68229)+ ((2*scaled_variable_2-1)*-0.388699)+ (scaled_variable_3*3.68593)+ (scaled_variable_4*2.62258))
    y_1_2 = tanh (-4.23488+ ((2*scaled_variable_1-1)*5.20195)+ ((2*scaled_variable_2-1)*0.46824)+ (scaled_variable_3*-0.0287035)+ (scaled_variable_4*-1.93152))
    y_1_3 = tanh (-4.09368+ ((2*scaled_variable_1-1)*0.182781)+ ((2*scaled_variable_2-1)*-3.54549)+ (scaled_variable_3*0.106851)+ (scaled_variable_4*0.00379765))
    y_1_4 = tanh (1.19431+ ((2*scaled_variable_1-1)*0.485796)+ ((2*scaled_variable_2-1)*3.54999)+ (scaled_variable_3*0.383138)+ (scaled_variable_4*-0.0229797))
    y_1_5 = tanh (6.79995+ ((2*scaled_variable_1-1)*0.080122)+ ((2*scaled_variable_2-1)*-11.0755)+ (scaled_variable_3*-0.218569)+ (scaled_variable_4*-0.259578))
    scaled_variable_5 =  (1.38086+ (y_1_1*0.153086)+ (y_1_2*0.106969)+ (y_1_3*1.27267)+ (y_1_4*0.240099)+ (y_1_5*-0.241647))
    demanda_media = 132.72372530241935
    demanda_desviacion = 25.907874161208102
    demanda_estandarizada = 2.7819727528211478 * scaled_variable_5 + (0.31284985588345543)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
