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
    y_1_1 = tanh (-0.930664+ ((2*scaled_variable_1-1)*3.29038)+ ((2*scaled_variable_2-1)*-0.241899)+ (scaled_variable_3*-0.719423)+ (scaled_variable_4*-0.254966))
    y_1_2 = tanh (-1.1796+ ((2*scaled_variable_1-1)*-8.97056)+ ((2*scaled_variable_2-1)*-0.44192)+ (scaled_variable_3*-0.261839)+ (scaled_variable_4*-0.239023))
    y_1_3 = tanh (1.91894+ ((2*scaled_variable_1-1)*1.76031)+ ((2*scaled_variable_2-1)*0.341423)+ (scaled_variable_3*-1.51459)+ (scaled_variable_4*-1.34558))
    y_1_4 = tanh (1.1854+ ((2*scaled_variable_1-1)*-4.66263)+ ((2*scaled_variable_2-1)*0.167907)+ (scaled_variable_3*0.636669)+ (scaled_variable_4*0.216348))
    y_1_5 = tanh (-0.827681+ ((2*scaled_variable_1-1)*-1.99755)+ ((2*scaled_variable_2-1)*0.0483037)+ (scaled_variable_3*-0.751031)+ (scaled_variable_4*-0.689831))
    y_1_6 = tanh (-1.29364+ ((2*scaled_variable_1-1)*0.00436603)+ ((2*scaled_variable_2-1)*-0.0798805)+ (scaled_variable_3*0.722451)+ (scaled_variable_4*0.639883))
    y_1_7 = tanh (-0.380964+ ((2*scaled_variable_1-1)*-0.0177259)+ ((2*scaled_variable_2-1)*0.434487)+ (scaled_variable_3*0.745131)+ (scaled_variable_4*0.219304))
    y_1_8 = tanh (-0.794583+ ((2*scaled_variable_1-1)*-5.66418)+ ((2*scaled_variable_2-1)*-0.272545)+ (scaled_variable_3*-0.292581)+ (scaled_variable_4*-0.288451))
    y_1_9 = tanh (0.503933+ ((2*scaled_variable_1-1)*0.724438)+ ((2*scaled_variable_2-1)*-0.447204)+ (scaled_variable_3*-0.685298)+ (scaled_variable_4*-0.211961))
    y_1_10 = tanh (1.81209+ ((2*scaled_variable_1-1)*-0.049654)+ ((2*scaled_variable_2-1)*1.26943)+ (scaled_variable_3*-0.109908)+ (scaled_variable_4*-0.187839))
    y_1_11 = tanh (1.58966+ ((2*scaled_variable_1-1)*-6.51154)+ ((2*scaled_variable_2-1)*0.1076)+ (scaled_variable_3*0.530029)+ (scaled_variable_4*0.120703))
    y_1_12 = tanh (2.34338+ ((2*scaled_variable_1-1)*0.065133)+ ((2*scaled_variable_2-1)*0.640985)+ (scaled_variable_3*0.55577)+ (scaled_variable_4*2.56874))
    y_1_13 = tanh (2.41716+ ((2*scaled_variable_1-1)*2.30652)+ ((2*scaled_variable_2-1)*0.409666)+ (scaled_variable_3*-0.495393)+ (scaled_variable_4*-0.565447))
    y_1_14 = tanh (0.345523+ ((2*scaled_variable_1-1)*-0.00237842)+ ((2*scaled_variable_2-1)*1.60599)+ (scaled_variable_3*0.0132629)+ (scaled_variable_4*0.0820064))
    y_1_15 = tanh (-4.18558+ ((2*scaled_variable_1-1)*-0.0640778)+ ((2*scaled_variable_2-1)*6.68391)+ (scaled_variable_3*-0.0562716)+ (scaled_variable_4*0.0734859))
    y_1_16 = tanh (-0.394188+ ((2*scaled_variable_1-1)*-0.146029)+ ((2*scaled_variable_2-1)*0.640946)+ (scaled_variable_3*-0.0827725)+ (scaled_variable_4*-0.0778139))
    y_1_17 = tanh (-0.790887+ ((2*scaled_variable_1-1)*-1.62206)+ ((2*scaled_variable_2-1)*0.516651)+ (scaled_variable_3*0.993453)+ (scaled_variable_4*0.461839))
    scaled_variable_5 =  (-1.48881+ (y_1_1*-2.69778)+ (y_1_2*1.94478)+ (y_1_3*-1.07072)+ (y_1_4*-4.57894)+ (y_1_5*1.32115)+ (y_1_6*-1.98091)+ (y_1_7*1.27693)+ (y_1_8*-2.73367)+ (y_1_9*2.84201)+ (y_1_10*-2.42746)+ (y_1_11*2.37924)+ (y_1_12*-0.083309)+ (y_1_13*2.01859)+ (y_1_14*2.07783)+ (y_1_15*0.759943)+ (y_1_16*-4.22006)+ (y_1_17*1.566))
    demanda_media = 128.57915727459016
    demanda_desviacion = 25.02204741070894
    demanda_estandarizada = 3.1103769696596117 * scaled_variable_5 + (-0.057355709188526866)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
