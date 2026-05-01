import pandas as pd
import numpy as np
import os

# Paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, 'output')
EXCEL_IN = os.path.join(OUTPUT_DIR, 'jugadores_sin_limpiar.xlsx')
EXCEL_OUT = os.path.join(OUTPUT_DIR, 'jugadores_limpios.xlsx')

df_stats = pd.read_excel(EXCEL_IN, sheet_name='Player_Stats')

# Se eliminan las columnas con más de un 80% nulos.
umbral = 0.8
n_filas = len(df_stats)
columnas_a_eliminar = [col for col in df_stats.columns if df_stats[col].isna().sum() / n_filas > umbral]
df_filtrado = df_stats.drop(columns=columnas_a_eliminar)


# En la página web el nombre venía con un añadido "Estad.", así que se limpia.
df_filtrado['nombre'] = df_filtrado['nombre'].str.replace(' Estad.', '', regex=False)

# Unificar las posiciones de cada jugador: se traduce del inglés al español y las posiciones como "Delantero - Extremo Izquierdo" pasa solo a Delantero.
traduccion_posiciones = {
    'Midfielder': 'Centrocampista',
    'Defender': 'Defensa',
    'Forward': 'Delantero',
    'Goalkeeper': 'Portero'
}
df_filtrado['posición'] = df_filtrado['posición'].str.split(' - ').str[0]
df_filtrado['posición'] = df_filtrado['posición'].replace(traduccion_posiciones)

# La columna edad con el siguiente formato 31 (28/7/1993) se divide en dos columnas: edad con el número de ños de cada jugador y fecha_de_nacimiento con la fecha.
df_filtrado['fecha_de_nacimiento'] = df_filtrado['edad'].apply(lambda x: x.split('(')[1].split(')')[0] if pd.notna(x) else None)
df_filtrado['fecha_de_nacimiento'] = pd.to_datetime(df_filtrado['fecha_de_nacimiento'], format='%d/%m/%Y', errors='coerce')
df_filtrado['fecha_de_nacimiento'] = df_filtrado['fecha_de_nacimiento'].dt.date
df_filtrado['edad'] = df_filtrado['edad'].str.extract(r'(\d+)')
df_filtrado['edad'] = pd.to_numeric(df_filtrado['edad'], errors='coerce')
# Se reordenan las columnas para que edad y fecha_de_nacimiento estén juntas.
columnas = df_filtrado.columns.tolist()
columnas.remove('fecha_de_nacimiento')
columnas.insert(6, 'fecha_de_nacimiento')
df_filtrado = df_filtrado[columnas]

# Se pasa el salario_anual a número sin símbolos como € o ,
df_filtrado['salario_anual'] = df_filtrado['salario_anual'].str.replace('€', '', regex=False)
df_filtrado['salario_anual'] = df_filtrado['salario_anual'].str.replace(',', '', regex=False)
df_filtrado['salario_anual'] = pd.to_numeric(df_filtrado['salario_anual'], errors='coerce')

# Eliminación columas que no se requieren por temporadas
columnas_no_requeridas_2020_21 = ["2_o_más_goles_total (2020/2021)", "3_o_más_goles_total (2020/2021)", "desposeídos_per_90_min (2020/2021)", "desposeídos_total (2020/2021)", "dio_en_el_palo_per_90_min (2020/2021)", "dio_en_el_palo_total (2020/2021)",
                          "duelos_aéreos_aanados_per_90_min (2020/2021)", "duelos_aéreos_aanados_total (2020/2021)", "goles_encajados_per_90_min (2020/2021)", "goles_encajados_total (2020/2021)", "intercepciones_per_90_min (2020/2021)",
                          "intercepciones_total (2020/2021)","partidos_que_fue_sustituido_total (2020/2021)", "partidos_sustituidos_en_total (2020/2021)", "penaltis_regalados_per_90_min (2020/2021)", "penaltis_regalados_total (2020/2021)",
                          "penaltis_ejecutados_per_90_min (2020/2021)","penaltis_ejecutados_total (2020/2021)",	"penaltis_fallados_per_90_min (2020/2021)", "penaltis_fallados_total (2020/2021)", "penaltis_marcados_per_90_min (2020/2021)", "penaltis_marcados_total (2020/2021)",
                          "cruses_con_éxito_per_90_min (2020/2021)", "cruses_con_éxito_total (2020/2021)", "cruses_per_90_min (2020/2021)", "cruses_total (2020/2021)", "remates_rechazados_per_90_min (2020/2021)", "remates_rechazados_total (2020/2021)",
                          "tarjetas_más_de_0,5_per_90_min (2020/2021)", "tarjetas_más_de_0,5_total (2020/2021)", "tasa_de_finalización_de_cruces_total (2020/2021)", "tripletes_total (2020/2021)"]

df_filtrado.drop(columns=columnas_no_requeridas_2020_21, inplace=True)

columnas_no_requeridas_2021_22 = ["2_o_más_goles_total (2021/2022)", "3_o_más_goles_total (2021/2022)","desposeídos_per_90_min (2021/2022)", "desposeídos_total (2021/2022)", "dio_en_el_palo_per_90_min (2021/2022)", "dio_en_el_palo_total (2021/2022)",
                          "duelos_aéreos_aanados_per_90_min (2021/2022)", "duelos_aéreos_aanados_total (2021/2022)", "goles_encajados_per_90_min (2021/2022)", "goles_encajados_total (2021/2022)", "intercepciones_per_90_min (2021/2022)",
                          "intercepciones_total (2021/2022)","partidos_que_fue_sustituido_total (2021/2022)", "partidos_sustituidos_en_total (2021/2022)", "penaltis_regalados_per_90_min (2021/2022)", "penaltis_regalados_total (2021/2022)",
                          "penaltis_ejecutados_per_90_min (2021/2022)","penaltis_ejecutados_total (2021/2022)",	"penaltis_fallados_per_90_min (2021/2022)", "penaltis_fallados_total (2021/2022)", "penaltis_marcados_per_90_min (2021/2022)", "penaltis_marcados_total (2021/2022)",
                          "cruses_con_éxito_per_90_min (2021/2022)", "cruses_con_éxito_total (2021/2022)", "cruses_per_90_min (2021/2022)", "cruses_total (2021/2022)", "remates_rechazados_per_90_min (2021/2022)", "remates_rechazados_total (2021/2022)",
                          "tarjetas_más_de_0,5_per_90_min (2021/2022)", "tarjetas_más_de_0,5_total (2021/2022)", "tasa_de_finalización_de_cruces_total (2021/2022)", "tripletes_total (2021/2022)"]

df_filtrado.drop(columns=columnas_no_requeridas_2021_22, inplace=True)

columnas_no_requeridas_2022_23 = ["2_o_más_goles_total (2022/2023)", "3_o_más_goles_total (2022/2023)", "desposeídos_per_90_min (2022/2023)", "desposeídos_total (2022/2023)", "dio_en_el_palo_per_90_min (2022/2023)", "dio_en_el_palo_total (2022/2023)",
                          "duelos_aéreos_aanados_per_90_min (2022/2023)", "duelos_aéreos_aanados_total (2022/2023)", "goles_encajados_per_90_min (2022/2023)", "goles_encajados_total (2022/2023)", "intercepciones_per_90_min (2022/2023)",
                          "intercepciones_total (2022/2023)","partidos_que_fue_sustituido_total (2022/2023)", "partidos_sustituidos_en_total (2022/2023)", "penaltis_regalados_per_90_min (2022/2023)", "penaltis_regalados_total (2022/2023)",
                          "penaltis_ejecutados_per_90_min (2022/2023)","penaltis_ejecutados_total (2022/2023)",	"penaltis_fallados_per_90_min (2022/2023)", "penaltis_fallados_total (2022/2023)", "penaltis_marcados_per_90_min (2022/2023)", "penaltis_marcados_total (2022/2023)",
                          "cruses_con_éxito_per_90_min (2022/2023)", "cruses_con_éxito_total (2022/2023)", "cruses_per_90_min (2022/2023)", "cruses_total (2022/2023)", "remates_rechazados_per_90_min (2022/2023)", "remates_rechazados_total (2022/2023)",
                          "tarjetas_más_de_0,5_per_90_min (2022/2023)", "tarjetas_más_de_0,5_total (2022/2023)", "tasa_de_finalización_de_cruces_total (2022/2023)", "tripletes_total (2022/2023)", "salario_anual_total (2022/2023)"]

df_filtrado.drop(columns=columnas_no_requeridas_2022_23, inplace=True)

columnas_no_requeridas_2023_24 = ["2_o_más_goles_total (2023/2024)", "3_o_más_goles_total (2023/2024)","desposeídos_per_90_min (2023/2024)", "desposeídos_total (2023/2024)", "dio_en_el_palo_per_90_min (2023/2024)", "dio_en_el_palo_total (2023/2024)",
                          "duelos_aéreos_aanados_per_90_min (2023/2024)", "duelos_aéreos_aanados_total (2023/2024)", "goles_encajados_per_90_min (2023/2024)", "goles_encajados_total (2023/2024)", "intercepciones_per_90_min (2023/2024)",
                          "intercepciones_total (2023/2024)","partidos_que_fue_sustituido_total (2023/2024)", "partidos_sustituidos_en_total (2023/2024)", "penaltis_regalados_per_90_min (2023/2024)", "penaltis_regalados_total (2023/2024)",
                          "penaltis_ejecutados_per_90_min (2023/2024)","penaltis_ejecutados_total (2023/2024)",	"penaltis_fallados_per_90_min (2023/2024)", "penaltis_fallados_total (2023/2024)", "penaltis_marcados_per_90_min (2023/2024)", "penaltis_marcados_total (2023/2024)",
                          "cruses_con_éxito_per_90_min (2023/2024)", "cruses_con_éxito_total (2023/2024)", "cruses_per_90_min (2023/2024)", "cruses_total (2023/2024)", "remates_rechazados_per_90_min (2023/2024)", "remates_rechazados_total (2023/2024)",
                          "tarjetas_más_de_0,5_per_90_min (2023/2024)", "tarjetas_más_de_0,5_total (2023/2024)", "tasa_de_finalización_de_cruces_total (2023/2024)", "tripletes_total (2023/2024)", "salario_anual_total (2023/2024)"]

df_filtrado.drop(columns=columnas_no_requeridas_2023_24, inplace=True)

columnas_no_requeridas_2024_25 = ["2_o_más_goles_total (2024/2025)", "3_o_más_goles_total (2024/2025)","desposeídos_per_90_min (2024/2025)", "desposeídos_total (2024/2025)", "dio_en_el_palo_per_90_min (2024/2025)", "dio_en_el_palo_total (2024/2025)",
                          "duelos_aéreos_aanados_per_90_min (2024/2025)", "duelos_aéreos_aanados_total (2024/2025)", "goles_encajados_per_90_min (2024/2025)", "goles_encajados_total (2024/2025)", "intercepciones_per_90_min (2024/2025)",
                          "intercepciones_total (2024/2025)","partidos_que_fue_sustituido_total (2024/2025)", "partidos_sustituidos_en_total (2024/2025)", "penaltis_regalados_per_90_min (2024/2025)", "penaltis_regalados_total (2024/2025)",
                          "penaltis_ejecutados_per_90_min (2024/2025)","penaltis_ejecutados_total (2024/2025)",	"penaltis_fallados_per_90_min (2024/2025)", "penaltis_fallados_total (2024/2025)", "penaltis_marcados_per_90_min (2024/2025)", "penaltis_marcados_total (2024/2025)",
                          "cruses_con_éxito_per_90_min (2024/2025)", "cruses_con_éxito_total (2024/2025)", "cruses_per_90_min (2024/2025)", "cruses_total (2024/2025)", "remates_rechazados_per_90_min (2024/2025)", "remates_rechazados_total (2024/2025)",
                          "tarjetas_más_de_0,5_per_90_min (2024/2025)", "tarjetas_más_de_0,5_total (2024/2025)", "tasa_de_finalización_de_cruces_total (2024/2025)", "tripletes_total (2024/2025)", "salario_anual_total (2024/2025)",     'regate_total (2020/2021)', 'regate_total (2021/2022)', 'regate_total (2022/2023)', 'regate_total (2023/2024)', 'regate_total (2024/2025)']

df_filtrado.drop(columns=columnas_no_requeridas_2024_25, inplace=True)

# Se tranfroma las estadísticas como 89 minutos por partido solo a 89, y en las que solo hay texto como No registrado se poner un null
estadisticas_con_texto = ['altura', 'peso','minutos_por_asistencia_total (2020/2021)', 'minutos_por_gol_recibido_total (2020/2021)', 'minutos_por_gol_total (2020/2021)',
                        'minutos_per_90_min (2020/2021)', 'minutos_per_90_min (2021/2022)', 'minutos_per_90_min (2022/2023)', 'minutos_per_90_min (2023/2024)', 'minutos_per_90_min (2024/2025)',
                        'minutos_por_asistencia_total (2021/2022)', 'minutos_por_gol_recibido_total (2021/2022)', 'minutos_por_gol_total (2021/2022)',
                        'minutos_por_asistencia_total (2022/2023)', 'minutos_por_gol_recibido_total (2022/2023)', 'minutos_por_gol_total (2022/2023)',
                        'minutos_por_asistencia_total (2023/2024)', 'minutos_por_gol_recibido_total (2023/2024)', 'minutos_por_gol_total (2023/2024)',
                        'minutos_por_asistencia_total (2024/2025)', 'minutos_por_gol_recibido_total (2024/2025)', 'minutos_por_gol_total (2024/2025)',
                        'minutos_por_tarjeta_recibida_total (2020/2021)', 'minutos_por_tarjeta_recibida_total (2021/2022)', 'minutos_por_tarjeta_recibida_total (2022/2023)',
                        'minutos_por_tarjeta_recibida_total (2023/2024)', 'minutos_por_tarjeta_recibida_total (2024/2025)']

for col in estadisticas_con_texto:
    df_filtrado[col] = df_filtrado[col].str.extract(r'(\d+)').astype(float)

# Cambiar el exito de pase que viene en formato "9 / 10" a 0,9
columnas_temporadas = ['pases_con_éxito_total (2020/2021)', 'pases_con_éxito_total (2021/2022)', 'pases_con_éxito_total (2022/2023)', 
                        'pases_con_éxito_total (2023/2024)', 'pases_con_éxito_total (2024/2025)',
                        'remates_a_puerta_total (2020/2021)', 'remates_fuera_total (2020/2021)', 
                        'remates_a_puerta_total (2021/2022)', 'remates_fuera_total (2021/2022)', 
                        'remates_a_puerta_total (2022/2023)', 'remates_fuera_total (2022/2023)', 
                        'remates_a_puerta_total (2023/2024)', 'remates_fuera_total (2023/2024)', 
                        'remates_a_puerta_total (2024/2025)', 'remates_fuera_total (2024/2025)']

def convertir_a_numero(valor):
    if pd.isna(valor):
        return np.nan  # Retorna NaN si el valor es NaN
    try:
        x, y = map(int, valor.split('/'))  # Separa 'X' y 'Y' y convierte a enteros
        if y == 0:
            return np.nan  # Si Y es 0, retorna NaN (maneja el caso '0/0')
        return x / y  # Retorna el cociente X/Y
    except ValueError:
        return np.nan
for col in columnas_temporadas:
    # Limpiar los saltos de línea y los espacios extra
    df_filtrado[col] = df_filtrado[col].str.replace(r'\n', '', regex=True).str.replace(r'\s+', '', regex=True)
    
    df_filtrado[col] = df_filtrado[col].apply(convertir_a_numero)




# Cambiar formato de 25% a 0.25
columnas_porcentajes = [
    'porterías_a_0_per_90_min (2020/2021)', 'porterías_a_0_total (2020/2021)', 'precisión_de_tiro_total (2020/2021)', 
    'ratio_de_conversión_de_penaltis_per_90_min (2020/2021)', 'ratio_de_conversión_de_penaltis_total (2020/2021)', 
    'tasa_de_conversión_de_tiros_total (2020/2021)', 'tasa_de_finalización_de_pases_total (2020/2021)', 
    'tasa_de_éxito_en_el_regate_total (2020/2021)',

    'porterías_a_0_per_90_min (2021/2022)', 'porterías_a_0_total (2021/2022)', 'precisión_de_tiro_total (2021/2022)', 
    'ratio_de_conversión_de_penaltis_per_90_min (2021/2022)', 'ratio_de_conversión_de_penaltis_total (2021/2022)', 
    'tasa_de_conversión_de_tiros_total (2021/2022)', 'tasa_de_finalización_de_pases_total (2021/2022)', 
    'tasa_de_éxito_en_el_regate_total (2021/2022)',

    'porterías_a_0_per_90_min (2022/2023)', 'porterías_a_0_total (2022/2023)', 'precisión_de_tiro_total (2022/2023)', 
    'ratio_de_conversión_de_penaltis_per_90_min (2022/2023)', 'ratio_de_conversión_de_penaltis_total (2022/2023)', 
    'tasa_de_conversión_de_tiros_total (2022/2023)', 'tasa_de_finalización_de_pases_total (2022/2023)', 
    'tasa_de_éxito_en_el_regate_total (2022/2023)',

    'porterías_a_0_per_90_min (2023/2024)', 'porterías_a_0_total (2023/2024)', 'precisión_de_tiro_total (2023/2024)', 
    'ratio_de_conversión_de_penaltis_per_90_min (2023/2024)', 'ratio_de_conversión_de_penaltis_total (2023/2024)', 
    'tasa_de_conversión_de_tiros_total (2023/2024)', 'tasa_de_finalización_de_pases_total (2023/2024)', 
    'tasa_de_éxito_en_el_regate_total (2023/2024)',

    'porterías_a_0_per_90_min (2024/2025)', 'porterías_a_0_total (2024/2025)', 'precisión_de_tiro_total (2024/2025)', 
    'ratio_de_conversión_de_penaltis_per_90_min (2024/2025)', 'ratio_de_conversión_de_penaltis_total (2024/2025)', 
    'tasa_de_conversión_de_tiros_total (2024/2025)', 'tasa_de_finalización_de_pases_total (2024/2025)', 
    'tasa_de_éxito_en_el_regate_total (2024/2025)'
]


for col in columnas_porcentajes:
    # Reemplazar 'No Pens' por NaN
    df_filtrado[col] = df_filtrado[col].replace('No Pens', np.nan)
    
    # Convertir la columna a tipo string para poder usar .str
    df_filtrado[col] = df_filtrado[col].astype(str)
    
    # Eliminar el símbolo '%' si existe
    df_filtrado[col] = df_filtrado[col].str.replace('%', '', regex=False)
    
    # Convertir la columna a numérico (en formato decimal, dividiendo por 100)
    df_filtrado[col] = pd.to_numeric(df_filtrado[col], errors='coerce') / 100


# Renombrar las columnas específicas para que el per_90_min pase a ser en_carrera y el _total a _esta_temporada.
df_filtrado = df_filtrado.rename(columns={
    'ratio_de_conversión_de_penaltis_per_90_min (2020/2021)': 'ratio_de_conversión_de_penaltis_en_carrera (2020/2021)', 
    'ratio_de_conversión_de_penaltis_total (2020/2021)': 'ratio_de_conversión_de_penaltis_esta_temporada (2020/2021)',
    
    'ratio_de_conversión_de_penaltis_per_90_min (2021/2022)': 'ratio_de_conversión_de_penaltis_en_carrera (2021/2022)', 
    'ratio_de_conversión_de_penaltis_total (2021/2022)': 'ratio_de_conversión_de_penaltis_esta_temporada (2021/2022)',

    'ratio_de_conversión_de_penaltis_per_90_min (2022/2023)': 'ratio_de_conversión_de_penaltis_en_carrera (2022/2023)', 
    'ratio_de_conversión_de_penaltis_total (2022/2023)': 'ratio_de_conversión_de_penaltis_esta_temporada (2022/2023)',

    'ratio_de_conversión_de_penaltis_per_90_min (2023/2024)': 'ratio_de_conversión_de_penaltis_en_carrera (2023/2024)', 
    'ratio_de_conversión_de_penaltis_total (2023/2024)': 'ratio_de_conversión_de_penaltis_esta_temporada (2023/2024)',

    'ratio_de_conversión_de_penaltis_per_90_min (2024/2025)': 'ratio_de_conversión_de_penaltis_en_carrera (2024/2025)', 
    'ratio_de_conversión_de_penaltis_total (2024/2025)': 'ratio_de_conversión_de_penaltis_esta_temporada (2024/2025)'
})

# Quitar duplicados
df_filtrado = df_filtrado.drop_duplicates(subset='nombre', keep='last')

with pd.ExcelWriter(EXCEL_OUT, mode='w', engine='openpyxl') as writer:
    df_filtrado.to_excel(writer, index=False, sheet_name='Player_Stats')
