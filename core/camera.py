#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo para manejo de cámara y configuración de video.
"""

import cv2
from typing import Optional

# Configuración de la pantalla y la cámara
class CameraConfig:
    WIDTH = 640
    HEIGHT = 480
    FPS = 30
    DISPLAY_WIDTH = 1280
    DISPLAY_HEIGHT = 720

def setup_camera() -> Optional[cv2.VideoCapture]:
    """Configura y retorna la cámara con parámetros optimizados."""
    print("Iniciando configuración de cámara...")
    
    camera_indices = [0, 1, 2, -1]
    
    for camera_index in camera_indices:
        try:
            print(f"Probando cámara con índice: {camera_index}")
            cap = cv2.VideoCapture(camera_index)
            
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    print(f"Cámara {camera_index} funcionando correctamente")
                    
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CameraConfig.WIDTH)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CameraConfig.HEIGHT)
                    cap.set(cv2.CAP_PROP_FPS, CameraConfig.FPS)
                    
                    # Verificar que los parámetros se aplicaron
                    actual_width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
                    actual_height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
                    actual_fps = cap.get(cv2.CAP_PROP_FPS)
                    
                    print(f"Resolución configurada: {actual_width}x{actual_height}")
                    print(f"FPS configurado: {actual_fps}")
                    
                    return cap
                else:
                    print(f"Cámara {camera_index} abierta pero no puede leer frames")
                    cap.release()
            else:
                print(f"No se pudo abrir cámara {camera_index}")
                cap.release()
                
        except Exception as e:
            print(f"Error probando cámara {camera_index}: {e}")
            if 'cap' in locals():
                cap.release()
    
    # Si llegamos aquí, ninguna cámara funcionó
    print("No se pudo acceder a ninguna cámara disponible")
    print("\nERROR DE CÁMARA")

    return None

def diagnosticar_camaras() -> None:
    """Función de diagnóstico para identificar problemas con las cámaras."""
    print("\nDIAGNÓSTICO DE CÁMARAS")
    print("="*60)
    
    # Verificar si OpenCV puede acceder a las cámaras
    print("Probando índices de cámara disponibles...")
    
    for i in range(5):  # Probar índices 0-4
        try:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    height, width = frame.shape[:2]
                    print(f"Cámara {i}: Funcionando ({width}x{height})")
                else:
                    print(f"Cámara {i}: Abierta pero no puede leer frames")
                cap.release()
            else:
                print(f"Cámara {i}: No disponible")
        except Exception as e:
            print(f"Cámara {i}: Error - {e}")
    
    print("\nSOLUCIONES SUGERIDAS:")
    print("1. Verifica que la cámara esté conectada y encendida")
    print("2. Cierra otras aplicaciones que puedan usar la cámara (Zoom, Teams, etc.)")
    print("3. En macOS: Ve a Preferencias del Sistema > Seguridad y Privacidad > Cámara")
    print("4. Reinicia la aplicación si es necesario")
    print("5. Prueba con una cámara externa si tienes una")
