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
    scaled_variable_1 = (variable_1-213)/(243-213)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-15.6478)/6.47039
    scaled_variable_4 = (variable_4-64.3515)/21.1327
    y_1_1 = tanh (4.41498+ ((2*scaled_variable_1-1)*0.0990395)+ ((2*scaled_variable_2-1)*-7.31808)+ (scaled_variable_3*-0.0208003)+ (scaled_variable_4*-0.0326461))
    y_1_2 = tanh (-3.39243+ ((2*scaled_variable_1-1)*0.00633862)+ ((2*scaled_variable_2-1)*-3.35449)+ (scaled_variable_3*-0.00114526)+ (scaled_variable_4*0.0334461))
    y_1_3 = tanh (1.30232+ ((2*scaled_variable_1-1)*-1.75808)+ ((2*scaled_variable_2-1)*0.207988)+ (scaled_variable_3*-1.04016)+ (scaled_variable_4*-0.337115))
    y_1_4 = tanh (-1.35348+ ((2*scaled_variable_1-1)*0.873978)+ ((2*scaled_variable_2-1)*0.378013)+ (scaled_variable_3*-0.367474)+ (scaled_variable_4*-0.587949))
    y_1_5 = tanh (1.00013+ ((2*scaled_variable_1-1)*0.456051)+ ((2*scaled_variable_2-1)*1.0193)+ (scaled_variable_3*0.171436)+ (scaled_variable_4*0.0375039))
    y_1_6 = tanh (-0.188939+ ((2*scaled_variable_1-1)*0.438944)+ ((2*scaled_variable_2-1)*0.204871)+ (scaled_variable_3*1.41413)+ (scaled_variable_4*0.978658))
    y_1_7 = tanh (-0.269123+ ((2*scaled_variable_1-1)*1.69547)+ ((2*scaled_variable_2-1)*0.537592)+ (scaled_variable_3*0.557204)+ (scaled_variable_4*-0.443769))
    y_1_8 = tanh (-0.465992+ ((2*scaled_variable_1-1)*-0.585174)+ ((2*scaled_variable_2-1)*0.216982)+ (scaled_variable_3*-0.446968)+ (scaled_variable_4*-0.746999))
    y_1_9 = tanh (-0.748+ ((2*scaled_variable_1-1)*1.03948)+ ((2*scaled_variable_2-1)*-0.821176)+ (scaled_variable_3*1.01045)+ (scaled_variable_4*2.21002))
    y_1_10 = tanh (1.35296+ ((2*scaled_variable_1-1)*-4.13682)+ ((2*scaled_variable_2-1)*1.76842)+ (scaled_variable_3*-0.170203)+ (scaled_variable_4*0.417509))
    y_1_11 = tanh (-0.287278+ ((2*scaled_variable_1-1)*-1.24726)+ ((2*scaled_variable_2-1)*-0.0853105)+ (scaled_variable_3*-0.3636)+ (scaled_variable_4*0.0591377))
    y_1_12 = tanh (-1.40606+ ((2*scaled_variable_1-1)*4.99774)+ ((2*scaled_variable_2-1)*-1.94269)+ (scaled_variable_3*0.0248265)+ (scaled_variable_4*-0.514604))
    y_1_13 = tanh (-0.438926+ ((2*scaled_variable_1-1)*2.48103)+ ((2*scaled_variable_2-1)*1.13784)+ (scaled_variable_3*0.731133)+ (scaled_variable_4*-0.886281))
    y_1_14 = tanh (0.897765+ ((2*scaled_variable_1-1)*3.27363)+ ((2*scaled_variable_2-1)*0.185947)+ (scaled_variable_3*0.57355)+ (scaled_variable_4*0.164262))
    y_1_15 = tanh (-1.11656+ ((2*scaled_variable_1-1)*-0.200165)+ ((2*scaled_variable_2-1)*1.37139)+ (scaled_variable_3*-0.0909021)+ (scaled_variable_4*-0.0592914))
    y_1_16 = tanh (-1.72977+ ((2*scaled_variable_1-1)*2.06902)+ ((2*scaled_variable_2-1)*0.715406)+ (scaled_variable_3*-0.118852)+ (scaled_variable_4*-0.376923))
    y_1_17 = tanh (1.19792+ ((2*scaled_variable_1-1)*1.12787)+ ((2*scaled_variable_2-1)*-0.313501)+ (scaled_variable_3*0.889346)+ (scaled_variable_4*1.65518))
    scaled_variable_5 =  (-0.500304+ (y_1_1*-0.991156)+ (y_1_2*1.52179)+ (y_1_3*0.737797)+ (y_1_4*-1.47796)+ (y_1_5*1.86142)+ (y_1_6*0.436564)+ (y_1_7*1.83902)+ (y_1_8*2.64137)+ (y_1_9*0.359009)+ (y_1_10*-1.37418)+ (y_1_11*2.77943)+ (y_1_12*-1.19281)+ (y_1_13*-0.89044)+ (y_1_14*1.04215)+ (y_1_15*-2.24323)+ (y_1_16*1.37645)+ (y_1_17*1.00939))
    demanda_media = 127.30825218413979
    demanda_desviacion = 23.262713316449112
    demanda_estandarizada = 2.5014708821112897 * scaled_variable_5 + (0.36576764284171726)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
