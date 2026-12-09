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
    scaled_variable_1 = (variable_1-91)/(120-91)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-17.9337)/4.16437
    scaled_variable_4 = (variable_4-82.4655)/12.9043
    y_1_1 = tanh (-2.70872+ ((2*scaled_variable_1-1)*4.22)+ ((2*scaled_variable_2-1)*0.118558)+ (scaled_variable_3*0.0690811)+ (scaled_variable_4*-0.0614532))
    y_1_2 = tanh (-1.74639+ ((2*scaled_variable_1-1)*3.24673)+ ((2*scaled_variable_2-1)*0.715387)+ (scaled_variable_3*1.14538)+ (scaled_variable_4*1.21871))
    y_1_3 = tanh (3.18901+ ((2*scaled_variable_1-1)*-0.130972)+ ((2*scaled_variable_2-1)*2.86409)+ (scaled_variable_3*0.0105246)+ (scaled_variable_4*0.0155654))
    y_1_4 = tanh (-0.74193+ ((2*scaled_variable_1-1)*-0.362339)+ ((2*scaled_variable_2-1)*-1.53243)+ (scaled_variable_3*-0.0246194)+ (scaled_variable_4*0.0393003))
    y_1_5 = tanh (-1.34855+ ((2*scaled_variable_1-1)*-0.0577581)+ ((2*scaled_variable_2-1)*1.65333)+ (scaled_variable_3*0.00320098)+ (scaled_variable_4*0.0611708))
    y_1_6 = tanh (-3.99504+ ((2*scaled_variable_1-1)*0.069618)+ ((2*scaled_variable_2-1)*6.55609)+ (scaled_variable_3*0.0668885)+ (scaled_variable_4*0.0865832))
    y_1_7 = tanh (1.06016+ ((2*scaled_variable_1-1)*-1.51353)+ ((2*scaled_variable_2-1)*0.0339818)+ (scaled_variable_3*0.00289578)+ (scaled_variable_4*0.0481165))
    y_1_8 = tanh (1.02985+ ((2*scaled_variable_1-1)*-7.90046)+ ((2*scaled_variable_2-1)*-0.362267)+ (scaled_variable_3*0.00147298)+ (scaled_variable_4*0.044056))
    scaled_variable_5 =  (-0.492396+ (y_1_1*1.63407)+ (y_1_2*-0.136031)+ (y_1_3*-1.81907)+ (y_1_4*-0.896478)+ (y_1_5*-1.93282)+ (y_1_6*1.16186)+ (y_1_7*3.60832)+ (y_1_8*-0.671903))
    demanda_media = 124.32621527777778
    demanda_desviacion = 22.937777417501582
    demanda_estandarizada = 2.372309182775522 * scaled_variable_5 + (0.2546142381591887)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
