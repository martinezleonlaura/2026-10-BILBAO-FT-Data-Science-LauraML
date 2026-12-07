import pandas as pd
import numpy as np 
from sklearn.model_selection import train_test_split
import os


def preparar_df_ml(ruta_csv, ruta_salida_data='../data/'):
    '''
    Cargar el dataset original, aplicar 'feature engineering' basado en el protecto EDA,
    Separar los defectos conocidos de 'Otro' y guardar train.csv y test.csv
    '''
    df = pd.read_csv(ruta_csv)

    #Consolido las vbles objetivo:
    defect_cols = ['Pastry', 'Z_Scratch', 'K_Scatch', 'Stains', 'Dirtiness', 'Bumps', 'Other_Faults']
    labels = {
        'Pastry': 'Pliegue',
        'Z_Scratch': 'Raya',
        'K_Scatch': 'Surco',
        'Stains': 'Mancha',
        'Dirtiness': 'Suciedad',
        'Bumps': 'Abolladura',
        'Other_Faults': 'Otro'
    }
    df['Tipo_Defecto'] = df[defect_cols].idxmax(axis=1).map(labels)

    #Feature Engineering basado en los hallazgos del EDA
    df['Es_Acero_A400'] = df['TypeOfSteel_A400']
    df['Ancho_Defecto'] =df['X_Maximum'] - df['X_Minimum']
    df['Alto_Defecto'] = df['Y_Maximum'] - df['Y_Minimum']
    df['Ratio_Aspecto'] = df['Alto_Defecto'] / (df['Ancho_Defecto'] + 1e-5) #Sumo 1e-5 para evitar error si div entre 0
    df['X_Centro'] = (df['X_Minimum'] + df['X_Maximum']) / 2
    df['Y_Centro'] = (df['Y_Minimum'] + df['Y_Maximum']) / 2
    df['En_Cabeza_Plancha'] = (df['Y_Centro'] <= 300000).astype(int)
    df['Dist_Linea_120'] = np.abs(df['X_Centro'] - 120)
    df['Densidad_Luminosidad'] = df['Sum_of_Luminosity'] / (df['Pixels_Areas'] + 1)
    df['Rango_Luminosidad'] = (df['Maximum_of_Luminosity'] - df['Minimum_of_Luminosity']) 

    #Divido el espesor (0: Fino, 1: Medio, 2: Grueso)
    df['Rango_Espesor'] = np.where(df['Steel_Plate_Thickness'] <= 60, 0,
                                   np.where(df['Steel_Plate_Thickness'] <= 150, 1, 2))

    #Elimino  columnas objetivo binarias y la columna de acero redundante
    cols_a_eliminar = defect_cols + ['TypeOfSteel_A300', 'TypeOfSteel_A400']
    df_limpio = df.drop(columns=cols_a_eliminar)

    #Separo los defectos conocidos de los NO identificados
    df_conocidos = df_limpio[df_limpio['Tipo_Defecto'] != 'Otro'].copy()
    df_otros = df_limpio[df_limpio['Tipo_Defecto'] == 'Otro'].copy()

    #Codifico los targets manualmente con .map()
    mapeo_target = {
        'Abolladura': 0,
        'Surco': 1,
        'Raya': 2,
        'Pliegue': 3,
        'Mancha': 4,
        'Suciedad': 5
    }
    df_conocidos['Target'] = df_conocidos['Tipo_Defecto'].map(mapeo_target)

    #Divido entre Train/Test y estratificado para evitar el desbalanceo de clases
    df_train, df_test = train_test_split(df_conocidos, test_size=0.2, random_state=42, stratify=df_conocidos['Target'])

    #Guardo los datasets en la ruta especificada 
    os.makedirs(ruta_salida_data, exist_ok=True)
    df_train.to_csv(os.path.join(ruta_salida_data, 'train.csv'), index=False)
    df_test.to_csv(os.path.join(ruta_salida_data, 'test.csv'), index=False)
    df_otros.to_csv(os.path.join(ruta_salida_data, 'otros_sin_clasificar.csv'), index=False)

    print(f'Archivos guardados en "{ruta_salida_data}":')
    print(f' --> train.csv: {df_train.shape}')
    print(f' --> test.csv: {df_test.shape}')
    print(f' --> otros_sin_clasificar.csv: {df_otros.shape}')

    return df_train, df_test, df_otros, mapeo_target


def obtener_xy(df):
    #Separar features 'X' y target 'y' eliminando columnas de etiqueta.
    X = df.copy()
    cols_excluir = ['Tipo_Defecto', 'Target']
    for c in cols_excluir:
        if c in X.columns:
            X = X.drop(columns=c)

    if 'Target' in df.columns:
        y = df['Target']
    else:
        y = None

    return X, y
    




    