from typing import List
import cv2
import numpy as np


def mostrar_indicador_estado_sentadilla(frame, estado_actual, paso_abajo, angulo_rodilla):
    """Muestra indicadores visuales del estado del ejercicio (SENTADILLAS)"""
    
    # Colores
    VERDE = (0, 255, 0)
    ROJO = (0, 0, 255)
    AZUL = (255, 0, 0)
    AMARILLO = (0, 255, 255)
    BLANCO = (255, 255, 255)
    NEGRO = (0, 0, 0)
    
    # Obtener dimensiones del frame
    h, w = frame.shape[:2]
    
    box_width = 280
    box_height = 80
    box_x = w - box_width - 20  # 20px del borde derecho
    box_y = 20  # 20px del borde superior
    
    # Fondo semitransparente más pequeño
    overlay = frame.copy()
    cv2.rectangle(overlay, (box_x, box_y), (box_x + box_width, box_y + box_height), NEGRO, -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
    
    text_x = box_x + 10
    text_y1 = box_y + 25
    text_y2 = box_y + 55
    
    if estado_actual == "abajo" and paso_abajo:
        cv2.putText(frame, "ABAJO - SUBE!", (text_x, text_y1), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, AMARILLO, 2)
        cv2.putText(frame, "Flexiona y sube", (text_x, text_y2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, AMARILLO, 1)
    
    elif estado_actual == "arriba" and not paso_abajo:
        cv2.putText(frame, "ARRIBA - BAJA!", (text_x, text_y1), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, VERDE, 2)
        cv2.putText(frame, "Baja flexionando", (text_x, text_y2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, AMARILLO, 1)
    else:
        cv2.putText(frame, "PREPARATE...", (text_x, text_y1), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, BLANCO, 2)
        cv2.putText(frame, "Esperando...", (text_x, text_y2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, AMARILLO, 1)

def mostrar_indicador_estado_flexion(frame, estado_actual, paso_abajo, angulo_codo, tipo_flexion="NORMAL"):
    """Muestra indicadores visuales del estado del ejercicio (FLEXIONES)"""
    
    # Colores
    VERDE = (0, 255, 0)
    ROJO = (0, 0, 255)
    AZUL = (255, 0, 0)
    AMARILLO = (0, 255, 255)
    BLANCO = (255, 255, 255)
    NEGRO = (0, 0, 0)
    
    # Obtener dimensiones del frame
    h, w = frame.shape[:2]
    
    box_width = 280
    box_height = 80
    box_x = w - box_width - 20  # 20px del borde derecho
    box_y = 20  # 20px del borde superior
    
    # Fondo semitransparente más pequeño
    overlay = frame.copy()
    cv2.rectangle(overlay, (box_x, box_y), (box_x + box_width, box_y + box_height), NEGRO, -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
    
    text_x = box_x + 10
    text_y1 = box_y + 25
    text_y2 = box_y + 55
    
    if estado_actual == "abajo":
        # Estás abajo y en repetición - indica que debes subir
        cv2.putText(frame, "SUBE!", (text_x, text_y1), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, AMARILLO, 3)
        cv2.putText(frame, "Extiende brazos", (text_x, text_y2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, AMARILLO, 2)
    
    elif estado_actual == "arriba":
        # Estás arriba y no en repetición - indica que debes bajar
        cv2.putText(frame, "BAJA!", (text_x, text_y1), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, VERDE, 3)
        cv2.putText(frame, "Flexiona brazos", (text_x, text_y2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, AMARILLO, 2)
    
    else:
        cv2.putText(frame, "PREPARATE...", (text_x, text_y1), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, BLANCO, 2)
        cv2.putText(frame, "Esperando...", (text_x, text_y2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, AMARILLO, 1)

def mostrar_indicador_estado_peso_muerto(frame, estado_actual, paso_abajo, angulo_espalda):
    """Muestra indicadores visuales del estado del ejercicio (PESO MUERTO)"""
    
    # Colores
    VERDE = (0, 255, 0)
    ROJO = (0, 0, 255)
    AZUL = (255, 0, 0)
    AMARILLO = (0, 255, 255)
    BLANCO = (255, 255, 255)
    NEGRO = (0, 0, 0)
    
    # Obtener dimensiones del frame
    h, w = frame.shape[:2]
    
    box_width = 280
    box_height = 80
    box_x = w - box_width - 20  # 20px del borde derecho
    box_y = 20  # 20px del borde superior
    
    # Fondo semitransparente más pequeño
    overlay = frame.copy()
    cv2.rectangle(overlay, (box_x, box_y), (box_x + box_width, box_y + box_height), NEGRO, -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
    
    text_x = box_x + 10
    text_y1 = box_y + 25
    text_y2 = box_y + 55
    print(f"Paso abajo: {paso_abajo}")
    if estado_actual == "abajo":
        # Estás abajo indica que debes subir
        cv2.putText(frame, "SUBE!", (text_x, text_y1), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, AMARILLO, 3)
        cv2.putText(frame, "Mantener espalda recta", (text_x, text_y2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, AMARILLO, 1)
    
    elif estado_actual == "arriba":
        # Estás arriba indica que debes bajar
        cv2.putText(frame, "BAJA!", (text_x, text_y1), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, VERDE, 3)
        cv2.putText(frame, "Flexiona caderas", (text_x, text_y2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, AMARILLO, 1)
    
    else:
        cv2.putText(frame, "PREPARATE...", (text_x, text_y1), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, BLANCO, 2)
        cv2.putText(frame, "Espalda recta", (text_x, text_y2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, AMARILLO, 1)

def dibujar_interfaz(frame: np.ndarray, correctas: int, incorrectas: int, 
                    mensajes: List[str], ejercicio_nombre: str) -> np.ndarray:
    """Dibuja la interfaz de usuario en el frame."""
    frame_display = frame.copy()
    h, w = frame_display.shape[:2]
    
    cv2.putText(frame_display, ejercicio_nombre, (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    # Estadísticas
    total = correctas + incorrectas
    cv2.putText(frame_display, f"Total: {total}", (10, 70), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)  # Azul
    cv2.putText(frame_display, f"Correctas: {correctas}", (10, 100), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 0), 2)  # Verde más suave
    cv2.putText(frame_display, f"Incorrectas: {incorrectas}", (10, 130), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    
    y_offset = 165
    for mensaje in mensajes[-3:]:
        cv2.putText(frame_display, mensaje, (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        y_offset += 25
    
    # Instrucciones
    cv2.putText(frame_display, "Presiona Q para salir", (w-300, h-20), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    return frame_display
