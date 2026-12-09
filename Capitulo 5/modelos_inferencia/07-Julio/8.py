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
    scaled_variable_1 = (variable_1-182)/(212-182)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-12.9834)/5.76757
    scaled_variable_4 = (variable_4-72.7392)/18.6126
    y_1_1 = tanh (0.378847+ ((2*scaled_variable_1-1)*-0.153788)+ ((2*scaled_variable_2-1)*-0.609028)+ (scaled_variable_3*0.0133285)+ (scaled_variable_4*0.0194529))
    y_1_2 = tanh (0.568066+ ((2*scaled_variable_1-1)*-16.7072)+ ((2*scaled_variable_2-1)*-0.660737)+ (scaled_variable_3*-0.0483307)+ (scaled_variable_4*-0.154402))
    y_1_3 = tanh (4.47573+ ((2*scaled_variable_1-1)*0.0104181)+ ((2*scaled_variable_2-1)*-7.68465)+ (scaled_variable_3*-0.0120856)+ (scaled_variable_4*-0.0431976))
    y_1_4 = tanh (-0.826908+ ((2*scaled_variable_1-1)*0.142857)+ ((2*scaled_variable_2-1)*-1.49634)+ (scaled_variable_3*-0.0685434)+ (scaled_variable_4*-0.0128282))
    y_1_5 = tanh (-2.30209+ ((2*scaled_variable_1-1)*-0.200607)+ ((2*scaled_variable_2-1)*-2.1262)+ (scaled_variable_3*5.06847e-05)+ (scaled_variable_4*-0.0174424))
    y_1_6 = tanh (1.21595+ ((2*scaled_variable_1-1)*1.77436)+ ((2*scaled_variable_2-1)*0.0625677)+ (scaled_variable_3*0.885165)+ (scaled_variable_4*0.624622))
    y_1_7 = tanh (-1.90147+ ((2*scaled_variable_1-1)*2.16183)+ ((2*scaled_variable_2-1)*-1.39181)+ (scaled_variable_3*-1.07443)+ (scaled_variable_4*0.713207))
    y_1_8 = tanh (-1.37322+ ((2*scaled_variable_1-1)*-2.18362)+ ((2*scaled_variable_2-1)*-0.183689)+ (scaled_variable_3*-0.783306)+ (scaled_variable_4*-0.572736))
    scaled_variable_5 =  (0.0788692+ (y_1_1*3.23955)+ (y_1_2*-0.285209)+ (y_1_3*-0.78299)+ (y_1_4*-2.32604)+ (y_1_5*2.28354)+ (y_1_6*-1.30659)+ (y_1_7*0.145066)+ (y_1_8*-1.36494))
    demanda_media = 133.04336458333333
    demanda_desviacion = 25.76744144179894
    demanda_estandarizada = 2.644519447299952 * scaled_variable_5 + (0.7276677220366523)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
