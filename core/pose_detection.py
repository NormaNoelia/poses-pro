#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo para detección de poses y cálculos de ángulos.
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional

# YOLOv8 Pose
from ultralytics import YOLO

class ModelConfig:
    MODEL_PATH = "yolo11n-pose.pt"
    CONFIDENCE = 0.5
    MAX_ERRORS_MEMORY = 100

def validate_keypoints(keypoints: np.ndarray, required_indices: List[int]) -> bool:
    """Valida que los keypoints requeridos estén disponibles y sean confiables."""
    if keypoints is None or len(keypoints) < 17:
        return False
    
    for idx in required_indices:
        if idx >= len(keypoints):
            return False
        # Verificar que el keypoint no esté en (0,0) que indica detección fallida
        if keypoints[idx][0] == 0 and keypoints[idx][1] == 0:
            return False
    
    return True

def safe_angle_calculation(p1: np.ndarray, p2: np.ndarray, p3: np.ndarray) -> float:
    """Calcula el ángulo de forma segura manejando casos edge."""
    try:
        a = np.array([p1[0]-p2[0], p1[1]-p2[1]])
        b = np.array([p3[0]-p2[0], p3[1]-p2[1]])
        
        dot = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        cos_angle = np.clip(dot / (norm_a * norm_b), -1.0, 1.0)
        angle_rad = np.arccos(cos_angle)
        return np.degrees(angle_rad)
    
    except Exception as e:
        print(f"Error calculando ángulo: {e}")
        return 0.0

def detect_pose(model: YOLO, frame: np.ndarray) -> Optional[np.ndarray]:
    """Detecta poses en un frame usando el modelo YOLO."""
    try:
        resultados = model.predict(frame, save=False, conf=ModelConfig.CONFIDENCE, verbose=False)
        
        for r in resultados:
            if r.keypoints is not None and len(r.keypoints.xy) > 0:
                keypoints = r.keypoints.xy[0].cpu().numpy()
                return keypoints
        
        return None
        
    except Exception as e:
        print(f"Error detectando pose: {e}")
        return None

def draw_keypoints(frame: np.ndarray, keypoints: np.ndarray) -> np.ndarray:
    """Dibuja los keypoints en el frame."""
    frame_copy = frame.copy()
    
    for x, y in keypoints:
        if x > 0 and y > 0:
            cv2.circle(frame_copy, (int(x), int(y)), 4, (0, 255, 0), -1)
    
    return frame_copy
