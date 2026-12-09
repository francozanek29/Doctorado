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
    scaled_variable_1 = (variable_1-152)/(181-152)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-12.7792)/5.24723
    scaled_variable_4 = (variable_4-76.675)/16.5307
    y_1_1 = tanh (-0.905918+ ((2*scaled_variable_1-1)*1.84332)+ ((2*scaled_variable_2-1)*-0.456611)+ (scaled_variable_3*0.64842)+ (scaled_variable_4*0.788404))
    y_1_2 = tanh (-2.81079+ ((2*scaled_variable_1-1)*-0.67855)+ ((2*scaled_variable_2-1)*-2.13376)+ (scaled_variable_3*-0.200761)+ (scaled_variable_4*-0.180733))
    y_1_3 = tanh (-4.14111+ ((2*scaled_variable_1-1)*-0.0465153)+ ((2*scaled_variable_2-1)*7.33744)+ (scaled_variable_3*-0.0194368)+ (scaled_variable_4*0.1249))
    y_1_4 = tanh (0.725982+ ((2*scaled_variable_1-1)*-0.710235)+ ((2*scaled_variable_2-1)*0.566144)+ (scaled_variable_3*-0.150096)+ (scaled_variable_4*-0.206246))
    y_1_5 = tanh (0.865446+ ((2*scaled_variable_1-1)*-0.211575)+ ((2*scaled_variable_2-1)*1.77112)+ (scaled_variable_3*0.0155874)+ (scaled_variable_4*-0.0158775))
    y_1_6 = tanh (1.32511+ ((2*scaled_variable_1-1)*2.09049)+ ((2*scaled_variable_2-1)*2.05377)+ (scaled_variable_3*1.14485)+ (scaled_variable_4*1.16623))
    y_1_7 = tanh (0.533313+ ((2*scaled_variable_1-1)*0.914728)+ ((2*scaled_variable_2-1)*1.20157)+ (scaled_variable_3*0.370926)+ (scaled_variable_4*0.374258))
    y_1_8 = tanh (-3.61655+ ((2*scaled_variable_1-1)*-0.799755)+ ((2*scaled_variable_2-1)*0.214782)+ (scaled_variable_3*2.14523)+ (scaled_variable_4*1.3912))
    scaled_variable_5 =  (4.25554+ (y_1_1*-1.3445)+ (y_1_2*2.55407)+ (y_1_3*0.814931)+ (y_1_4*-5.23752)+ (y_1_5*2.91776)+ (y_1_6*0.772599)+ (y_1_7*-2.20154)+ (y_1_8*0.356261))
    demanda_media = 142.69848983680555
    demanda_desviacion = 27.531070677027145
    demanda_estandarizada = 2.3508711578735015 * scaled_variable_5 + (0.31108525577034574)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
