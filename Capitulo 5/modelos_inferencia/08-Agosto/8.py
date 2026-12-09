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
    y_1_1 = tanh (3.37825+ ((2*scaled_variable_1-1)*0.135108)+ ((2*scaled_variable_2-1)*3.11015)+ (scaled_variable_3*0.175912)+ (scaled_variable_4*0.117059))
    y_1_2 = tanh (-1.40064+ ((2*scaled_variable_1-1)*-2.01338)+ ((2*scaled_variable_2-1)*0.0852681)+ (scaled_variable_3*-2.6068)+ (scaled_variable_4*-2.58106))
    y_1_3 = tanh (-1.95789+ ((2*scaled_variable_1-1)*1.01006)+ ((2*scaled_variable_2-1)*-0.0698214)+ (scaled_variable_3*0.724093)+ (scaled_variable_4*0.550686))
    y_1_4 = tanh (-0.995151+ ((2*scaled_variable_1-1)*0.245173)+ ((2*scaled_variable_2-1)*0.991202)+ (scaled_variable_3*0.0863996)+ (scaled_variable_4*0.0259337))
    y_1_5 = tanh (1.2183+ ((2*scaled_variable_1-1)*-0.90598)+ ((2*scaled_variable_2-1)*-0.966308)+ (scaled_variable_3*0.0382378)+ (scaled_variable_4*0.146545))
    y_1_6 = tanh (4.12307+ ((2*scaled_variable_1-1)*0.00107394)+ ((2*scaled_variable_2-1)*-6.81628)+ (scaled_variable_3*-0.0498957)+ (scaled_variable_4*-0.0610112))
    y_1_7 = tanh (0.582741+ ((2*scaled_variable_1-1)*-0.215065)+ ((2*scaled_variable_2-1)*1.67517)+ (scaled_variable_3*-0.231548)+ (scaled_variable_4*-0.165012))
    y_1_8 = tanh (0.86885+ ((2*scaled_variable_1-1)*3.12158)+ ((2*scaled_variable_2-1)*-1.39905)+ (scaled_variable_3*-1.59444)+ (scaled_variable_4*0.119277))
    scaled_variable_5 =  (0.538435+ (y_1_1*-1.47742)+ (y_1_2*-0.175381)+ (y_1_3*0.956385)+ (y_1_4*-3.93202)+ (y_1_5*-1.17184)+ (y_1_6*-1.04944)+ (y_1_7*1.12946)+ (y_1_8*-0.126723))
    demanda_media = 127.30825218413979
    demanda_desviacion = 23.262713316449112
    demanda_estandarizada = 2.5014708821112897 * scaled_variable_5 + (0.36576764284171726)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
