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
    scaled_variable_1 = (variable_1-1)/(31-1)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-23.411)/4.77212
    scaled_variable_4 = (variable_4-71.6557)/17.5612
    y_1_1 = tanh (0.0530656+ ((2*scaled_variable_1-1)*0.101006)+ ((2*scaled_variable_2-1)*-0.56502)+ (scaled_variable_3*0.0337204)+ (scaled_variable_4*0.044535))
    y_1_2 = tanh (0.294616+ ((2*scaled_variable_1-1)*-0.0217802)+ ((2*scaled_variable_2-1)*1.92899)+ (scaled_variable_3*-0.0640938)+ (scaled_variable_4*-0.0719063))
    y_1_3 = tanh (-3.46912+ ((2*scaled_variable_1-1)*0.101254)+ ((2*scaled_variable_2-1)*5.28114)+ (scaled_variable_3*-0.0787641)+ (scaled_variable_4*-0.180036))
    y_1_4 = tanh (0.155089+ ((2*scaled_variable_1-1)*1.08934)+ ((2*scaled_variable_2-1)*-0.119581)+ (scaled_variable_3*-0.0663948)+ (scaled_variable_4*-0.158252))
    y_1_5 = tanh (0.949702+ ((2*scaled_variable_1-1)*2.08929)+ ((2*scaled_variable_2-1)*-0.228823)+ (scaled_variable_3*-0.653318)+ (scaled_variable_4*-1.25262))
    scaled_variable_5 =  (-0.187817+ (y_1_1*7.38631)+ (y_1_2*2.96943)+ (y_1_3*1.0283)+ (y_1_4*-1.30251)+ (y_1_5*0.483741))
    demanda_media = 139.54362886424732
    demanda_desviacion = 25.950852026394873
    demanda_estandarizada = 2.406799589334209 * scaled_variable_5 + (0.0441554340715753)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
