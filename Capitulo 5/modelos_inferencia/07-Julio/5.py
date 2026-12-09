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
    scaled_variable_1 = (variable_1-182)/(212-182)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-12.9834)/5.76757
    scaled_variable_4 = (variable_4-72.7392)/18.6126
    y_1_1 = tanh (4.25247+ ((2*scaled_variable_1-1)*0.043572)+ ((2*scaled_variable_2-1)*-7.0597)+ (scaled_variable_3*-0.0608488)+ (scaled_variable_4*-0.0573186))
    y_1_2 = tanh (-2.56718+ ((2*scaled_variable_1-1)*-0.0625382)+ ((2*scaled_variable_2-1)*3.84914)+ (scaled_variable_3*0.119348)+ (scaled_variable_4*0.0129288))
    y_1_3 = tanh (3.30207+ ((2*scaled_variable_1-1)*-0.154792)+ ((2*scaled_variable_2-1)*-0.0992839)+ (scaled_variable_3*1.71352)+ (scaled_variable_4*1.5064))
    y_1_4 = tanh (1.15382+ ((2*scaled_variable_1-1)*-0.551218)+ ((2*scaled_variable_2-1)*0.222514)+ (scaled_variable_3*-0.312718)+ (scaled_variable_4*-0.763015))
    y_1_5 = tanh (3.25194+ ((2*scaled_variable_1-1)*0.869927)+ ((2*scaled_variable_2-1)*-0.0157496)+ (scaled_variable_3*1.66151)+ (scaled_variable_4*1.42078))
    scaled_variable_5 =  (-0.635559+ (y_1_1*-1.11669)+ (y_1_2*-0.931186)+ (y_1_3*-2.49654)+ (y_1_4*0.320098)+ (y_1_5*2.67726))
    demanda_media = 133.04336458333333
    demanda_desviacion = 25.76744144179894
    demanda_estandarizada = 2.644519447299952 * scaled_variable_5 + (0.7276677220366523)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
