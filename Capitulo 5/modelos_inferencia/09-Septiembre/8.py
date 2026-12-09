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
    scaled_variable_1 = (variable_1-244)/(273-244)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-17.272)/5.88214
    scaled_variable_4 = (variable_4-60.0288)/18.5681
    y_1_1 = tanh (1.21797+ ((2*scaled_variable_1-1)*-0.0524545)+ ((2*scaled_variable_2-1)*-1.42476)+ (scaled_variable_3*0.018606)+ (scaled_variable_4*0.0279244))
    y_1_2 = tanh (2.28919+ ((2*scaled_variable_1-1)*3.03806)+ ((2*scaled_variable_2-1)*-0.0989822)+ (scaled_variable_3*-0.00467079)+ (scaled_variable_4*0.028124))
    y_1_3 = tanh (2.64804+ ((2*scaled_variable_1-1)*9.27585)+ ((2*scaled_variable_2-1)*0.414917)+ (scaled_variable_3*-0.646249)+ (scaled_variable_4*-0.659504))
    y_1_4 = tanh (-0.557625+ ((2*scaled_variable_1-1)*0.152437)+ ((2*scaled_variable_2-1)*-1.49643)+ (scaled_variable_3*-0.0463983)+ (scaled_variable_4*-0.0518684))
    y_1_5 = tanh (3.57466+ ((2*scaled_variable_1-1)*4.75783)+ ((2*scaled_variable_2-1)*-0.0203144)+ (scaled_variable_3*-0.0648205)+ (scaled_variable_4*-0.0193643))
    y_1_6 = tanh (-4.18822+ ((2*scaled_variable_1-1)*-0.0429098)+ ((2*scaled_variable_2-1)*6.7581)+ (scaled_variable_3*0.0406526)+ (scaled_variable_4*0.0451595))
    y_1_7 = tanh (-1.64685+ ((2*scaled_variable_1-1)*3.50359)+ ((2*scaled_variable_2-1)*1.58337)+ (scaled_variable_3*-0.212928)+ (scaled_variable_4*-0.632581))
    y_1_8 = tanh (2.67902+ ((2*scaled_variable_1-1)*0.0675869)+ ((2*scaled_variable_2-1)*2.27222)+ (scaled_variable_3*-0.0578917)+ (scaled_variable_4*-0.0453275))
    scaled_variable_5 =  (1.19365+ (y_1_1*2.36695)+ (y_1_2*-3.1198)+ (y_1_3*0.359373)+ (y_1_4*-1.12301)+ (y_1_5*2.3935)+ (y_1_6*1.07843)+ (y_1_7*0.20235)+ (y_1_8*-2.34861))
    demanda_media = 125.57046059027778
    demanda_desviacion = 22.642006832919154
    demanda_estandarizada = 2.4896203068909863 * scaled_variable_5 + (0.23388118592133975)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
