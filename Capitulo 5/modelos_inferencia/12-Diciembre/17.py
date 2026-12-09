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
    y_1_1 = tanh (0.421606+ ((2*scaled_variable_1-1)*-0.000424294)+ ((2*scaled_variable_2-1)*-0.119043)+ (scaled_variable_3*-0.543088)+ (scaled_variable_4*-1.06679))
    y_1_2 = tanh (-0.484487+ ((2*scaled_variable_1-1)*-0.10068)+ ((2*scaled_variable_2-1)*-1.20277)+ (scaled_variable_3*-0.285426)+ (scaled_variable_4*0.0345226))
    y_1_3 = tanh (-2.63431+ ((2*scaled_variable_1-1)*0.463407)+ ((2*scaled_variable_2-1)*-1.37746)+ (scaled_variable_3*-0.780313)+ (scaled_variable_4*0.470972))
    y_1_4 = tanh (-0.158274+ ((2*scaled_variable_1-1)*0.492525)+ ((2*scaled_variable_2-1)*0.228287)+ (scaled_variable_3*-0.293334)+ (scaled_variable_4*-0.278802))
    y_1_5 = tanh (1.67763+ ((2*scaled_variable_1-1)*0.198242)+ ((2*scaled_variable_2-1)*-1.78746)+ (scaled_variable_3*-0.102245)+ (scaled_variable_4*-0.378974))
    y_1_6 = tanh (1.43142+ ((2*scaled_variable_1-1)*-3.28272)+ ((2*scaled_variable_2-1)*-0.69956)+ (scaled_variable_3*-0.726018)+ (scaled_variable_4*-0.0089675))
    y_1_7 = tanh (0.330639+ ((2*scaled_variable_1-1)*0.569084)+ ((2*scaled_variable_2-1)*4.186)+ (scaled_variable_3*-0.246955)+ (scaled_variable_4*1.2017))
    y_1_8 = tanh (4.53571+ ((2*scaled_variable_1-1)*-5.32798)+ ((2*scaled_variable_2-1)*-1.5119)+ (scaled_variable_3*-0.518967)+ (scaled_variable_4*-0.0123687))
    y_1_9 = tanh (0.954239+ ((2*scaled_variable_1-1)*-1.57226)+ ((2*scaled_variable_2-1)*-0.448646)+ (scaled_variable_3*-0.509729)+ (scaled_variable_4*-0.0510072))
    y_1_10 = tanh (-1.00412+ ((2*scaled_variable_1-1)*-6.01693)+ ((2*scaled_variable_2-1)*3.06358)+ (scaled_variable_3*-0.435144)+ (scaled_variable_4*0.482139))
    y_1_11 = tanh (2.7243+ ((2*scaled_variable_1-1)*-0.171946)+ ((2*scaled_variable_2-1)*2.31639)+ (scaled_variable_3*0.05642)+ (scaled_variable_4*0.180541))
    y_1_12 = tanh (0.0262206+ ((2*scaled_variable_1-1)*1.1693)+ ((2*scaled_variable_2-1)*0.064093)+ (scaled_variable_3*-0.611023)+ (scaled_variable_4*0.46543))
    y_1_13 = tanh (-3.73344+ ((2*scaled_variable_1-1)*-0.166335)+ ((2*scaled_variable_2-1)*5.32899)+ (scaled_variable_3*0.0232405)+ (scaled_variable_4*0.0968135))
    y_1_14 = tanh (0.928808+ ((2*scaled_variable_1-1)*-0.207067)+ ((2*scaled_variable_2-1)*1.58477)+ (scaled_variable_3*0.907547)+ (scaled_variable_4*0.682214))
    y_1_15 = tanh (2.5978+ ((2*scaled_variable_1-1)*-0.294393)+ ((2*scaled_variable_2-1)*-0.25329)+ (scaled_variable_3*1.62151)+ (scaled_variable_4*2.41406))
    y_1_16 = tanh (5.54444+ ((2*scaled_variable_1-1)*9.89853)+ ((2*scaled_variable_2-1)*0.0154944)+ (scaled_variable_3*0.838129)+ (scaled_variable_4*0.649609))
    y_1_17 = tanh (-0.176343+ ((2*scaled_variable_1-1)*-1.11622)+ ((2*scaled_variable_2-1)*-0.342947)+ (scaled_variable_3*0.00646251)+ (scaled_variable_4*0.249399))
    scaled_variable_5 =  (1.03372+ (y_1_1*-1.83802)+ (y_1_2*-2.59663)+ (y_1_3*-0.447112)+ (y_1_4*3.89196)+ (y_1_5*2.8866)+ (y_1_6*1.12331)+ (y_1_7*-0.259839)+ (y_1_8*0.902358)+ (y_1_9*-2.08713)+ (y_1_10*-0.130571)+ (y_1_11*-2.57824)+ (y_1_12*-0.39192)+ (y_1_13*1.15911)+ (y_1_14*-1.21267)+ (y_1_15*0.639502)+ (y_1_16*-0.295217)+ (y_1_17*1.78389))
    demanda_media = 131.3760012511727
    demanda_desviacion = 26.63309515913722
    demanda_estandarizada = 2.4312232436035655 * scaled_variable_5 + (0.22104072822371898)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
