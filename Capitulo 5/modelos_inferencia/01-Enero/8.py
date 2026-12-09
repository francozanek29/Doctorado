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
    y_1_1 = tanh (-1.33337+ ((2*scaled_variable_1-1)*-0.187453)+ ((2*scaled_variable_2-1)*-1.27405)+ (scaled_variable_3*0.0251795)+ (scaled_variable_4*-0.247638))
    y_1_2 = tanh (-6.51368+ ((2*scaled_variable_1-1)*-5.1229)+ ((2*scaled_variable_2-1)*-0.264705)+ (scaled_variable_3*0.00345175)+ (scaled_variable_4*-0.536279))
    y_1_3 = tanh (-2.57468+ ((2*scaled_variable_1-1)*-0.97331)+ ((2*scaled_variable_2-1)*2.5633)+ (scaled_variable_3*-0.363518)+ (scaled_variable_4*-1.16992))
    y_1_4 = tanh (0.381134+ ((2*scaled_variable_1-1)*-1.36303)+ ((2*scaled_variable_2-1)*1.39622)+ (scaled_variable_3*-1.03497)+ (scaled_variable_4*-3.39746))
    y_1_5 = tanh (-0.137418+ ((2*scaled_variable_1-1)*-0.607364)+ ((2*scaled_variable_2-1)*-1.90137)+ (scaled_variable_3*0.454419)+ (scaled_variable_4*1.57773))
    y_1_6 = tanh (1.43597+ ((2*scaled_variable_1-1)*-1.41986)+ ((2*scaled_variable_2-1)*1.15186)+ (scaled_variable_3*0.793031)+ (scaled_variable_4*1.79188))
    y_1_7 = tanh (-1.13049+ ((2*scaled_variable_1-1)*0.376828)+ ((2*scaled_variable_2-1)*-4.70892)+ (scaled_variable_3*0.381154)+ (scaled_variable_4*0.575365))
    y_1_8 = tanh (0.0523226+ ((2*scaled_variable_1-1)*-3.4833)+ ((2*scaled_variable_2-1)*-1.85976)+ (scaled_variable_3*-1.63803)+ (scaled_variable_4*-3.12475))
    scaled_variable_5 =  (-0.740446+ (y_1_1*1.63166)+ (y_1_2*-2.02682)+ (y_1_3*0.393403)+ (y_1_4*-0.148114)+ (y_1_5*-0.182554)+ (y_1_6*0.2697)+ (y_1_7*-0.496668)+ (y_1_8*-0.197727))
    demanda_media = 139.54362886424732
    demanda_desviacion = 25.950852026394873
    demanda_estandarizada = 2.406799589334209 * scaled_variable_5 + (0.0441554340715753)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
