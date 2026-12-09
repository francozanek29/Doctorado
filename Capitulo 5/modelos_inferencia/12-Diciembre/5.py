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
    scaled_variable_1 = (variable_1-335)/(365-335)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-22.7534)/5.02763
    scaled_variable_4 = (variable_4-72.162)/17.4865
    y_1_1 = tanh (5.66426+ ((2*scaled_variable_1-1)*0.0675855)+ ((2*scaled_variable_2-1)*-8.89812)+ (scaled_variable_3*-0.258457)+ (scaled_variable_4*-0.602319))
    y_1_2 = tanh (0.324135+ ((2*scaled_variable_1-1)*-2.53196)+ ((2*scaled_variable_2-1)*-0.597153)+ (scaled_variable_3*0.0131111)+ (scaled_variable_4*-0.250292))
    y_1_3 = tanh (3.98542+ ((2*scaled_variable_1-1)*0.0653952)+ ((2*scaled_variable_2-1)*3.21922)+ (scaled_variable_3*0.00207275)+ (scaled_variable_4*-0.092502))
    y_1_4 = tanh (1.30306+ ((2*scaled_variable_1-1)*-0.0222751)+ ((2*scaled_variable_2-1)*5.81618)+ (scaled_variable_3*-0.274685)+ (scaled_variable_4*-0.330788))
    y_1_5 = tanh (0.358246+ ((2*scaled_variable_1-1)*-2.02682)+ ((2*scaled_variable_2-1)*-0.66831)+ (scaled_variable_3*0.0552709)+ (scaled_variable_4*-0.305316))
    scaled_variable_5 =  (1.57015+ (y_1_1*-0.332295)+ (y_1_2*-1.57688)+ (y_1_3*-1.64143)+ (y_1_4*0.291531)+ (y_1_5*1.57879))
    demanda_media = 131.3760012511727
    demanda_desviacion = 26.63309515913722
    demanda_estandarizada = 2.4312232436035655 * scaled_variable_5 + (0.22104072822371898)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
