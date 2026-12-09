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
    y_1_1 = tanh (1.99428+ ((2*scaled_variable_1-1)*-1.3287)+ ((2*scaled_variable_2-1)*0.614067)+ (scaled_variable_3*0.980432)+ (scaled_variable_4*-0.00975118))
    y_1_2 = tanh (1.73551+ ((2*scaled_variable_1-1)*0.511004)+ ((2*scaled_variable_2-1)*2.20457)+ (scaled_variable_3*-0.835665)+ (scaled_variable_4*-0.122966))
    y_1_3 = tanh (-1.86716+ ((2*scaled_variable_1-1)*1.02312)+ ((2*scaled_variable_2-1)*-1.08726)+ (scaled_variable_3*-0.35834)+ (scaled_variable_4*0.130119))
    y_1_4 = tanh (-3.08884+ ((2*scaled_variable_1-1)*-0.0102695)+ ((2*scaled_variable_2-1)*4.52682)+ (scaled_variable_3*0.0239834)+ (scaled_variable_4*0.0472201))
    y_1_5 = tanh (1.21434+ ((2*scaled_variable_1-1)*-0.105493)+ ((2*scaled_variable_2-1)*-1.12772)+ (scaled_variable_3*0.00921332)+ (scaled_variable_4*-0.00102933))
    y_1_6 = tanh (-0.285715+ ((2*scaled_variable_1-1)*0.247933)+ ((2*scaled_variable_2-1)*-1.85223)+ (scaled_variable_3*-0.063695)+ (scaled_variable_4*0.0871815))
    y_1_7 = tanh (-1.8373+ ((2*scaled_variable_1-1)*-0.005551)+ ((2*scaled_variable_2-1)*-1.56321)+ (scaled_variable_3*0.151237)+ (scaled_variable_4*0.0798368))
    y_1_8 = tanh (0.194318+ ((2*scaled_variable_1-1)*-2.96775)+ ((2*scaled_variable_2-1)*-0.237857)+ (scaled_variable_3*-0.451964)+ (scaled_variable_4*-0.196859))
    scaled_variable_5 =  (-0.369383+ (y_1_1*-0.958982)+ (y_1_2*0.679857)+ (y_1_3*-1.79238)+ (y_1_4*1.3692)+ (y_1_5*4.20876)+ (y_1_6*-1.32795)+ (y_1_7*3.81314)+ (y_1_8*-0.421686))
    demanda_media = 131.3760012511727
    demanda_desviacion = 26.63309515913722
    demanda_estandarizada = 2.4312232436035655 * scaled_variable_5 + (0.22104072822371898)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
