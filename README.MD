## PosesPro
Sistema que detecta la postura en tiempo real con YOLO Pose, cuenta repeticiones y evalúa técnica en ejercicios básicos.

### ¿Qué hace?
- **Detección en tiempo real**: usa `ultralytics` (YOLO Pose) con la cámara.
- **Cuenta repeticiones y técnica**: Sentadillas, Flexiones y Peso muerto.
- **Feedback en pantalla**: indicadores y mensajes sobre errores comunes.
- **Registra resultados**: guarda sesiones en `resultados.csv` y usuarios en `usuarios.csv`.
- **Dashboard**: estadísticas y gráficos por usuario.

### Arquitectura
- `main.py`: menú CLI (ejercicio, estadísticas, salir).
- `core/pose_detection.py`: carga modelo YOLO, predicción de keypoints y dibujo.
- `core/exercises.py`: lógica y umbrales por ejercicio (conteo y validaciones).
- `core/camera.py`: setup/diagnóstico de cámara y parámetros de captura.
- `core/dashboard.py`: selección de usuario y visualización con `matplotlib`.
- `data/input_output.py`: prompts de usuario y persistencia en CSV.
- `utils/display.py`: overlay de UI (contadores, mensajes, estado).
- `utils/estadisticas.py` y `utils/visualizaciones.py`: métricas y gráficos.
- `yolo11n-pose.pt`: modelo de poses (ruta usada por `ModelConfig.MODEL_PATH`).

### Requisitos
- Python 3.10+
- Cámara disponible (y permisos del sistema)
- Dependencias en `requirements.txt`
- Archivo de modelo `yolo11n-pose.pt` en la raíz del proyecto (ya lo he incluido en el repositorio)

### Instalación
1) Clonar el repositorio
```bash
git clone https://github.com/NormaNoelia/poses-pro.git
cd https://github.com/NormaNoelia/poses-pro.git
```

2) Crear entorno y activar
MacOs/Linux
```bash
python3 -m venv venv
source venv/bin/activate
```

Windows
```bash
python -m venv venv
.\venv\Scripts\activate
```

3) Instalar dependencias
```bash
pip install -r requirements.txt
```

### Uso rápido
```bash
python main.py
```
- Opción 1: Realizar ejercicio → completa datos, elige ejercicio, presiona `Q` para terminar. Resultados en `resultados.csv`.
- Opción 2: Ver estadísticas → selecciona usuario para abrir el dashboard.

### Notas
- En macOS, concede permisos de cámara al terminal/IDE.
- Si no se detecta cámara, se ejecuta un diagnóstico básico desde `core/camera.py`.