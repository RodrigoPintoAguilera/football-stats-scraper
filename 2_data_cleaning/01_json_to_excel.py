import pandas as pd
import json
import os

# Paths (relative to this script). Update these if the project layout changes.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCRAPING_OUTPUT = os.path.join(SCRIPT_DIR, '..', '1_scraping', 'output')
CLEANING_OUTPUT = os.path.join(SCRIPT_DIR, 'output')
os.makedirs(CLEANING_OUTPUT, exist_ok=True)

VALORES_JSON = os.path.join(SCRAPING_OUTPUT, 'valores.json')
STATS_JSON = os.path.join(SCRAPING_OUTPUT, 'stats.json')
EXCEL_OUT = os.path.join(CLEANING_OUTPUT, 'jugadores_sin_limpiar.xlsx')


# Transformar el json de valores de mercado a data frame de pandas.

# Leer el archivo JSON y cargarlo en un DataFrame de pandas.
df = pd.read_json(VALORES_JSON) 

# Expandir la columna "valores" (que contiene un diccionario) en múltiples columnas.
# Cada clave del diccionario se convierte en una columna independiente.
valores_df = df["valores"].apply(pd.Series) 

# Combinar el DataFrame original (sin la columna "valores") con el DataFrame expandido.
# Esto añade las nuevas columnas creadas a partir del diccionario a "df".
df = pd.concat([df.drop(columns="valores"), valores_df], axis=1)


# Transformar el json de estadísticas a data frame de pandas.

# Leer el archivo JSON y cargarlo.

with open(STATS_JSON, 'r', encoding='utf-8') as archivo:
    datos = json.load(archivo)


# Identificar todas las temporadas y estadísticas
temporadas = set()
estadisticas_columnas = set()

for jugador in datos:
    # Asegurarse de que jugador no es None y tiene estadísticas válidas
    if jugador and isinstance(jugador.get('estadisticas'), dict):
        for temporada, stats in jugador['estadisticas'].items():
            temporadas.add(temporada)
            for estadistica in stats:
                estadisticas_columnas.add(estadistica)

# Ordenar temporadas y estadísticas
temporadas = sorted(temporadas)
estadisticas_columnas = sorted(estadisticas_columnas)

# Crear las filas con los datos finales
data_final = []

for jugador in datos:
    if not jugador:  # Si jugador es None, continuar con el siguiente
        continue
    
    # Información básica del jugador
    row = {
        'nombre': jugador.get('nombre', ""),
        'club': jugador.get('Club :', ""),
        'posición': jugador.get('Posición :', ""),
        'nacionalidad': jugador.get('Nacionalidad :', ""),
        'edad': jugador.get('Edad (Cumpleaños) :', ""),
        'salario_anual': jugador.get('Salario anual (euros) :', ""),
        'pie': jugador.get('Pie :', ""),
        'altura': jugador.get('Altura :', ""),
        'peso': jugador.get('Peso :', "")
    }
    
    # Añadir estadísticas por temporada
    for temporada in temporadas:
        for estadistica in estadisticas_columnas:
            # Verificar que 'estadisticas' exista y sea un diccionario antes de intentar acceder a valores
            estadisticas = jugador.get('estadisticas') or {}  # Valor predeterminado si es None
            temporada_data = estadisticas.get(temporada, {})  # Obtener datos de la temporada o un diccionario vacío
            valor = temporada_data.get(estadistica, "")  # Valor de la estadística o vacío
            row[f'{estadistica} ({temporada})'] = valor
    
    # Agregar la fila a los datos finales
    data_final.append(row)

# Crear el DataFrame final
df_final = pd.DataFrame(data_final)


# Pasar los dataframes a un archivo excel.
with pd.ExcelWriter(EXCEL_OUT, engine='openpyxl', mode='w') as writer:
    # Guardar la primera hoja (ya existente)
    df_final.to_excel(writer, index=False, sheet_name='Player_Stats')
    
    # Guardar la nueva hoja (con los datos de la lista de diccionarios)
    df.to_excel(writer, index=False, sheet_name='Player_Values')