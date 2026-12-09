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
    y_1_1 = tanh (3.76292+ ((2*scaled_variable_1-1)*0.0630468)+ ((2*scaled_variable_2-1)*-5.53681)+ (scaled_variable_3*0.0526844)+ (scaled_variable_4*-0.00874479))
    y_1_2 = tanh (-2.63961+ ((2*scaled_variable_1-1)*0.938662)+ ((2*scaled_variable_2-1)*-0.0743888)+ (scaled_variable_3*2.69062)+ (scaled_variable_4*2.00571))
    y_1_3 = tanh (-0.0259668+ ((2*scaled_variable_1-1)*0.0139511)+ ((2*scaled_variable_2-1)*-1.1567)+ (scaled_variable_3*-0.168403)+ (scaled_variable_4*-0.0602458))
    y_1_4 = tanh (3.18393+ ((2*scaled_variable_1-1)*1.19885)+ ((2*scaled_variable_2-1)*-0.873774)+ (scaled_variable_3*-3.88869)+ (scaled_variable_4*-3.36629))
    y_1_5 = tanh (-0.649603+ ((2*scaled_variable_1-1)*-0.128225)+ ((2*scaled_variable_2-1)*4.29582)+ (scaled_variable_3*-0.011982)+ (scaled_variable_4*-0.145694))
    y_1_6 = tanh (2.53412+ ((2*scaled_variable_1-1)*0.0419451)+ ((2*scaled_variable_2-1)*2.04035)+ (scaled_variable_3*-0.110009)+ (scaled_variable_4*-0.0920114))
    y_1_7 = tanh (-2.39231+ ((2*scaled_variable_1-1)*-0.0387349)+ ((2*scaled_variable_2-1)*3.08219)+ (scaled_variable_3*-0.053099)+ (scaled_variable_4*-0.00277188))
    y_1_8 = tanh (1.42723+ ((2*scaled_variable_1-1)*-6.3895)+ ((2*scaled_variable_2-1)*-0.464807)+ (scaled_variable_3*2.5961)+ (scaled_variable_4*1.66456))
    scaled_variable_5 =  (0.991205+ (y_1_1*-1.19933)+ (y_1_2*-0.301591)+ (y_1_3*-1.28376)+ (y_1_4*-0.154237)+ (y_1_5*-0.301734)+ (y_1_6*-1.89544)+ (y_1_7*-1.68198)+ (y_1_8*-0.143402))
    demanda_media = 132.72372530241935
    demanda_desviacion = 25.907874161208102
    demanda_estandarizada = 2.7819727528211478 * scaled_variable_5 + (0.31284985588345543)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
