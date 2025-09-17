"""
Módulo para gestión de archivos y datos.
"""

import os
import pandas as pd
from datetime import datetime
from typing import Dict, Any

def pedir_datos_usuario() -> Dict[str, Any]:
    """Recolecta datos del usuario con validación mejorada."""
    usuario = {}

    # Nombre
    while True:
        nombre = input("Introduce tu nombre: ").strip()
        if nombre and len(nombre) >= 2:
            usuario["Nombre"] = nombre
            break
        print("Nombre debe tener al menos 2 caracteres")

    if nombre == "test":
        return {"Nombre": "test", "Edad": 27, "Peso": 57, "Altura": 160, "Sexo": "F", "Nivel": "Principiante"}

    # Edad, Peso y Altura con validaciones
    usuario["Edad"] = pedir_numero("Introduce tu edad: ", int, 10, 100)
    usuario["Peso"] = pedir_numero("Introduce tu peso (kg): ", float, 30.0, 300.0)
    usuario["Altura"] = pedir_numero("Introduce tu altura (cm): ", float, 100.0, 250.0)

    # Sexo
    opciones_sexo = {"F": "Femenino", "M": "Masculino", "I": "Indefinido"}
    usuario["Sexo"] = seleccionar_opcion("Selecciona tu sexo:", opciones_sexo)

    # Nivel de experiencia
    niveles = {"1": "Principiante", "2": "Intermedio", "3": "Experto"}
    usuario["Nivel"] = seleccionar_opcion("¿Nivel de experiencia haciendo ejercicio?", niveles)

    # Guardar usuario
    guardar_usuario(usuario)
    return usuario

def pedir_numero(prompt: str, tipo=int, min_val=None, max_val=None):
    """Pide un número con validación de rango."""
    while True:
        try:
            valor = tipo(input(prompt).strip())
            if min_val is not None and valor < min_val:
                print(f"Valor debe ser mayor o igual a {min_val}")
                continue
            if max_val is not None and valor > max_val:
                print(f"Valor debe ser menor o igual a {max_val}")
                continue
            return valor
        except ValueError:
            print(f"Valor inválido. Por favor ingresa un {tipo.__name__}.")

def seleccionar_opcion(prompt: str, opciones: Dict[str, str]) -> str:
    """Función para seleccionar opciones de manera segura."""
    print(prompt)
    for key, value in opciones.items():
        print(f"{key} - {value}")
    
    while True:
        eleccion = input("Selecciona una opción: ").strip().upper()
        if eleccion in opciones:
            return opciones[eleccion]
        else:
            print(f"Opción inválida. Elige entre {', '.join(opciones.keys())}")

def guardar_usuario(usuario: Dict[str, Any]) -> None:
    """Guarda usuario en CSV de forma segura."""
    try:
        usuario["FechaRegistro"] = datetime.now().strftime("%Y-%m-%d")
        file_path = "usuarios.csv"
        df = pd.DataFrame([usuario])
        header = not os.path.exists(file_path)
        df.to_csv(file_path, mode='a', header=header, index=False)
        print(f"Usuario {usuario['Nombre']} guardado correctamente")
    except Exception as e:
        print(f"Error guardando usuario: {e}")

def guardar_resultados(nombre_usuario: str, ejercicio: Dict[str, str], 
                      resultados: Dict[str, Any]) -> None:
    """Guarda los resultados del ejercicio con PROTECCIÓN CONTRA CORRUPCIÓN CSV."""
    try:
        archivo = "resultados.csv"
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # LIMPIAR ERRORES para evitar comas problemáticas
        errores_limpios = []
        if resultados["errores"]:
            for error in resultados["errores"][:10]:  # Solo primeros 10
                # Reemplazar comas y punto y coma por guiones
                error_limpio = str(error).replace(',', '-').replace(';', '-')
                errores_limpios.append(error_limpio)
        
        fila = {
            "Fecha": fecha,
            "Usuario": nombre_usuario,
            "Ejercicio": ejercicio["nombre"],
            "Repeticiones_Totales": resultados["total"],
            "Correctas": resultados["correctas"],
            "Incorrectas": resultados["incorrectas"],
            "Porcentaje_Correctas": round((resultados["correctas"] / max(resultados["total"], 1)) * 100, 2),
            "Errores": ",".join(errores_limpios) if errores_limpios else "Ninguno"  # Usar comas para separar
        }

        df = pd.DataFrame([fila])
        header = not os.path.exists(archivo)
        
        # GUARDAR CON PROTECCIÓN CONTRA COMAS
        df.to_csv(archivo, mode='a', header=header, index=False, 
                 quoting=1,  # Usar comillas en todos los campos
                 escapechar='\\')  # Carácter de escape

        print(f"Resultados guardados para {nombre_usuario}")
        print(f"\n Resultados guardados en {archivo}")

    except Exception as e:
        print(f"Error guardando resultados: {e}")
        print(f" Error guardando resultados: {e}")
