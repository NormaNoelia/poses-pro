#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo para lógica de ejercicios específicos.
"""

import os
import cv2
import numpy as np
from collections import deque
from typing import List, Dict, Tuple, Optional
from IPython.display import Video, display

from .pose_detection import validate_keypoints, safe_angle_calculation, detect_pose, ModelConfig

# Configuración de ejercicios
class ExerciseThresholds:
    SQUAT_KNEE_FLEXED = 100
    SQUAT_BACK_MIN = 60
    SQUAT_KNEE_FORWARD_MAX = 120
    SQUAT_KNEE_UP = 130
    SQUAT_KNEE_SYMMETRY = 60
    
    PUSHUP_ELBOW_FLEXED = 90
    PUSHUP_ELBOW_UP = 150
    PUSHUP_BODY_STRAIGHT = 30
    
    PUSHUP_INCLINED_ELBOW_FLEXED = 70
    PUSHUP_INCLINED_ELBOW_UP = 160
    PUSHUP_INCLINED_BODY_ANGLE_MIN = 120
    PUSHUP_INCLINED_BODY_ANGLE_MAX = 160
    
    PUSHUP_KNEE_STRAIGHT_MIN = 160
    PUSHUP_BODY_STRAIGHT_MIN = 160
    
    DEADLIFT_BACK_FLEXED = 120
    DEADLIFT_BACK_MIN = 70
    DEADLIFT_BACK_UP = 140
    DEADLIFT_KNEE_ALIGNMENT = 50
    DEADLIFT_JOROBA_MIN = 140

# Lista de ejercicios disponibles
EJERCICIOS = [
    {
        "nombre": "Sentadilla (Squat)",
        "archivo": "media/squat.gif",
        "descripcion": (
            "Coloca los pies a la altura de los hombros, "
            "baja flexionando las rodillas y caderas manteniendo "
            "la espalda recta, y luego regresa a la posición inicial."
        )
    },
    {
        "nombre": "Flexiones (Push-up)",
        "archivo": "media/pushup.gif",
        "descripcion": (
            "Apoya las manos en el suelo al ancho de hombros, "
            "mantén el cuerpo recto y baja flexionando los codos "
            "hasta que el pecho quede cerca del suelo. "
            "Empuja hacia arriba para volver a la posición inicial."
        )
    },
    {
        "nombre": "Peso muerto (Deadlift)",
        "archivo": "media/deadlift.gif",
        "descripcion": (
            "Coloca los pies al ancho de cadera, la barra frente a las espinillas. "
            "Flexiona caderas y rodillas para sujetar la barra manteniendo la espalda recta. "
            "Eleva la barra hasta ponerte de pie y luego baja de manera controlada al suelo."
        )
    },
]

def seleccionar_ejercicio() -> Dict[str, str]:
    """Selecciona ejercicio con manejo seguro de archivos multimedia."""
    print("Ejercicios disponibles:\n")

    for idx, ejercicio in enumerate(EJERCICIOS):
        print(f"{idx + 1}. {ejercicio['nombre']}\n   {ejercicio['descripcion']}")
        if ejercicio["archivo"] and os.path.exists(ejercicio["archivo"]):
            try:
                display(Video(ejercicio["archivo"], width=480, embed=True))
            except Exception as e:
                print(f"No se pudo mostrar el archivo: {ejercicio['archivo']} - {e}")
        print("-" * 70)

    while True:
        try:
            seleccion_idx = int(input(f"Introduce el número del ejercicio (1-{len(EJERCICIOS)}): ")) - 1
            if 0 <= seleccion_idx < len(EJERCICIOS):
                return EJERCICIOS[seleccion_idx]
            else:
                print("Número de ejercicio inválido.")
        except ValueError:
            print("Entrada inválida. Por favor introduce un número.")

def contar_repeticion(estado_anterior: str, estado_actual: str, paso_abajo: bool, 
                     correctas: int, incorrectas: int, mensajes: List[str],
                     transicion_down: str, transicion_up: str, 
                     errores_repeticion: List[str] = None) -> Tuple[str, bool, int, int]:
    """Lógica base para contar repeticiones de forma consistente."""
    if errores_repeticion is None:
        errores_repeticion = []

    if estado_anterior == transicion_up and estado_actual == transicion_down:
        paso_abajo = True
        errores_repeticion.clear()
        print(f"Iniciando repetición: {transicion_up} → {transicion_down}")
    
    elif estado_anterior == transicion_down and estado_actual == transicion_up and paso_abajo:
        print(f"Completando repetición: mensajes={mensajes}, errores_repeticion={errores_repeticion}")
        
        errores_durante_repeticion = [e for e in errores_repeticion if e not in mensajes]
        todos_los_errores = mensajes + errores_durante_repeticion
        
        if todos_los_errores:
            incorrectas += 1
            errores_unicos = list(set(todos_los_errores))
            print(f"Repetición {incorrectas}: INCORRECTA - {errores_unicos[0] if errores_unicos else 'Error técnico'}")
        else:
            correctas += 1
            print(f"Repetición {correctas}: CORRECTA!")
        
        paso_abajo = False
        errores_repeticion.clear()
        print(f"Después del conteo: Correctas={correctas}, Incorrectas={incorrectas}")
    
    if mensajes:
        errores_repeticion.extend(mensajes)
    
    return estado_actual, paso_abajo, correctas, incorrectas

def contar_repeticion_sentadilla(estado_anterior: str, estado_actual: str, paso_abajo: bool, 
                                correctas: int, incorrectas: int, mensajes: List[str],
                                errores_repeticion: List[str] = None) -> Tuple[str, bool, int, int]:
    """Lógica SIMPLIFICADA para contar repeticiones de sentadillas."""
    if errores_repeticion is None:
        errores_repeticion = []
    
    if estado_anterior == "arriba" and estado_actual == "abajo":
        paso_abajo = True
        errores_repeticion.clear()
        print(f"Iniciando sentadilla: ARRIBA → ABAJO")
    
    elif estado_anterior == "abajo" and estado_actual == "arriba" and paso_abajo:
        errores_totales = list(set(errores_repeticion + mensajes))
        
        print(f"Evaluando repetición:")
        print(f"   - Errores acumulados: {errores_repeticion}")
        print(f"   - Errores actuales: {mensajes}")
        print(f"   - Total errores: {errores_totales}")
        
        if errores_totales:
            incorrectas += 1
            print(f"Repetición {incorrectas}: INCORRECTA - {errores_totales[0]}")
        else:
            correctas += 1
            print(f"Repetición {correctas}: CORRECTA!")
        
        paso_abajo = False
        errores_repeticion.clear()
        print(f"Total: {correctas} correctas, {incorrectas} incorrectas")
    
    return estado_actual, paso_abajo, correctas, incorrectas

def logica_sentadilla(kp: np.ndarray, estado_anterior: str, paso_abajo: bool, 
                     correctas: int, incorrectas: int, errores_repeticion: List[str]) -> Tuple[str, bool, int, int, List[str]]:
    
    mensajes = []
    
    required_kp = [5, 11, 13, 15]
    if not validate_keypoints(kp, required_kp):
        return estado_anterior, paso_abajo, correctas, incorrectas, ["Keypoints insuficientes"]
    
    hombro = kp[5]
    cadera = kp[11]
    rodilla = kp[13]
    tobillo = kp[15]

    ang_rodilla = safe_angle_calculation(cadera, rodilla, tobillo)
    ang_espalda = safe_angle_calculation(hombro, cadera, rodilla)

    if ang_rodilla < ExerciseThresholds.SQUAT_KNEE_FLEXED:  # < 90° = abajo
        estado_actual = "abajo"
    elif ang_rodilla > ExerciseThresholds.SQUAT_KNEE_UP:  # > 150° = arriba
        estado_actual = "arriba"
    else:
        estado_actual = estado_anterior

    if estado_actual == "abajo":
        print(f"   Ángulos en posición ABAJO: Rodilla={ang_rodilla:.1f}°, Espalda={ang_espalda:.1f}°, Paso abajo={paso_abajo}")
        if ang_espalda < ExerciseThresholds.SQUAT_BACK_MIN:
            mensajes.append("Espalda muy inclinada")
            print(f"   ERROR: Espalda muy inclinada (ángulo: {ang_espalda:.1f}°)")
        
        desplazamiento_rodilla = abs(rodilla[0] - tobillo[0])
        if desplazamiento_rodilla > ExerciseThresholds.SQUAT_KNEE_FORWARD_MAX:
            mensajes.append("Rodilla adelantada")
            print(f"   ERROR: Rodilla adelantada (desplazamiento: {desplazamiento_rodilla:.1f}px)")
        
        if paso_abajo and  ang_rodilla > ExerciseThresholds.SQUAT_KNEE_FLEXED + 35:
            mensajes.append("Sentadilla no profunda")
            print(f"   ERROR: Sentadilla no profunda (ángulo: {ang_rodilla:.1f}°)")
        
        try:
            if len(kp) > 16:
                rodilla_der = kp[14]
                diferencia_rodillas = abs(rodilla[1] - rodilla_der[1])
                if diferencia_rodillas > ExerciseThresholds.SQUAT_KNEE_SYMMETRY:
                    mensajes.append("Rodillas desniveladas")
                    print(f"   ERROR: Rodillas desniveladas (diferencia: {diferencia_rodillas:.1f}px)")
        except:
            pass
        
        if ang_rodilla > ExerciseThresholds.SQUAT_KNEE_UP:
            mensajes.append("Sentadilla muy superficial")
            print(f"   ERROR: Sentadilla muy superficial (ángulo: {ang_rodilla:.1f}°)")

    if mensajes and paso_abajo:
        errores_repeticion.extend([error for error in mensajes if error not in errores_repeticion])
        print(f"   Acumulando errores: {mensajes} -> Total acumulados: {errores_repeticion}")
    
    estado_actual, paso_abajo, correctas, incorrectas = contar_repeticion_sentadilla(
        estado_anterior, estado_actual, paso_abajo, correctas, incorrectas, 
        mensajes, errores_repeticion
    )
    
    if estado_anterior != estado_actual:
        print(f"Estado: {estado_anterior} → {estado_actual} | Ángulo: {ang_rodilla:.1f}° | En repetición: {paso_abajo}")
        if mensajes:
            print(f"   Errores: {', '.join(mensajes)}")

    return estado_actual, paso_abajo, correctas, incorrectas, mensajes

def logica_flexion(kp: np.ndarray, estado_anterior: str, paso_abajo: bool,
                  correctas: int, incorrectas: int) -> Tuple[str, bool, int, int, List[str], str]:
    """Lógica MEJORADA para flexiones con detección automática de flexiones inclinadas."""
    mensajes = []
    
    required_kp = [5, 7, 9, 11, 13, 15]
    if not validate_keypoints(kp, required_kp):
        return estado_anterior, paso_abajo, correctas, incorrectas, ["Keypoints insuficientes"], "NORMAL"

    hombro = kp[5]
    codo = kp[7]
    muneca = kp[9]
    cadera = kp[11]
    rodilla = kp[13]
    tobillo = kp[15]

    ang_codo = safe_angle_calculation(hombro, codo, muneca)
    
    # Validar que el ángulo esté en rango razonable
    if ang_codo < 0 or ang_codo > 180:
        return estado_anterior, paso_abajo, correctas, incorrectas, ["Ángulo de codo inválido"], "NORMAL"

    ang_cuerpo = safe_angle_calculation(hombro, cadera, tobillo)
    es_flexion_inclinada = (ExerciseThresholds.PUSHUP_INCLINED_BODY_ANGLE_MIN <= ang_cuerpo <= ExerciseThresholds.PUSHUP_INCLINED_BODY_ANGLE_MAX)
    
    if es_flexion_inclinada:
        umbral_abajo = ExerciseThresholds.PUSHUP_INCLINED_ELBOW_FLEXED
        umbral_arriba = ExerciseThresholds.PUSHUP_INCLINED_ELBOW_UP
        tipo_flexion = "INCLINADA"
    else:
        umbral_abajo = ExerciseThresholds.PUSHUP_ELBOW_FLEXED
        umbral_arriba = ExerciseThresholds.PUSHUP_ELBOW_UP
        tipo_flexion = "NORMAL"

    if ang_codo < umbral_abajo:
        estado_actual = "abajo"
    elif ang_codo > umbral_arriba:
        estado_actual = "arriba"
    else:
        estado_actual = estado_anterior

    if estado_actual == "abajo":
        print(f"   Ángulos en posición ABAJO: Codo={ang_codo:.1f}°, Cuerpo={ang_cuerpo:.1f}°, Paso abajo={paso_abajo}")
        
        ang_rodilla = safe_angle_calculation(cadera, rodilla, tobillo)
        if ang_rodilla < ExerciseThresholds.PUSHUP_KNEE_STRAIGHT_MIN:
            mensajes.append("Rodillas dobladas")
            print(f"   ERROR: Rodillas dobladas (ángulo: {ang_rodilla:.1f}°)")
        
        if es_flexion_inclinada:
            if not (ExerciseThresholds.PUSHUP_INCLINED_BODY_ANGLE_MIN <= ang_cuerpo <= ExerciseThresholds.PUSHUP_INCLINED_BODY_ANGLE_MAX):
                mensajes.append("Cuerpo no alineado")
                print(f"   ERROR: Cuerpo no alineado (ángulo: {ang_cuerpo:.1f}°)")
        else:
            if ang_cuerpo < ExerciseThresholds.PUSHUP_BODY_STRAIGHT_MIN:
                mensajes.append("Cuerpo no recto")
                print(f"   ERROR: Cuerpo no recto (ángulo: {ang_cuerpo:.1f}°)")

    print(f"Flexión {tipo_flexion} - Ángulo codo: {ang_codo:.1f}° | Ángulo cuerpo: {ang_cuerpo:.1f}° | Estado: {estado_anterior} → {estado_actual} | Paso abajo: {paso_abajo}")
    print(f"   Umbrales: Abajo < {umbral_abajo}°, Arriba > {umbral_arriba}°")

    estado_actual, paso_abajo, correctas, incorrectas = contar_repeticion(
        estado_anterior, estado_actual, paso_abajo, correctas, incorrectas,
        mensajes, "arriba", "abajo"
    )

    return estado_actual, paso_abajo, correctas, incorrectas, mensajes, tipo_flexion

def logica_peso_muerto(kp: np.ndarray, estado_anterior: str, paso_abajo: bool,
                      correctas: int, incorrectas: int, errores_repeticion: List[str]) -> Tuple[str, bool, int, int, List[str]]:
    """Lógica para peso muerto con detección de subida y bajada completa."""
    mensajes = []
    
    required_kp = [0, 5, 11, 13, 15]
    if not validate_keypoints(kp, required_kp):
        return estado_anterior, paso_abajo, correctas, incorrectas, ["Keypoints insuficientes"]
    
    nariz = kp[0]
    hombro = kp[5]
    cadera = kp[11]
    rodilla = kp[13]
    tobillo = kp[15]

    ang_espalda = safe_angle_calculation(hombro, cadera, tobillo)
    ang_rodilla = safe_angle_calculation(cadera, rodilla, tobillo)
    
    ang_joroba = safe_angle_calculation(nariz, hombro, cadera)

    if ang_espalda < ExerciseThresholds.DEADLIFT_BACK_FLEXED:
        estado_actual = "abajo"
    elif ang_espalda > ExerciseThresholds.DEADLIFT_BACK_UP:
        estado_actual = "arriba"
    else:
        estado_actual = estado_anterior

    if estado_actual == "abajo":
        print(f"   Ángulos en posición ABAJO: Espalda={ang_espalda:.1f}°, Joroba={ang_joroba:.1f}°, Rodilla={ang_rodilla:.1f}°, Paso abajo={paso_abajo}")
        
        if ang_espalda < ExerciseThresholds.DEADLIFT_BACK_MIN:
            mensajes.append("Espalda muy inclinada")
            print(f"   ERROR: Espalda muy inclinada (ángulo: {ang_espalda:.1f}°)")
        
        if ang_joroba < ExerciseThresholds.DEADLIFT_JOROBA_MIN:
            mensajes.append("Joroba detectada")
            print(f"   ERROR: Joroba detectada (ángulo: {ang_joroba:.1f}°)")
        
        desplazamiento_rodilla = abs(rodilla[0] - tobillo[0])
        if desplazamiento_rodilla > ExerciseThresholds.DEADLIFT_KNEE_ALIGNMENT:
            mensajes.append("Rodillas desalineadas")
            print(f"   ERROR: Rodillas desalineadas (desplazamiento: {desplazamiento_rodilla:.1f}px)")
        
        if paso_abajo and ang_espalda > ExerciseThresholds.DEADLIFT_BACK_FLEXED + 20:
            mensajes.append("Peso muerto no profundo")
            print(f"   ERROR: Peso muerto no profundo (ángulo: {ang_espalda:.1f}°)")
        
        try:
            if len(kp) > 16:
                rodilla_der = kp[14]
                diferencia_rodillas = abs(rodilla[1] - rodilla_der[1])
                if diferencia_rodillas > ExerciseThresholds.SQUAT_KNEE_SYMMETRY:
                    mensajes.append("Rodillas desniveladas")
                    print(f"   ERROR: Rodillas desniveladas (diferencia: {diferencia_rodillas:.1f}px)")
        except:
            pass
        
        if ang_espalda > ExerciseThresholds.DEADLIFT_BACK_UP:
            mensajes.append("Peso muerto muy superficial")
            print(f"   ERROR: Peso muerto muy superficial (ángulo: {ang_espalda:.1f}°)")

    if mensajes and paso_abajo:
        errores_repeticion.extend([error for error in mensajes if error not in errores_repeticion])
        print(f"   Acumulando errores: {mensajes} -> Total acumulados: {errores_repeticion}")
    
    estado_actual, paso_abajo, correctas, incorrectas = contar_repeticion_sentadilla(
        estado_anterior, estado_actual, paso_abajo, correctas, incorrectas, 
        mensajes, errores_repeticion
    )
    
    if estado_anterior != estado_actual:
        print(f"Estado: {estado_anterior} → {estado_actual} | Ángulo: {ang_espalda:.1f}° | En repetición: {paso_abajo}")
        if mensajes:
            print(f"   Errores: {', '.join(mensajes)}")

    return estado_actual, paso_abajo, correctas, incorrectas, mensajes

def validar_postura_inicial(keypoints: np.ndarray, ejercicio_nombre: str) -> bool:
    """Valida la postura inicial con MAYOR TOLERANCIA."""
    nombre = ejercicio_nombre.lower()
    
    try:
        if "squat" in nombre:
            cadera, rodilla, tobillo = keypoints[11], keypoints[13], keypoints[15]
            ang_rodilla = safe_angle_calculation(cadera, rodilla, tobillo)
            return ang_rodilla > 140  # Era 160 - MÁS TOLERANTE
            
        elif "push-up" in nombre:
            if len(keypoints) > 15:  # Validar que tenemos los keypoints necesarios
                hombro, codo, muneca, cadera, tobillo = keypoints[5], keypoints[7], keypoints[9], keypoints[11], keypoints[15]
                ang_codo = safe_angle_calculation(hombro, codo, muneca)
                ang_cuerpo = safe_angle_calculation(hombro, cadera, tobillo)
                
                es_flexion_inclinada = (ExerciseThresholds.PUSHUP_INCLINED_BODY_ANGLE_MIN <= ang_cuerpo <= ExerciseThresholds.PUSHUP_INCLINED_BODY_ANGLE_MAX)
                
                # Validar que el ángulo esté en rango razonable
                if 0 <= ang_codo <= 180:
                    if es_flexion_inclinada:
                        return ang_codo > ExerciseThresholds.PUSHUP_INCLINED_ELBOW_UP  # 160°
                    else:
                        return ang_codo > ExerciseThresholds.PUSHUP_ELBOW_UP  # 150°
            return False  # Si no hay keypoints suficientes o ángulo inválido
            
        elif "peso muerto" in nombre or "deadlift" in nombre:
            hombro, cadera = keypoints[5], keypoints[11]
            return abs(hombro[1] - cadera[1]) < 100
            
    except Exception as e:
        print(f"Error validando postura inicial: {e}")
        return True
    
    return True
