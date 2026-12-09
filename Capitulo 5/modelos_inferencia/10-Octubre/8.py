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
    scaled_variable_1 = (variable_1-274)/(304-274)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-18.8122)/6.22717
    scaled_variable_4 = (variable_4-61.7234)/20.6871
    y_1_1 = tanh (0.366735+ ((2*scaled_variable_1-1)*-0.0860714)+ ((2*scaled_variable_2-1)*1.78254)+ (scaled_variable_3*0.0428894)+ (scaled_variable_4*0.0429347))
    y_1_2 = tanh (3.21925+ ((2*scaled_variable_1-1)*0.113131)+ ((2*scaled_variable_2-1)*-5.15087)+ (scaled_variable_3*-0.0394308)+ (scaled_variable_4*-0.07688))
    y_1_3 = tanh (0.682786+ ((2*scaled_variable_1-1)*1.72201)+ ((2*scaled_variable_2-1)*-0.0386176)+ (scaled_variable_3*-0.618044)+ (scaled_variable_4*-0.518193))
    y_1_4 = tanh (-4.67463+ ((2*scaled_variable_1-1)*9.10169)+ ((2*scaled_variable_2-1)*0.23113)+ (scaled_variable_3*-0.657939)+ (scaled_variable_4*-0.626427))
    y_1_5 = tanh (0.807297+ ((2*scaled_variable_1-1)*-0.914596)+ ((2*scaled_variable_2-1)*0.110766)+ (scaled_variable_3*0.332117)+ (scaled_variable_4*0.735891))
    y_1_6 = tanh (0.0347395+ ((2*scaled_variable_1-1)*0.181337)+ ((2*scaled_variable_2-1)*-0.463861)+ (scaled_variable_3*-0.118646)+ (scaled_variable_4*-0.0499149))
    y_1_7 = tanh (-3.55436+ ((2*scaled_variable_1-1)*6.94621)+ ((2*scaled_variable_2-1)*0.170438)+ (scaled_variable_3*-0.531151)+ (scaled_variable_4*-0.463109))
    y_1_8 = tanh (0.465939+ ((2*scaled_variable_1-1)*-0.325802)+ ((2*scaled_variable_2-1)*0.0477063)+ (scaled_variable_3*-0.107113)+ (scaled_variable_4*0.178132))
    scaled_variable_5 =  (0.714294+ (y_1_1*2.72121)+ (y_1_2*-1.03628)+ (y_1_3*-1.00903)+ (y_1_4*2.49159)+ (y_1_5*1.02899)+ (y_1_6*7.99977)+ (y_1_7*-2.83987)+ (y_1_8*-2.9223))
    demanda_media = 128.57915727459016
    demanda_desviacion = 25.02204741070894
    demanda_estandarizada = 3.1103769696596117 * scaled_variable_5 + (-0.057355709188526866)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
