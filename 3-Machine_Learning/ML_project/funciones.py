import pandas as pd
import numpy as np 
from sklearn.model_selection import train_test_split
import os

def preparar_df_ml(ruta_csv, ruta_salida_data='../data/'):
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

    #Feature Engineering basado en los hallazgos del EDa
    df['Es_Acero_A400'] = df['TypeOfSteel_A400']
    df['Ancho_Defecto'] =df['X_Maximum'] - df['X_Minimum']
    df['Alto_Defecto'] = df['Y_Maximum'] - df['Y_Minimum']
    df['X_Centro'] = (df['X_Minimum'] + df['X_Maximum']) / 2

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



    