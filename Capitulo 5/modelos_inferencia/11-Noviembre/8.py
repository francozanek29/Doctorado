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
    scaled_variable_1 = (variable_1-305)/(334-305)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-20.742)/5.45665
    scaled_variable_4 = (variable_4-67.4757)/19.7179
    y_1_1 = tanh (-3.56482+ ((2*scaled_variable_1-1)*-5.95419)+ ((2*scaled_variable_2-1)*-0.309266)+ (scaled_variable_3*0.585363)+ (scaled_variable_4*0.691325))
    y_1_2 = tanh (4.83216+ ((2*scaled_variable_1-1)*8.06959)+ ((2*scaled_variable_2-1)*0.386583)+ (scaled_variable_3*-0.758044)+ (scaled_variable_4*-0.915212))
    y_1_3 = tanh (3.54025+ ((2*scaled_variable_1-1)*0.00504574)+ ((2*scaled_variable_2-1)*2.89718)+ (scaled_variable_3*-0.0103768)+ (scaled_variable_4*0.0459774))
    y_1_4 = tanh (-2.09751+ ((2*scaled_variable_1-1)*-1.68441)+ ((2*scaled_variable_2-1)*2.63793)+ (scaled_variable_3*2.47603)+ (scaled_variable_4*2.0177))
    y_1_5 = tanh (-4.81789+ ((2*scaled_variable_1-1)*0.0409092)+ ((2*scaled_variable_2-1)*7.14168)+ (scaled_variable_3*-0.081431)+ (scaled_variable_4*0.0153234))
    y_1_6 = tanh (2.28834+ ((2*scaled_variable_1-1)*0.0523663)+ ((2*scaled_variable_2-1)*-2.35337)+ (scaled_variable_3*-0.122963)+ (scaled_variable_4*-0.136159))
    y_1_7 = tanh (-0.672503+ ((2*scaled_variable_1-1)*-0.00162367)+ ((2*scaled_variable_2-1)*3.5504)+ (scaled_variable_3*0.261383)+ (scaled_variable_4*0.0534549))
    y_1_8 = tanh (0.272013+ ((2*scaled_variable_1-1)*0.0274584)+ ((2*scaled_variable_2-1)*-2.08247)+ (scaled_variable_3*-0.101501)+ (scaled_variable_4*0.0341753))
    scaled_variable_5 =  (1.08931+ (y_1_1*2.58075)+ (y_1_2*2.40325)+ (y_1_3*-1.89841)+ (y_1_4*0.190344)+ (y_1_5*0.679401)+ (y_1_6*1.52587)+ (y_1_7*-0.933426)+ (y_1_8*-1.46607))
    demanda_media = 128.47477554336805
    demanda_desviacion = 26.606620494828164
    demanda_estandarizada = 2.5191944242986017 * scaled_variable_5 + (0.30131502263469706)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
