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
    y_1_1 = tanh (-2.19889+ ((2*scaled_variable_1-1)*-2.05514)+ ((2*scaled_variable_2-1)*-0.63677)+ (scaled_variable_3*0.107122)+ (scaled_variable_4*-0.812505))
    y_1_2 = tanh (4.97231+ ((2*scaled_variable_1-1)*4.92991)+ ((2*scaled_variable_2-1)*0.241125)+ (scaled_variable_3*1.29034)+ (scaled_variable_4*0.561111))
    y_1_3 = tanh (0.689246+ ((2*scaled_variable_1-1)*1.99062)+ ((2*scaled_variable_2-1)*-0.0709777)+ (scaled_variable_3*0.0880693)+ (scaled_variable_4*-0.115084))
    y_1_4 = tanh (1.24296+ ((2*scaled_variable_1-1)*0.840034)+ ((2*scaled_variable_2-1)*-0.441215)+ (scaled_variable_3*0.244995)+ (scaled_variable_4*-0.383894))
    y_1_5 = tanh (-0.106657+ ((2*scaled_variable_1-1)*-1.64829)+ ((2*scaled_variable_2-1)*-0.343483)+ (scaled_variable_3*0.261159)+ (scaled_variable_4*-1.37433))
    y_1_6 = tanh (-1.35773+ ((2*scaled_variable_1-1)*0.696287)+ ((2*scaled_variable_2-1)*-0.416333)+ (scaled_variable_3*0.0429649)+ (scaled_variable_4*2.33957))
    y_1_7 = tanh (4.99691+ ((2*scaled_variable_1-1)*5.22203)+ ((2*scaled_variable_2-1)*0.362065)+ (scaled_variable_3*0.619748)+ (scaled_variable_4*0.22606))
    y_1_8 = tanh (-1.50447+ ((2*scaled_variable_1-1)*0.220889)+ ((2*scaled_variable_2-1)*1.1117)+ (scaled_variable_3*-0.0399474)+ (scaled_variable_4*0.322471))
    y_1_9 = tanh (-3.42299+ ((2*scaled_variable_1-1)*0.155731)+ ((2*scaled_variable_2-1)*4.92123)+ (scaled_variable_3*-0.0576331)+ (scaled_variable_4*-0.0643739))
    y_1_10 = tanh (-1.96814+ ((2*scaled_variable_1-1)*3.66022)+ ((2*scaled_variable_2-1)*2.07643)+ (scaled_variable_3*1.25505)+ (scaled_variable_4*0.727537))
    y_1_11 = tanh (1.90744+ ((2*scaled_variable_1-1)*0.210507)+ ((2*scaled_variable_2-1)*-0.0948663)+ (scaled_variable_3*-0.454622)+ (scaled_variable_4*0.912837))
    y_1_12 = tanh (0.421896+ ((2*scaled_variable_1-1)*0.629258)+ ((2*scaled_variable_2-1)*-0.50532)+ (scaled_variable_3*-0.337879)+ (scaled_variable_4*1.12721))
    y_1_13 = tanh (0.924153+ ((2*scaled_variable_1-1)*0.50332)+ ((2*scaled_variable_2-1)*0.969411)+ (scaled_variable_3*0.140355)+ (scaled_variable_4*0.0352166))
    y_1_14 = tanh (3.9963+ ((2*scaled_variable_1-1)*-2.76408)+ ((2*scaled_variable_2-1)*-0.323147)+ (scaled_variable_3*-0.339321)+ (scaled_variable_4*-1.02259))
    y_1_15 = tanh (0.521092+ ((2*scaled_variable_1-1)*0.898271)+ ((2*scaled_variable_2-1)*0.184413)+ (scaled_variable_3*-0.878931)+ (scaled_variable_4*-0.283688))
    y_1_16 = tanh (-2.5357+ ((2*scaled_variable_1-1)*2.44213)+ ((2*scaled_variable_2-1)*-0.986952)+ (scaled_variable_3*0.658381)+ (scaled_variable_4*-0.227509))
    y_1_17 = tanh (-0.377653+ ((2*scaled_variable_1-1)*-0.03359)+ ((2*scaled_variable_2-1)*-1.84509)+ (scaled_variable_3*-0.0228209)+ (scaled_variable_4*0.146595))
    scaled_variable_5 =  (0.512696+ (y_1_1*1.45815)+ (y_1_2*-1.22949)+ (y_1_3*1.70913)+ (y_1_4*-1.47421)+ (y_1_5*0.419859)+ (y_1_6*0.321352)+ (y_1_7*1.99735)+ (y_1_8*-3.98198)+ (y_1_9*1.12794)+ (y_1_10*-0.204112)+ (y_1_11*1.04302)+ (y_1_12*0.916684)+ (y_1_13*-2.59713)+ (y_1_14*-1.10563)+ (y_1_15*-0.777039)+ (y_1_16*0.653725)+ (y_1_17*-2.41195))
    demanda_media = 139.54362886424732
    demanda_desviacion = 25.950852026394873
    demanda_estandarizada = 2.406799589334209 * scaled_variable_5 + (0.0441554340715753)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
