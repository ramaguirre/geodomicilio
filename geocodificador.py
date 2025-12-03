"""
GeoDomicilio - Sistema de Geocodificación de Negocios

Este módulo proporciona funciones para geocodificar direcciones de negocios
utilizando OpenStreetMap (Nominatim) y Google Maps APIs.

Autor: GeoDomicilio
Fecha: Diciembre 2025
"""

import pandas as pd
import time
from typing import Optional, Dict, Tuple
import requests
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
import googlemaps
from datetime import datetime


def construir_consulta(nombre_negocio: str, ciudad: Optional[str] = None, 
                       pais: Optional[str] = None) -> str:
    """
    Construye una consulta de búsqueda combinando el nombre del negocio,
    ciudad y país cuando están disponibles.
    
    Args:
        nombre_negocio (str): Nombre del negocio a buscar
        ciudad (str, optional): Ciudad donde se encuentra el negocio
        pais (str, optional): País donde se encuentra el negocio
    
    Returns:
        str: Consulta formateada para geocodificación
    
    Ejemplo:
        >>> construir_consulta("Starbucks", "Santiago", "Chile")
        'Starbucks, Santiago, Chile'
    """
    partes = [nombre_negocio]
    
    if ciudad and pd.notna(ciudad) and str(ciudad).strip():
        partes.append(str(ciudad).strip())
    
    if pais and pd.notna(pais) and str(pais).strip():
        partes.append(str(pais).strip())
    
    return ", ".join(partes)


def geocodificar_con_osm(df: pd.DataFrame, 
                         columna_nombre: str = 'nombre_negocio',
                         columna_ciudad: str = 'ciudad',
                         columna_pais: str = 'pais',
                         delay: float = 1.0,
                         user_agent: str = 'geodomicilio_app') -> pd.DataFrame:
    """
    Geocodifica direcciones usando OpenStreetMap (Nominatim).
    Es gratuito pero tiene límite de 1 solicitud por segundo.
    
    Args:
        df (pd.DataFrame): DataFrame con los datos de negocios
        columna_nombre (str): Nombre de la columna con el nombre del negocio
        columna_ciudad (str): Nombre de la columna con la ciudad (opcional)
        columna_pais (str): Nombre de la columna con el país (opcional)
        delay (float): Tiempo de espera entre solicitudes en segundos (mínimo 1.0)
        user_agent (str): Identificador de la aplicación para Nominatim
    
    Returns:
        pd.DataFrame: DataFrame original con columnas adicionales:
                     - direccion_completa: Dirección completa encontrada
                     - latitud: Latitud de la ubicación
                     - longitud: Longitud de la ubicación
                     - estado_geocodificacion: 'exitoso' o 'fallido'
                     - mensaje_error: Mensaje de error si falló
    
    Ejemplo:
        >>> df = pd.DataFrame({
        ...     'nombre_negocio': ['Starbucks'],
        ...     'ciudad': ['Santiago'],
        ...     'pais': ['Chile']
        ... })
        >>> resultado = geocodificar_con_osm(df)
    """
    # Inicializar el geocodificador
    geolocator = Nominatim(user_agent=user_agent)
    
    # Crear columnas para resultados
    df = df.copy()
    df['direccion_completa'] = None
    df['latitud'] = None
    df['longitud'] = None
    df['estado_geocodificacion'] = None
    df['mensaje_error'] = None
    
    # Asegurar que el delay sea al menos 1 segundo (política de Nominatim)
    delay = max(delay, 1.0)
    
    print(f"Iniciando geocodificación con OpenStreetMap...")
    print(f"Total de registros: {len(df)}")
    print(f"Delay entre solicitudes: {delay} segundos\n")
    
    for idx, row in df.iterrows():
        try:
            # Construir la consulta
            ciudad = row.get(columna_ciudad) if columna_ciudad in df.columns else None
            pais = row.get(columna_pais) if columna_pais in df.columns else None
            consulta = construir_consulta(row[columna_nombre], ciudad, pais)
            
            print(f"[{idx + 1}/{len(df)}] Buscando: {consulta}")
            
            # Realizar la geocodificación
            ubicacion = geolocator.geocode(consulta, timeout=10)
            
            if ubicacion:
                df.at[idx, 'direccion_completa'] = ubicacion.address
                df.at[idx, 'latitud'] = ubicacion.latitude
                df.at[idx, 'longitud'] = ubicacion.longitude
                df.at[idx, 'estado_geocodificacion'] = 'exitoso'
                print(f"  ✓ Encontrado: {ubicacion.address[:100]}...")
            else:
                df.at[idx, 'estado_geocodificacion'] = 'fallido'
                df.at[idx, 'mensaje_error'] = 'No se encontraron resultados'
                print(f"  ✗ No se encontraron resultados")
            
            # Respetar el límite de velocidad de Nominatim
            if idx < len(df) - 1:  # No esperar después del último
                time.sleep(delay)
                
        except GeocoderTimedOut:
            df.at[idx, 'estado_geocodificacion'] = 'fallido'
            df.at[idx, 'mensaje_error'] = 'Tiempo de espera agotado'
            print(f"  ✗ Tiempo de espera agotado")
            time.sleep(delay)
            
        except GeocoderServiceError as e:
            df.at[idx, 'estado_geocodificacion'] = 'fallido'
            df.at[idx, 'mensaje_error'] = f'Error del servicio: {str(e)}'
            print(f"  ✗ Error del servicio: {str(e)}")
            time.sleep(delay)
            
        except Exception as e:
            df.at[idx, 'estado_geocodificacion'] = 'fallido'
            df.at[idx, 'mensaje_error'] = f'Error inesperado: {str(e)}'
            print(f"  ✗ Error inesperado: {str(e)}")
            time.sleep(delay)
    
    # Resumen de resultados
    exitosos = (df['estado_geocodificacion'] == 'exitoso').sum()
    fallidos = (df['estado_geocodificacion'] == 'fallido').sum()
    
    print(f"\n{'='*50}")
    print(f"Geocodificación completada")
    print(f"Exitosos: {exitosos}/{len(df)} ({exitosos/len(df)*100:.1f}%)")
    print(f"Fallidos: {fallidos}/{len(df)} ({fallidos/len(df)*100:.1f}%)")
    print(f"{'='*50}\n")
    
    return df


def geocodificar_con_google(df: pd.DataFrame,
                            api_key: str,
                            columna_nombre: str = 'nombre_negocio',
                            columna_ciudad: str = 'ciudad',
                            columna_pais: str = 'pais',
                            delay: float = 0.1) -> pd.DataFrame:
    """
    Geocodifica direcciones usando Google Maps Geocoding API.
    Requiere una API Key válida. Tiene mayor precisión que OSM pero es de pago
    después del tier gratuito.
    
    Args:
        df (pd.DataFrame): DataFrame con los datos de negocios
        api_key (str): API Key de Google Maps
        columna_nombre (str): Nombre de la columna con el nombre del negocio
        columna_ciudad (str): Nombre de la columna con la ciudad (opcional)
        columna_pais (str): Nombre de la columna con el país (opcional)
        delay (float): Tiempo de espera entre solicitudes en segundos
    
    Returns:
        pd.DataFrame: DataFrame original con columnas adicionales:
                     - direccion_completa: Dirección completa encontrada
                     - direccion_formateada: Dirección formateada por Google
                     - latitud: Latitud de la ubicación
                     - longitud: Longitud de la ubicación
                     - place_id: ID del lugar en Google Maps
                     - tipo_ubicacion: Tipo de ubicación (establishment, etc.)
                     - estado_geocodificacion: 'exitoso' o 'fallido'
                     - mensaje_error: Mensaje de error si falló
    
    Ejemplo:
        >>> df = pd.DataFrame({
        ...     'nombre_negocio': ['Starbucks'],
        ...     'ciudad': ['Santiago'],
        ...     'pais': ['Chile']
        ... })
        >>> resultado = geocodificar_con_google(df, api_key='TU_API_KEY')
    """
    # Inicializar el cliente de Google Maps
    try:
        gmaps = googlemaps.Client(key=api_key)
    except Exception as e:
        raise ValueError(f"Error al inicializar Google Maps: {str(e)}")
    
    # Crear columnas para resultados
    df = df.copy()
    df['direccion_completa'] = None
    df['direccion_formateada'] = None
    df['latitud'] = None
    df['longitud'] = None
    df['place_id'] = None
    df['tipo_ubicacion'] = None
    df['estado_geocodificacion'] = None
    df['mensaje_error'] = None
    
    print(f"Iniciando geocodificación con Google Maps API...")
    print(f"Total de registros: {len(df)}")
    print(f"Delay entre solicitudes: {delay} segundos\n")
    
    for idx, row in df.iterrows():
        try:
            # Construir la consulta
            ciudad = row.get(columna_ciudad) if columna_ciudad in df.columns else None
            pais = row.get(columna_pais) if columna_pais in df.columns else None
            consulta = construir_consulta(row[columna_nombre], ciudad, pais)
            
            print(f"[{idx + 1}/{len(df)}] Buscando: {consulta}")
            
            # Realizar la geocodificación
            resultados = gmaps.geocode(consulta)
            
            if resultados and len(resultados) > 0:
                # Tomar el primer resultado
                resultado = resultados[0]
                
                df.at[idx, 'direccion_completa'] = resultado.get('formatted_address', '')
                df.at[idx, 'direccion_formateada'] = resultado.get('formatted_address', '')
                
                # Extraer coordenadas
                geometria = resultado.get('geometry', {})
                ubicacion = geometria.get('location', {})
                df.at[idx, 'latitud'] = ubicacion.get('lat')
                df.at[idx, 'longitud'] = ubicacion.get('lng')
                
                # Información adicional
                df.at[idx, 'place_id'] = resultado.get('place_id', '')
                tipos = resultado.get('types', [])
                df.at[idx, 'tipo_ubicacion'] = ', '.join(tipos) if tipos else ''
                
                df.at[idx, 'estado_geocodificacion'] = 'exitoso'
                print(f"  ✓ Encontrado: {resultado.get('formatted_address', '')[:100]}...")
            else:
                df.at[idx, 'estado_geocodificacion'] = 'fallido'
                df.at[idx, 'mensaje_error'] = 'No se encontraron resultados'
                print(f"  ✗ No se encontraron resultados")
            
            # Pequeño delay para evitar límites de tasa
            if idx < len(df) - 1:
                time.sleep(delay)
                
        except googlemaps.exceptions.ApiError as e:
            df.at[idx, 'estado_geocodificacion'] = 'fallido'
            df.at[idx, 'mensaje_error'] = f'Error de API: {str(e)}'
            print(f"  ✗ Error de API: {str(e)}")
            time.sleep(delay)
            
        except googlemaps.exceptions.Timeout:
            df.at[idx, 'estado_geocodificacion'] = 'fallido'
            df.at[idx, 'mensaje_error'] = 'Tiempo de espera agotado'
            print(f"  ✗ Tiempo de espera agotado")
            time.sleep(delay)
            
        except Exception as e:
            df.at[idx, 'estado_geocodificacion'] = 'fallido'
            df.at[idx, 'mensaje_error'] = f'Error inesperado: {str(e)}'
            print(f"  ✗ Error inesperado: {str(e)}")
            time.sleep(delay)
    
    # Resumen de resultados
    exitosos = (df['estado_geocodificacion'] == 'exitoso').sum()
    fallidos = (df['estado_geocodificacion'] == 'fallido').sum()
    
    print(f"\n{'='*50}")
    print(f"Geocodificación completada")
    print(f"Exitosos: {exitosos}/{len(df)} ({exitosos/len(df)*100:.1f}%)")
    print(f"Fallidos: {fallidos}/{len(df)} ({fallidos/len(df)*100:.1f}%)")
    print(f"{'='*50}\n")
    
    return df


def comparar_resultados(df_osm: pd.DataFrame, df_google: pd.DataFrame) -> pd.DataFrame:
    """
    Compara los resultados de geocodificación entre OpenStreetMap y Google Maps.
    
    Args:
        df_osm (pd.DataFrame): DataFrame con resultados de OSM
        df_google (pd.DataFrame): DataFrame con resultados de Google Maps
    
    Returns:
        pd.DataFrame: DataFrame con comparación de resultados
    """
    comparacion = pd.DataFrame()
    
    # Validar que ambos DataFrames tengan la misma longitud
    if len(df_osm) != len(df_google):
        raise ValueError("Los DataFrames deben tener la misma cantidad de registros")
    
    # Copiar columnas originales del primer DataFrame
    columnas_originales = [col for col in df_osm.columns 
                          if col not in ['direccion_completa', 'direccion_formateada', 
                                        'latitud', 'longitud', 'estado_geocodificacion', 
                                        'mensaje_error', 'place_id', 'tipo_ubicacion']]
    
    for col in columnas_originales:
        comparacion[col] = df_osm[col]
    
    # Resultados de OSM
    comparacion['osm_direccion'] = df_osm['direccion_completa']
    comparacion['osm_lat'] = df_osm['latitud']
    comparacion['osm_lon'] = df_osm['longitud']
    comparacion['osm_estado'] = df_osm['estado_geocodificacion']
    
    # Resultados de Google
    comparacion['google_direccion'] = df_google['direccion_completa']
    comparacion['google_lat'] = df_google['latitud']
    comparacion['google_lon'] = df_google['longitud']
    comparacion['google_estado'] = df_google['estado_geocodificacion']
    
    # Comparación de estados
    comparacion['ambos_exitosos'] = (
        (comparacion['osm_estado'] == 'exitoso') & 
        (comparacion['google_estado'] == 'exitoso')
    )
    
    return comparacion


if __name__ == "__main__":
    # Ejemplo de uso básico
    print("Módulo de Geocodificación - GeoDomicilio")
    print("=" * 50)
    print("\nEste módulo proporciona funciones para geocodificar negocios.")
    print("\nFunciones disponibles:")
    print("  - geocodificar_con_osm()")
    print("  - geocodificar_con_google()")
    print("  - comparar_resultados()")
    print("\nConsulta el notebook ejemplo_santiago.ipynb para ver ejemplos de uso.")
