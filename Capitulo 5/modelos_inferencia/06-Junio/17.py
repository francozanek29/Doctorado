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
    y_1_1 = tanh (-0.278926+ ((2*scaled_variable_1-1)*0.423054)+ ((2*scaled_variable_2-1)*2.82362)+ (scaled_variable_3*0.0232234)+ (scaled_variable_4*0.220856))
    y_1_2 = tanh (-0.368603+ ((2*scaled_variable_1-1)*-0.274557)+ ((2*scaled_variable_2-1)*-1.04779)+ (scaled_variable_3*0.0479669)+ (scaled_variable_4*-0.105487))
    y_1_3 = tanh (1.99701+ ((2*scaled_variable_1-1)*-2.49068)+ ((2*scaled_variable_2-1)*-0.337123)+ (scaled_variable_3*-0.0945407)+ (scaled_variable_4*-0.0915173))
    y_1_4 = tanh (0.151003+ ((2*scaled_variable_1-1)*-0.272514)+ ((2*scaled_variable_2-1)*0.0047758)+ (scaled_variable_3*-0.113904)+ (scaled_variable_4*0.214491))
    y_1_5 = tanh (2.97948+ ((2*scaled_variable_1-1)*5.4633)+ ((2*scaled_variable_2-1)*-0.0169275)+ (scaled_variable_3*1.70201)+ (scaled_variable_4*1.56506))
    y_1_6 = tanh (-1.24906+ ((2*scaled_variable_1-1)*-0.71593)+ ((2*scaled_variable_2-1)*2.20361)+ (scaled_variable_3*-1.55737)+ (scaled_variable_4*-3.34034))
    y_1_7 = tanh (1.26538+ ((2*scaled_variable_1-1)*1.78241)+ ((2*scaled_variable_2-1)*1.29159)+ (scaled_variable_3*1.56838)+ (scaled_variable_4*0.924119))
    y_1_8 = tanh (-1.51133+ ((2*scaled_variable_1-1)*-4.08606)+ ((2*scaled_variable_2-1)*1.37652)+ (scaled_variable_3*0.928289)+ (scaled_variable_4*1.57568))
    y_1_9 = tanh (3.98944+ ((2*scaled_variable_1-1)*-0.0328157)+ ((2*scaled_variable_2-1)*-6.7823)+ (scaled_variable_3*-0.0497454)+ (scaled_variable_4*-0.0802137))
    y_1_10 = tanh (-2.31171+ ((2*scaled_variable_1-1)*1.16074)+ ((2*scaled_variable_2-1)*0.656558)+ (scaled_variable_3*-0.132262)+ (scaled_variable_4*1.00955))
    y_1_11 = tanh (-2.70306+ ((2*scaled_variable_1-1)*-4.53878)+ ((2*scaled_variable_2-1)*0.463719)+ (scaled_variable_3*-2.64748)+ (scaled_variable_4*-2.28666))
    y_1_12 = tanh (-4.16144+ ((2*scaled_variable_1-1)*5.16128)+ ((2*scaled_variable_2-1)*0.250353)+ (scaled_variable_3*0.305082)+ (scaled_variable_4*0.299935))
    y_1_13 = tanh (-1.5771+ ((2*scaled_variable_1-1)*6.12833)+ ((2*scaled_variable_2-1)*0.0586391)+ (scaled_variable_3*0.142225)+ (scaled_variable_4*0.186714))
    y_1_14 = tanh (0.245979+ ((2*scaled_variable_1-1)*-1.70699)+ ((2*scaled_variable_2-1)*-0.731039)+ (scaled_variable_3*-1.35343)+ (scaled_variable_4*-0.824935))
    y_1_15 = tanh (0.458554+ ((2*scaled_variable_1-1)*0.996797)+ ((2*scaled_variable_2-1)*0.679759)+ (scaled_variable_3*0.838037)+ (scaled_variable_4*0.520397))
    y_1_16 = tanh (2.56003+ ((2*scaled_variable_1-1)*3.91703)+ ((2*scaled_variable_2-1)*-0.318876)+ (scaled_variable_3*2.67659)+ (scaled_variable_4*2.29982))
    y_1_17 = tanh (1.3651+ ((2*scaled_variable_1-1)*0.254976)+ ((2*scaled_variable_2-1)*2.875)+ (scaled_variable_3*-0.00714863)+ (scaled_variable_4*0.129431))
    scaled_variable_5 =  (-0.072984+ (y_1_1*1.51643)+ (y_1_2*5.62364)+ (y_1_3*3.38174)+ (y_1_4*1.57853)+ (y_1_5*0.639)+ (y_1_6*0.0913437)+ (y_1_7*1.60814)+ (y_1_8*-0.242795)+ (y_1_9*-1.02683)+ (y_1_10*-0.616407)+ (y_1_11*1.41365)+ (y_1_12*2.58632)+ (y_1_13*0.839579)+ (y_1_14*-1.21711)+ (y_1_15*-3.90746)+ (y_1_16*1.50498)+ (y_1_17*2.49343))
    demanda_media = 142.69848983680555
    demanda_desviacion = 27.531070677027145
    demanda_estandarizada = 2.3508711578735015 * scaled_variable_5 + (0.31108525577034574)
    variable_5 = demanda_media + demanda_desviacion * demanda_estandarizada
    
    return variable_5 
