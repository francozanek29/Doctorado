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
    scaled_variable_1 = (variable_1-91)/(120-91)
    scaled_variable_2 = (variable_2-0)/(23.45-0)
    scaled_variable_3 = (variable_3-17.9337)/4.16437
    scaled_variable_4 = (variable_4-82.4655)/12.9043
    y_1_1 = tanh (-3.7625+ ((2*scaled_variable_1-1)*3.88038)+ ((2*scaled_variable_2-1)*-0.190863)+ (scaled_variable_3*0.114652)+ (scaled_variable_4*-0.0869346))
    y_1_2 = tanh (0.165133+ ((2*scaled_variable_1-1)*-3.64247)+ ((2*scaled_variable_2-1)*0.778185)+ (scaled_variable_3*0.163296)+ (scaled_variable_4*0.188049))
    y_1_3 = tanh (0.872781+ ((2*scaled_variable_1-1)*3.50408)+ ((2*scaled_variable_2-1)*0.307284)+ (scaled_variable_3*0.0340022)+ (scaled_variable_4*-0.00573059))
    y_1_4 = tanh (4.24078+ ((2*scaled_variable_1-1)*-0.0637378)+ ((2*scaled_variable_2-1)*-6.99049)+ (scaled_variable_3*-0.00032987)+ (scaled_variable_4*-0.031461))
    y_1_5 = tanh (-0.48683+ ((2*scaled_variable_1-1)*0.268616)+ ((2*scaled_variable_2-1)*0.777013)+ (scaled_variable_3*-0.836725)+ (scaled_variable_4*-0.305127))
    y_1_6 = tanh (-0.761577+ ((2*scaled_variable_1-1)*-0.621237)+ ((2*scaled_variable_2-1)*-1.26909)+ (scaled_variable_3*-0.0742565)+ (scaled_variable_4*-0.0107546))
    y_1_7 = tanh (0.58384+ ((2*scaled_variable_1-1)*-0.617234)+ ((2*scaled_variable_2-1)*0.558533)+ (scaled_variable_3*-0.320759)+ (scaled_variable_4*0.0107342))
    y_1_8 = tanh (-0.086959+ ((2*scaled_variable_1-1)*-0.090772)+ ((2*scaled_variable_2-1)*0.488231)+ (scaled_variable_3*-0.592986)+ (scaled_variable_4*-0.275521))
    y_1_9 = tanh (-1.63297+ ((2*scaled_variable_1-1)*4.53604)+ ((2*scaled_variable_2-1)*0.597644)+ (scaled_variable_3*-0.00743307)+ (scaled_variable_4*-0.101318))
    y_1_10 = tanh (0.312091+ ((2*scaled_variable_1-1)*-5.72501)+ ((2*scaled_variable_2-1)*0.875066)+ (scaled_variable_3*0.159621)+ (scaled_variable_4*0.199712))
    y_1_11 = tanh (-2.41258+ ((2*scaled_variable_1-1)*-7.34481)+ ((2*scaled_variable_2-1)*-0.423103)+ (scaled_variable_3*0.124074)+ (scaled_variable_4*0.107505))
    y_1_12 = tanh (-0.527984+ ((2*scaled_variable_1-1)*-0.906136)+ ((2*scaled_variable_2-1)*0.554995)+ (scaled_variable_3*0.0376309)+ (scaled_variable_4*-0.138627))
    y_1_13 = tanh (1.1796+ ((2*scaled_variable_1-1)*2.34715)+ ((2*scaled_variable_2-1)*-1.75793)+ (scaled_variable_3*-0.24512)+ (scaled_variable_4*0.640257))
    y_1_14 = tanh (1.38327+ ((2*scaled_variable_1-1)*0.497301)+ ((2*scaled_variable_2-1)*-1.38127)+ (scaled_variable_3*0.0941087)+ (scaled_variable_4*-0.0616053))
    y_1_15 = tanh (1.46427+ ((2*scaled_variable_1-1)*2.11447)+ ((2*scaled_variable_2-1)*-0.544311)+ (scaled_variable_3*-0.221787)+ (scaled_variable_4*-0.121884))
    y_1_16 = tanh (-2.97788+ ((2*scaled_variable_1-1)*0.279348)+ ((2*scaled_variable_2-1)*-2.33365)+ (scaled_variable_3*-0.0330148)+ (scaled_variable_4*0.109852))
    y_1_17 = tanh (-0.6506+ ((2*scaled_variable_1-1)*2.01089)+ ((2*scaled_variable_2-1)*0.553134)+ (scaled_variable_3*-0.106904)+ (scaled_variable_4*-0.070375))
    scaled_variable_5 =  (0.275099+ (y_1_1*-1.93063)+ (y_1_2*2.15675)+ (y_1_3*-3.49392)+ (y_1_4*-1.03644)+ (y_1_5*-0.996545)+ (y_1_6*-2.05102)+ (y_1_7*-1.96836)+ (y_1_8*1.85264)+ (y_1_9*-2.09835)+ (y_1_10*-1.87794)+ (y_1_11*-1.56378)+ (y_1_12*-3.07857)+ (y_1_13*-0.36088)+ (y_1_14*2.15254)+ (y_1_15*-1.40661)+ (y_1_16*3.05343)+ (y_1_17*3.32963))
    demanda_media = 124.32621527777778
    demanda_desviacion = 22.937777417501582
    demanda_estandarizada = 2.372309182775522 * scaled_variable_5 + (0.2546142381591887)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
