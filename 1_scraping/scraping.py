from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
import time
import pandas as pd 


def iniciar_web(driver):
    # Función que inicia la web.
    try:
        driver.maximize_window()
        driver.get("https://footystats.org/es/")
    except:
        print("Error al iniciar la web.")


def barra_busqueda(driver):
    # Busca y devuelve la barra de búsqueda.
    try:
        barra_busqueda = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, '//*[@id="searchBar"]/input'))
            )
        return barra_busqueda
    except:
        print("Error al encontrar la barra de búsqueda.")
        return None
    
    
def buscar_liga(driver, barra_busqueda, liga):
    """
    Recibe la barra de búsqueda y el enlace a buscar, limpia la barra en caso de que contenga texto previo y luego introduce los caracteres del enlace 
    uno por uno (ya que si se escribe todo de golpe, el desplegable no aparece). Finalmente, selecciona la opción deseada del desplegable.
    """
    try:
        barra_busqueda.clear()
        for char in liga:
            barra_busqueda.send_keys(char)
            time.sleep(0.4)

        desplegable = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.LINK_TEXT, liga))
                )
        desplegable.click()
        time.sleep(2)
    except:
        print(f"No se ha podidio entrar en {liga}")


def liga_por_liga(driver, ligas):
    """
    Inicializa dos listas vacías que contendrán las estadísticas de los jugadores y sus valores de mercado. Recorre la lista de ligas que se desea
    con un bucle y empieza a buscar liga por liga por todos sus equipos.
    """
    lista_jugadores = []
    lista_valores = []
    for liga in ligas:
        busqueda = barra_busqueda(driver)
        buscar_liga(driver, busqueda, liga)
        time.sleep(2)
        lista_jugadores, lista_valores = equipo_por_equipo(driver, lista_jugadores, lista_valores, liga)
        time.sleep(2)
    return lista_jugadores, lista_valores # Devuelve dos listas de diccionarios con las estadísticas y los valores.

def equipo_por_equipo(driver,  lista_jugadores, lista_valores, liga):
    """
    Recibe las listas vcías de liga_por_liga() y la liga. Esta función navega equipo por equipo a lo largo de cada liga.
    """
    try:
        driver.execute_script("document.body.style.zoom='50%'") # Zoom de 50% para que el div con los equipos aparezca en pantalla.
        time.sleep(2)
        equipos = driver.find_elements(By.XPATH, '//*[@id="leagueContent"]/div[3]/div[3]/div[1]/div[1]/div[1]/table/tbody/tr') # Busca a todos los equipos.
        for i in range(1, len(equipos) + 1): # Se itera con un índice en vez de por cada tr porque al meterse en los jugadores de cada equipo y luego volver a la página de todos los equipos no encontraba el siguiente porque había caducado.
            time.sleep(3)
            try:
                boton_equipo = WebDriverWait(driver, 15).until(EC.element_to_be_clickable((By.XPATH, f'//*[@id="leagueContent"]/div[3]/div[3]/div[1]/div[1]/div[1]/table/tbody/tr[{i}]/td[3]/a'))) # Busca el equipo que toca.
                boton_equipo.click()
                time.sleep(2)
                driver.execute_script("document.body.style.zoom='50%'")
                driver.execute_script("window.scrollBy(0, 200);")  # Zoom y un poco de scroll para que se vean a todos los jugadores.
                time.sleep(2)
                # En algunas ocasiones sale un pequeño anuncio en la parte baja de la pantalla
                try:
                    boton_cerrar = driver.find_element(By.XPATH, '//*[@id="closefECF"]')
                    boton_cerrar.click()
                    print("Se ha podido cerrar el anuncio.")
                except:
                    print("No se ha podido encontrar el anuncio.")

                time.sleep(2)

                lista_jugadores, lista_valores = jugador_por_jugador(driver, lista_jugadores, lista_valores, liga)

                time.sleep(2)
                driver.back()  # Regresar a la página de equipos.
                driver.execute_script("document.body.style.zoom='50%'") # Al volver a la página el zoom se ha ido, se vuelve a poner.
                time.sleep(3)
            except Exception as e:
                print(f"Error al navegar por el equipo: {str(e)}")
                
        return lista_jugadores, lista_valores # Devuelve las listas de los jugadores y sus valores.
    
    except Exception as e:
        print(f"Error general: {str(e)}")
        return lista_jugadores, lista_valores


def jugador_por_jugador(driver, lista_jugadores, lista_valores, liga):
    # Recibe las listas con las estadísticas de los jugadores y la de sus valores, además de la liga. Esta función recorre jugador por jugador de un equipo.
    alineacion = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, '//*[@id="clubContent2"]/div[2]/div/div')))
    driver.execute_script("document.body.style.zoom='50%'")
    driver.execute_script("window.scrollBy(0, 200);") 
    jugadores = alineacion.find_elements(By.XPATH, './div')
    # El div que contiene a los jugadores contiene los links para los jugadores, pero también incluye un texto separatorio por posiciones, por eso se navega sobre el div y si el texto no tiene link se pasa al siguiente.
    for i in range(1, len(jugadores) - 1): # len(jugadores) - 1 porque los dos últimos son siempre el texto entrenador y el entrenador en sí.
        try:
            link_jugador =  WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, f'//*[@id="clubContent2"]/div[2]/div/div/div[{i}]/div/p[1]/a')))
            link_jugador.click()

            time.sleep(1)
            lista_jugadores, lista_valores = estadisticas(driver, lista_jugadores, lista_valores, liga)
            time.sleep(1)
            driver.back()

            time.sleep(1)

        except:
            print("Texto separatorio")
            continue
    return lista_jugadores, lista_valores # Devuelve las listas de los jugadores y sus valores.
    

def estadisticas(driver,  lista_jugadores, lista_valores, liga):
    # Función que saca agrupa las estadísticas de cada funcón y añade cada jugador en las listas.
    try:
        jugador = datos_personales(driver, liga)
        valores = valores_de_mercado(driver)
        jugador = temporada_por_temporada(driver, jugador)
        lista_jugadores.append(jugador)
        lista_valores.append(valores)
        return lista_jugadores, lista_valores

    except:
        driver.back() # En caso de fallar en la recogida de estadísticas vuelve a la página donde estaban los demás jugadores y sigue con el siguiente.
        time.sleep(1)
    
def datos_personales(driver, liga):
    """
    Función que recoge los datos personales de cada jugador como nombre, nacionalidad, posición... y lo almacena en un diccionario.
    """
    jugador: dict = {}
    datos = driver.find_element(By.XPATH, '//*[@id="h2h_content1"]/div/div/div[2]/div[2]')
    nombre = datos.find_element(By.XPATH, './div/h1').text
    jugador['nombre'] = nombre
    jugador['liga'] = liga

    # Los datospersonales vienen dados en 1 div que contiene a otros 3, el primero necesita un tratamiento diferente y los dos últimos el mismo.
    hijos_datos_1 = datos.find_elements(By.XPATH, './div/div[1]/div')
    for hijo in hijos_datos_1:
        clave = hijo.find_element(By.XPATH, './span').text
        valor = hijo.find_element(By.XPATH, './a').text
        jugador[clave] = valor

    hijos_datos_2 = datos.find_elements(By.XPATH, './div/div[2]/div')
    for hijo in hijos_datos_2:
        clave = hijo.find_element(By.XPATH, './span[1]').text
        valor = hijo.find_element(By.XPATH, './span[2]').text
        jugador[clave] = valor

    hijos_datos_3 = datos.find_elements(By.XPATH, './div/div[3]/div')
    for hijo in hijos_datos_3:
        try:
            clave = hijo.find_element(By.XPATH, './span[1]').text
            valor = hijo.find_element(By.XPATH, './span[2]').text
            jugador[clave] = valor
        except:
            clave = hijo.find_element(By.XPATH, './a/span[1]').text
            valor = hijo.find_element(By.XPATH, './a/span[2]').text
            jugador[clave] = valor

    return jugador



def valores_de_mercado(driver):
    # Esta función recoge los valores de mercado de cada jugador.
    # Lista vacía para almacenar los datos.
    jugador: dict = {}
    nombre = driver.find_element(By.XPATH, '//*[@id="h2h_content1"]/div/div/div[2]/div[2]/div/h1').text
    jugador['nombre'] = nombre
    valores_mercado: dict = {}

    try:
        # Buscar los divs que contienen los valores de mercado.
        div_valores = driver.find_elements(By.XPATH, "//*[@id='h2h_content3']/div[2]/div/div[2]/div/div[2]/div")
        # Iterar sobre los divs que contienen el valor de mercado de cada temporada y añadirlos a una lista de diccionarios.
        for hijo in div_valores:
            valor = hijo.find_element(By.XPATH, "./div/p[1]").text
            año = hijo.find_element(By.XPATH, "./div/p[2]").text
            valores_mercado[año] = valor    
        time.sleep(1)
        jugador['valores'] = valores_mercado

        return jugador

    except Exception as e:
        print(f"Error al extraer los valores de mercado: {e}")
        

def temporada_por_temporada(driver, jugador):
    # Función que navega temporada por temporada de un jugador.
    try:
        # Localizar el contenedor de temporadas.
        temporadas_div = driver.find_element(By.XPATH, "//*[@id='content']/div[3]/div/div[1]/div")
        jugador['estadisticas'] = {}
        # Obtener las temporadas.
        botones_temporadas = temporadas_div.find_elements(By.XPATH, "./div/p")
        max_temporadas = min(len(botones_temporadas), 5)  # Limitar a un máximo de 5 temporadas. Hay jugadores que todavía no han jugado 5 temporadas.
        for i in range(max_temporadas):
            boton = botones_temporadas[i]
            boton.click()
            time.sleep(0.5)
            temporada = boton.text
            jugador['estadisticas'][temporada] = estadisticas_temporada(driver) # Almacena las estadisticas de la siguiente forma {"estadisticas" : {"2024/2025" : {} "2023/2024 : {}"}}.

        print(f"Estadística de {jugador['nombre']} recogidas correctamente")
        return jugador

    except Exception as e:
        print(f"Error al procesar temporadas para el jugador {jugador['nombre']}: {e}")

def estadisticas_temporada(driver):
    # Selecciona las estádisticas de una temporada.
    divs_estadisticas = WebDriverWait(driver, 15).until(    EC.visibility_of_all_elements_located((By.XPATH, '//*[@id="h2h_content2"]/section[2]/div[2]/div[2]/div')))
    data = {}
    for div in divs_estadisticas:
        table = div.find_element(By.XPATH, './table/tbody')
        rows = table.find_elements(By.XPATH, "./tr")
        for row in rows:
            columns = row.find_elements(By.XPATH, "./td")
            if columns:  # Si la fila tiene columnas.
                key = columns[0].text.strip().lower().replace(" ", "_")
                total = columns[1].text.strip()  # Segunda columna (Total).
                per_90 = columns[2].text.strip()  # Tercera columna (Por 90 minutos).
                
                # Agregar datos al diccionario con las claves normalizadas.
                data[f"{key}_total"] = total
                data[f"{key}_per_90_min"] = per_90
    
    return data


def main():
    # Lista de las ligas de las que se quiere sacar los datos.
    ligas = ["Bundesliga", "La Liga",  "Serie A", "Premier League", "Ligue 1"]

    # Iniciar el driver.
    driver = webdriver.Chrome()

    # Iniciar la web.
    iniciar_web(driver)

    # Empezar el scraping.
    lista_jugadores, lista_valores = liga_por_liga(driver, ligas)
    
    # Save the scraped data to JSON files in the output/ folder.
    import os
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    try:
        with open(os.path.join(output_dir, 'stats.json'), 'w', encoding='utf-8') as archivo:
            json.dump(lista_jugadores, archivo, ensure_ascii=False, indent=4)
    
        with open(os.path.join(output_dir, 'valores.json'), 'w', encoding='utf-8') as archivo:
            json.dump(lista_valores, archivo, ensure_ascii=False, indent=4)
    except:
        print('Could not write the JSON files.')
    
if __name__ == "__main__":
    main()