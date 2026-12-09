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
    scaled_variable_1 = (variable_1-121)/(151-121)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-14.5262)/4.17368
    scaled_variable_4 = (variable_4-83.0171)/11.6871
    y_1_1 = tanh (-5.82219+ ((2*scaled_variable_1-1)*-4.82982)+ ((2*scaled_variable_2-1)*0.134142)+ (scaled_variable_3*-0.281503)+ (scaled_variable_4*-0.278991))
    y_1_2 = tanh (1.17733+ ((2*scaled_variable_1-1)*-0.309833)+ ((2*scaled_variable_2-1)*1.81789)+ (scaled_variable_3*-0.0228216)+ (scaled_variable_4*-0.0947546))
    y_1_3 = tanh (-0.606807+ ((2*scaled_variable_1-1)*-0.52967)+ ((2*scaled_variable_2-1)*-1.94581)+ (scaled_variable_3*1.82092)+ (scaled_variable_4*2.84198))
    y_1_4 = tanh (-3.05196+ ((2*scaled_variable_1-1)*-0.300649)+ ((2*scaled_variable_2-1)*0.721783)+ (scaled_variable_3*-1.10226)+ (scaled_variable_4*-0.33231))
    y_1_5 = tanh (4.02061+ ((2*scaled_variable_1-1)*-4.08664)+ ((2*scaled_variable_2-1)*-0.454713)+ (scaled_variable_3*0.710978)+ (scaled_variable_4*0.795545))
    y_1_6 = tanh (-4.10457+ ((2*scaled_variable_1-1)*0.0793982)+ ((2*scaled_variable_2-1)*6.99876)+ (scaled_variable_3*0.0418131)+ (scaled_variable_4*0.0835775))
    y_1_7 = tanh (-1.2395+ ((2*scaled_variable_1-1)*-0.103173)+ ((2*scaled_variable_2-1)*1.05747)+ (scaled_variable_3*0.0184451)+ (scaled_variable_4*0.0866467))
    y_1_8 = tanh (0.907859+ ((2*scaled_variable_1-1)*-1.18643)+ ((2*scaled_variable_2-1)*-0.665359)+ (scaled_variable_3*-1.9358)+ (scaled_variable_4*-0.473595))
    y_1_9 = tanh (1.61556+ ((2*scaled_variable_1-1)*-1.18736)+ ((2*scaled_variable_2-1)*-3.25514)+ (scaled_variable_3*-0.966972)+ (scaled_variable_4*-0.54942))
    y_1_10 = tanh (-0.665395+ ((2*scaled_variable_1-1)*-2.10692)+ ((2*scaled_variable_2-1)*-0.654098)+ (scaled_variable_3*-0.272771)+ (scaled_variable_4*-1.54441))
    y_1_11 = tanh (2.03198+ ((2*scaled_variable_1-1)*-0.738495)+ ((2*scaled_variable_2-1)*-0.174417)+ (scaled_variable_3*1.11036)+ (scaled_variable_4*0.945039))
    y_1_12 = tanh (1.29018+ ((2*scaled_variable_1-1)*1.59319)+ ((2*scaled_variable_2-1)*-0.7922)+ (scaled_variable_3*0.725773)+ (scaled_variable_4*0.685955))
    y_1_13 = tanh (-2.14668+ ((2*scaled_variable_1-1)*-0.10539)+ ((2*scaled_variable_2-1)*-1.86713)+ (scaled_variable_3*-0.0713105)+ (scaled_variable_4*-0.0452205))
    y_1_14 = tanh (-0.333373+ ((2*scaled_variable_1-1)*1.32825)+ ((2*scaled_variable_2-1)*-0.708226)+ (scaled_variable_3*1.08032)+ (scaled_variable_4*0.901243))
    y_1_15 = tanh (0.145943+ ((2*scaled_variable_1-1)*0.843466)+ ((2*scaled_variable_2-1)*-0.245989)+ (scaled_variable_3*0.54157)+ (scaled_variable_4*0.471635))
    y_1_16 = tanh (-1.38277+ ((2*scaled_variable_1-1)*1.24399)+ ((2*scaled_variable_2-1)*0.849856)+ (scaled_variable_3*2.37832)+ (scaled_variable_4*0.470668))
    y_1_17 = tanh (-2.80298+ ((2*scaled_variable_1-1)*2.23048)+ ((2*scaled_variable_2-1)*0.396089)+ (scaled_variable_3*-0.918161)+ (scaled_variable_4*-0.848612))
    scaled_variable_5 =  (-0.161559+ (y_1_1*-1.72667)+ (y_1_2*1.36249)+ (y_1_3*0.0691857)+ (y_1_4*0.963342)+ (y_1_5*-1.89773)+ (y_1_6*0.73976)+ (y_1_7*-2.00646)+ (y_1_8*0.586372)+ (y_1_9*0.129948)+ (y_1_10*0.0961057)+ (y_1_11*-1.55097)+ (y_1_12*-1.43492)+ (y_1_13*2.54248)+ (y_1_14*-1.35524)+ (y_1_15*3.54486)+ (y_1_16*0.427262)+ (y_1_17*-3.10735))
    demanda_media = 133.43681975512433
    demanda_desviacion = 27.78466256235121
    demanda_estandarizada = 2.822546425532821 * scaled_variable_5 + (0.7657706908309198)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
