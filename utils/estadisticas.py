#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Utilidades para el procesamiento de estadísticas de PosesPro.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from collections import Counter

def cargar_datos_usuario(nombre_usuario: str, archivo_resultados: str = "resultados.csv") -> pd.DataFrame:
    """
    Carga los datos de un usuario específico desde el archivo de resultados.
    
    Args:
        nombre_usuario (str): Nombre del usuario
        archivo_resultados (str): Ruta al archivo de resultados
        
    Returns:
        pd.DataFrame: DataFrame con los datos del usuario
    """
    try:
        if not pd.io.common.file_exists(archivo_resultados):
            print(f"Archivo {archivo_resultados} no encontrado")
            return pd.DataFrame()
        
        df = pd.read_csv(archivo_resultados)
        df_usuario = df[df["Usuario"] == nombre_usuario].copy()
        
        if df_usuario.empty:
            print(f"No se encontraron datos para {nombre_usuario}")
            return pd.DataFrame()
        
        df_usuario["Fecha"] = pd.to_datetime(df_usuario["Fecha"])
        df_usuario = df_usuario.sort_values("Fecha")
        
        return df_usuario
        
    except Exception as e:
        print(f"Error cargando datos del usuario {nombre_usuario}: {e}")
        return pd.DataFrame()

def calcular_metricas_generales(df_usuario: pd.DataFrame) -> dict:
    """
    Calcula métricas generales del usuario.
    
    Args:
        df_usuario (pd.DataFrame): DataFrame con datos del usuario
        
    Returns:
        dict: Diccionario con las métricas calculadas
    """
    if df_usuario.empty:
        return {}
    
    total_sesiones = len(df_usuario)
    total_repeticiones = df_usuario["Repeticiones_Totales"].sum()
    total_correctas = df_usuario["Correctas"].sum()
    total_incorrectas = df_usuario["Incorrectas"].sum()
    
    porcentaje_global = (total_correctas / max(total_repeticiones, 1)) * 100
    
    tendencia = "estable"
    if len(df_usuario) >= 3:
        ultimas_5 = df_usuario.tail(5)
        if len(ultimas_5) >= 3:
            porcentajes = []
            for _, row in ultimas_5.iterrows():
                if row["Repeticiones_Totales"] > 0:
                    pct = (row["Correctas"] / row["Repeticiones_Totales"]) * 100
                    porcentajes.append(pct)
            
            if len(porcentajes) >= 3:
                inicio = np.mean(porcentajes[:2])
                final = np.mean(porcentajes[-2:])
                diferencia = final - inicio
                
                if diferencia > 5:
                    tendencia = "mejorando"
                elif diferencia < -5:
                    tendencia = "empeorando"
    
    return {
        "total_sesiones": total_sesiones,
        "total_repeticiones": total_repeticiones,
        "total_correctas": total_correctas,
        "total_incorrectas": total_incorrectas,
        "porcentaje_global": porcentaje_global,
        "tendencia": tendencia
    }

def obtener_estadisticas_por_ejercicio(df_usuario: pd.DataFrame) -> dict:
    """
    Obtiene estadísticas agrupadas por ejercicio.
    
    Args:
        df_usuario (pd.DataFrame): DataFrame con datos del usuario
        
    Returns:
        dict: Diccionario con estadísticas por ejercicio
    """
    if df_usuario.empty:
        return {}
    
    ejercicios_stats = {}
    
    for ejercicio in df_usuario["Ejercicio"].unique():
        df_ej = df_usuario[df_usuario["Ejercicio"] == ejercicio]
        
        total_ej = df_ej["Repeticiones_Totales"].sum()
        promedio_ej = df_ej["Repeticiones_Totales"].mean()
        correctas_ej = df_ej["Correctas"].sum()
        sesiones_ej = len(df_ej)
        porcentaje_ej = (correctas_ej / max(total_ej, 1)) * 100
        
        ejercicios_stats[ejercicio] = {
            'total': total_ej,
            'promedio': promedio_ej,
            'correctas': correctas_ej,
            'incorrectas': total_ej - correctas_ej,
            'sesiones': sesiones_ej,
            'porcentaje': porcentaje_ej
        }
    
    return ejercicios_stats

def procesar_errores_frecuentes(df_usuario: pd.DataFrame) -> list:
    """
    Procesa y organiza los errores por frecuencia.
    
    Args:
        df_usuario (pd.DataFrame): DataFrame con datos del usuario
        
    Returns:
        list: Lista de tuplas (error, frecuencia) ordenada por frecuencia
    """
    if df_usuario.empty:
        return []
    
    todos_errores = []
    errores_texto = df_usuario["Errores"].dropna()
    errores_texto = errores_texto[errores_texto != "Ninguno"]
    
    for errores_sesion in errores_texto:
        if isinstance(errores_sesion, str) and errores_sesion != "Ninguno":
            if "," in errores_sesion:
                errores = [e.strip() for e in errores_sesion.split(",") if e.strip()]
            else:
                errores = [errores_sesion.strip()]
            
            todos_errores.extend(errores)
    
    conteo = Counter(todos_errores)
    
    return conteo.most_common()

def obtener_datos_temporales(df_usuario: pd.DataFrame) -> pd.DataFrame:
    """
    Prepara los datos para análisis temporal.
    
    Args:
        df_usuario (pd.DataFrame): DataFrame con datos del usuario
        
    Returns:
        pd.DataFrame: DataFrame con datos temporales procesados
    """
    if df_usuario.empty:
        return pd.DataFrame()
    
    df_temp = df_usuario.copy()
    df_temp["Fecha"] = pd.to_datetime(df_temp["Fecha"])
    df_temp = df_temp.sort_values("Fecha")
    
    df_temp["Porcentaje_Sesion"] = (df_temp["Correctas"] / df_temp["Repeticiones_Totales"]) * 100
    
    df_temp["Semana"] = df_temp["Fecha"].dt.isocalendar().week
    df_temp["Año"] = df_temp["Fecha"].dt.year
    df_temp["Semana_Completa"] = df_temp["Año"].astype(str) + "-W" + df_temp["Semana"].astype(str).str.zfill(2)
    
    return df_temp
