#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dashboard principal con visualizaciones interactivas.
"""

import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
from typing import Optional, List

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.estadisticas import cargar_datos_usuario, calcular_metricas_generales
from utils.visualizaciones import mostrar_dashboard_grafico


def obtener_usuarios_disponibles(archivo_resultados: str = "resultados.csv") -> List[str]:
    try:
        if not os.path.exists(archivo_resultados):
            return []
        
        df = pd.read_csv(archivo_resultados)
        usuarios = df["Usuario"].unique().tolist()
        return sorted(usuarios)
        
    except Exception as e:
        print(f"Error obteniendo usuarios: {e}")
        return []

def mostrar_menu_dashboard() -> str:
    """
    Muestra el menú del dashboard y obtiene la selección del usuario.
    
    Returns:
        str: Opción seleccionada
    """
    print("\n" + "="*50)
    print("POSESPRO DASHBOARD")
    print("="*50)
    print("1. Ver dashboard gráfico")
    print("2. Ver estadísticas en consola")
    print("3. Volver al menú principal")
    print("-"*50)
    
    while True:
        try:
            opcion = input("Selecciona una opción (1-3): ").strip()
            if opcion in ["1", "2", "3"]:
                return opcion
            else:
                print("Opción inválida. Por favor selecciona 1, 2, o 3")
        except KeyboardInterrupt:
            return "3"

def seleccionar_usuario(usuarios_disponibles: List[str]) -> Optional[str]:
    
    if not usuarios_disponibles:
        print("No hay usuarios disponibles.")
        return None
    
    print("\nUsuarios disponibles:")
    for i, usuario in enumerate(usuarios_disponibles, 1):
        print(f"  {i}. {usuario}")
    
    while True:
        try:
            seleccion = input(f"\nSelecciona un usuario (1-{len(usuarios_disponibles)}) o 'q' para cancelar: ").strip()
            
            if seleccion.lower() == 'q':
                return None
            
            indice = int(seleccion) - 1
            if 0 <= indice < len(usuarios_disponibles):
                return usuarios_disponibles[indice]
            else:
                print(f"Selección inválida. Elige entre 1 y {len(usuarios_disponibles)}")
                
        except ValueError:
            print("Entrada inválida. Por favor ingresa un número o 'q' para cancelar.")
        except KeyboardInterrupt:
            return None

def mostrar_estadisticas_detalladas(nombre_usuario: str) -> None:
    """
    Muestra estadísticas detalladas del usuario en consola.
    
    Args:
        nombre_usuario (str): Nombre del usuario
    """
    try:
        df_usuario = cargar_datos_usuario(nombre_usuario)
        
        if df_usuario.empty:
            print(f" No se encontraron datos para {nombre_usuario}")
            return
        
        metricas = calcular_metricas_generales(df_usuario)
        
        print(f"\nESTADÍSTICAS DETALLADAS - {nombre_usuario.upper()}")
        print("="*60)
        
        print(f" Resumen General:")
        print(f"  • Total sesiones: {metricas.get('total_sesiones', 0)}")
        print(f"  • Total repeticiones: {metricas.get('total_repeticiones', 0)}")
        print(f"  • Repeticiones correctas: {metricas.get('total_correctas', 0)}")
        print(f"  • Repeticiones incorrectas: {metricas.get('total_incorrectas', 0)}")
        print(f"  • Porcentaje de éxito global: {metricas.get('porcentaje_global', 0):.1f}%")
        
        from utils.estadisticas import obtener_estadisticas_por_ejercicio
        ejercicios_stats = obtener_estadisticas_por_ejercicio(df_usuario)
        
        if ejercicios_stats:
            print(f"\nPor Ejercicio:")
            for ejercicio, stats in ejercicios_stats.items():
                print(f"  • {ejercicio}:")
                print(f"    - Sesiones: {stats['sesiones']}")
                print(f"    - Total: {int(stats['total'])} reps (promedio: {stats['promedio']:.1f})")
                print(f"    - Correctas: {int(stats['correctas'])}")
                print(f"    - Incorrectas: {int(stats['incorrectas'])}")
                print(f"    - Éxito: {stats['porcentaje']:.1f}%")
        
        print("="*60)
        
    except Exception as e:
        print(f"Error mostrando estadísticas detalladas: {e}")
        print(f" Error mostrando estadísticas: {e}")

def main_dashboard() -> None:
    """
    Función principal del dashboard.
    """
    try:
        try:
            import matplotlib
            matplotlib.use('TkAgg')
        except ImportError:
            print(" Error: matplotlib no está instalado.")
            print("💡 Instala con: pip install matplotlib")
            return
        
        usuarios = obtener_usuarios_disponibles()
        
        if not usuarios:
            print(" No hay datos de usuarios disponibles.")
            print("***Realiza algunos ejercicios primero para generar datos.***")
            return
        
        while True:
            opcion = mostrar_menu_dashboard()
            
            if opcion == "1":
                usuario = seleccionar_usuario(usuarios)
                if usuario:
                    df_usuario = cargar_datos_usuario(usuario)
                    if not df_usuario.empty:
                        mostrar_dashboard_grafico(df_usuario, usuario)
                    else:
                        print(f" No hay datos para {usuario}")
            
            elif opcion == "2":
                usuario = seleccionar_usuario(usuarios)
                if usuario:
                    mostrar_estadisticas_detalladas(usuario)
            
            elif opcion == "3":
                break
            
            if opcion != "3":
                input("\n⏸ **  Presiona Enter para continuar...**")
    
    except KeyboardInterrupt:
        print("\n\n Saliendo del dashboard...")
    except Exception as e:
        print(f"Error en dashboard principal: {e}")
        print(f" Error en dashboard: {e}")

def mostrar_dashboard_rapido(nombre_usuario: str) -> None:
    """
    Muestra el dashboard de forma rápida para un usuario específico.
    
    Args:
        nombre_usuario (str): Nombre del usuario
    """
    try:
        df_usuario = cargar_datos_usuario(nombre_usuario)
        
        if df_usuario.empty:
            print(f" No se encontraron datos para {nombre_usuario}")
            return
        
        mostrar_dashboard_grafico(df_usuario, nombre_usuario)
        
    except Exception as e:
        print(f"Error mostrando dashboard rápido: {e}")
        print(f" Error mostrando dashboard: {e}")

if __name__ == "__main__":
    main_dashboard()
