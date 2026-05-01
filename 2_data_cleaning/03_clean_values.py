import pandas as pd
import numpy as np
import os

# Paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, 'output')
EXCEL_IN = os.path.join(OUTPUT_DIR, 'jugadores_sin_limpiar.xlsx')
EXCEL_OUT = os.path.join(OUTPUT_DIR, 'jugadores_limpios.xlsx')

df = pd.read_excel(EXCEL_IN, sheet_name='Player_Values')

df['nombre'] = df['nombre'].str.replace(' Estad.', '', regex=False)

# Función para convertir los valores al formato numérico
def convertir_valor(valor):
    if pd.isna(valor) or valor == '€-':  # Si el valor es NaN o "€-"
        return np.nan
    if 'mil.' in valor:  # Si contiene "mil."
        numero = float(valor.replace('€', '').replace(' mil.', '')) * 1_000_000
    elif 'k' in valor:  # Si contiene "k"
        numero = float(valor.replace('€', '').replace(' k', '')) * 1_000
    else:  # En caso de otro formato no esperado
        numero = float(valor.replace('€', '').replace(',', '').strip())
    return int(numero)

# Aplicar la conversión a las columnas de los años
for col in ['2024', '2023', '2022', '2021', '2020']:
    df[col] = df[col].apply(convertir_valor)

# Quitar duplicados
df = df.drop_duplicates(subset='nombre', keep='last')


with pd.ExcelWriter(EXCEL_OUT, mode='a', engine='openpyxl', if_sheet_exists='new') as writer:
    df.to_excel(writer, sheet_name='Player_Values', index=False)