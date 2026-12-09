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
    y_1_1 = tanh (1.21016+ ((2*scaled_variable_1-1)*0.326974)+ ((2*scaled_variable_2-1)*2.18776)+ (scaled_variable_3*0.142732)+ (scaled_variable_4*0.0868134))
    y_1_2 = tanh (1.38301+ ((2*scaled_variable_1-1)*0.56926)+ ((2*scaled_variable_2-1)*-0.986179)+ (scaled_variable_3*-0.259624)+ (scaled_variable_4*-0.295384))
    y_1_3 = tanh (1.86436+ ((2*scaled_variable_1-1)*-2.03526)+ ((2*scaled_variable_2-1)*0.150844)+ (scaled_variable_3*0.160818)+ (scaled_variable_4*0.144995))
    y_1_4 = tanh (0.390247+ ((2*scaled_variable_1-1)*-0.220233)+ ((2*scaled_variable_2-1)*2.62256)+ (scaled_variable_3*-1.09576)+ (scaled_variable_4*-0.923614))
    y_1_5 = tanh (-0.883872+ ((2*scaled_variable_1-1)*-1.37752)+ ((2*scaled_variable_2-1)*0.098686)+ (scaled_variable_3*-0.83129)+ (scaled_variable_4*-0.904668))
    y_1_6 = tanh (-4.21778+ ((2*scaled_variable_1-1)*5.11301)+ ((2*scaled_variable_2-1)*0.0990514)+ (scaled_variable_3*-0.140907)+ (scaled_variable_4*-0.129323))
    y_1_7 = tanh (1.0451+ ((2*scaled_variable_1-1)*3.19887)+ ((2*scaled_variable_2-1)*0.254983)+ (scaled_variable_3*0.061018)+ (scaled_variable_4*-0.0343134))
    y_1_8 = tanh (1.776+ ((2*scaled_variable_1-1)*5.1041)+ ((2*scaled_variable_2-1)*0.352242)+ (scaled_variable_3*-0.0632862)+ (scaled_variable_4*-0.108424))
    y_1_9 = tanh (-2.19009+ ((2*scaled_variable_1-1)*-1.38501)+ ((2*scaled_variable_2-1)*-1.1136)+ (scaled_variable_3*1.68831)+ (scaled_variable_4*1.34656))
    y_1_10 = tanh (0.444461+ ((2*scaled_variable_1-1)*-10.0022)+ ((2*scaled_variable_2-1)*-0.254439)+ (scaled_variable_3*0.13382)+ (scaled_variable_4*-0.00653083))
    y_1_11 = tanh (-0.420532+ ((2*scaled_variable_1-1)*0.187832)+ ((2*scaled_variable_2-1)*-1.73011)+ (scaled_variable_3*0.524647)+ (scaled_variable_4*0.443119))
    y_1_12 = tanh (-2.41297+ ((2*scaled_variable_1-1)*-2.80978)+ ((2*scaled_variable_2-1)*-0.86657)+ (scaled_variable_3*0.309306)+ (scaled_variable_4*-0.0114059))
    y_1_13 = tanh (-0.35834+ ((2*scaled_variable_1-1)*0.509458)+ ((2*scaled_variable_2-1)*0.382615)+ (scaled_variable_3*-0.573773)+ (scaled_variable_4*-0.494218))
    y_1_14 = tanh (-1.26073+ ((2*scaled_variable_1-1)*-2.39541)+ ((2*scaled_variable_2-1)*0.146036)+ (scaled_variable_3*-1.20587)+ (scaled_variable_4*-1.19216))
    y_1_15 = tanh (-1.40292+ ((2*scaled_variable_1-1)*4.38054)+ ((2*scaled_variable_2-1)*0.397663)+ (scaled_variable_3*0.128125)+ (scaled_variable_4*-0.0910409))
    y_1_16 = tanh (-4.62258+ ((2*scaled_variable_1-1)*-0.00914093)+ ((2*scaled_variable_2-1)*7.81703)+ (scaled_variable_3*-0.00396314)+ (scaled_variable_4*0.0618721))
    y_1_17 = tanh (-1.35273+ ((2*scaled_variable_1-1)*-0.459441)+ ((2*scaled_variable_2-1)*-1.37939)+ (scaled_variable_3*-0.0182737)+ (scaled_variable_4*-0.058903))
    scaled_variable_5 =  (2.09376+ (y_1_1*1.43554)+ (y_1_2*1.49808)+ (y_1_3*-5.47796)+ (y_1_4*-0.693483)+ (y_1_5*1.15765)+ (y_1_6*-2.17056)+ (y_1_7*-3.14283)+ (y_1_8*2.27708)+ (y_1_9*0.382575)+ (y_1_10*-0.989617)+ (y_1_11*-1.8445)+ (y_1_12*-1.05322)+ (y_1_13*-1.5256)+ (y_1_14*-0.71839)+ (y_1_15*-1.09534)+ (y_1_16*0.753708)+ (y_1_17*3.31017))
    demanda_media = 133.04336458333333
    demanda_desviacion = 25.76744144179894
    demanda_estandarizada = 2.644519447299952 * scaled_variable_5 + (0.7276677220366523)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
