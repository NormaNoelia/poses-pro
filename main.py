"""
PosesPro
"""

import cv2
import os
from collections import deque
from ultralytics import YOLO

# Importar archivos locales
from core.camera import setup_camera, diagnosticar_camaras, CameraConfig
from core.dashboard import main_dashboard
from core.pose_detection import detect_pose, draw_keypoints, ModelConfig
from core.exercises import (
    seleccionar_ejercicio, logica_sentadilla, logica_flexion, 
    logica_peso_muerto, validar_postura_inicial
)
from utils.display import (
    mostrar_indicador_estado_sentadilla, mostrar_indicador_estado_flexion,
    mostrar_indicador_estado_peso_muerto, dibujar_interfaz
)
from data.input_output import pedir_datos_usuario, guardar_resultados
from utils.visualizaciones import mostrar_resultados

def ejecutar_ejercicio(ejercicio: dict) -> dict:
    if not os.path.exists(ModelConfig.MODEL_PATH):
        error_msg = f"Modelo {ModelConfig.MODEL_PATH} no encontrado"
        print(error_msg)
        return {"total": 0, "correctas": 0, "incorrectas": 0, "errores": [error_msg]}

    try:
        model = YOLO(ModelConfig.MODEL_PATH)
        print("Modelo YOLO cargado correctamente")
        
        cap = setup_camera()
        if cap is None:
            print("\nNo se pudo acceder a la cámara")
            diagnosticar_camaras()
            return {"total": 0, "correctas": 0, "incorrectas": 0, "errores": ["Error con la cámara"]}

        correctas = 0
        incorrectas = 0
        estado_anterior = "arriba"
        paso_abajo = False
        errores_memoria = deque(maxlen=ModelConfig.MAX_ERRORS_MEMORY)
        errores_repeticion = []
        
        def logica_sentadilla_wrapper(kp, estado_anterior, paso_abajo, correctas, incorrectas):
            return logica_sentadilla(kp, estado_anterior, paso_abajo, correctas, incorrectas, errores_repeticion)
        
        def logica_peso_muerto_wrapper(kp, estado_anterior, paso_abajo, correctas, incorrectas):
            return logica_peso_muerto(kp, estado_anterior, paso_abajo, correctas, incorrectas, errores_repeticion)
        
        # Mapeo de funciones
        logica_funciones = {
            "sentadilla": logica_sentadilla_wrapper,
            "squat": logica_sentadilla_wrapper,
            "flexion": logica_flexion,
            "push-up": logica_flexion,
            "pushup": logica_flexion,
            "peso muerto": logica_peso_muerto_wrapper,
            "deadlift": logica_peso_muerto_wrapper
        }

        print("Presiona Q para terminar el ejercicio.")
        print("Validando postura inicial (10 segundos)...")

        esperando_inicio = True
        postura_valida_count = 0
        
        for i in range(10, 0, -1):
            ret, frame = cap.read()
            if not ret:
                print("Error leyendo frame de la cámara")
                break

            try:
                keypoints = detect_pose(model, frame)

                # VALIDACIÓN MÁS FLEXIBLE - Solo necesita 3 validaciones correctas
                if keypoints is not None and validar_postura_inicial(keypoints, ejercicio["nombre"]):
                    postura_valida_count += 1
                    if postura_valida_count >= 3:  # Solo necesita 3 frames válidos
                        esperando_inicio = False

                frame_show = frame.copy()
                h, w = frame_show.shape[:2]
                
                # Mostrar información más clara
                if postura_valida_count >= 3:
                    cv2.putText(frame_show, "Lugar correcto", (w//2 - 150, h//2 - 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3, cv2.LINE_AA)
                else:
                    cv2.putText(frame_show, f"Esperando: {i}", (w//2 - 180, h//2),
                                cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 180, 255), 3, cv2.LINE_AA)  # Amarillo más oscuro
                    cv2.putText(frame_show, f"Validaciones: {postura_valida_count}/3", (w//2 - 120, h//2 + 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)

                frame_display = cv2.resize(frame_show, (CameraConfig.DISPLAY_WIDTH, CameraConfig.DISPLAY_HEIGHT))
                cv2.imshow("PosesPro - Ejercicio", frame_display)

                if cv2.waitKey(1000) & 0xFF == ord('q'):
                    cap.release()
                    cv2.destroyAllWindows()
                    return {"total": 0, "correctas": 0, "incorrectas": 0, "errores": ["Cancelado por usuario"]}

                if not esperando_inicio:
                    print("Postura inicial correcta. Comenzando ejercicio...")
                    break

            except Exception as e:
                print(f"Error durante validación inicial: {e}")

        if esperando_inicio:
            print("Continuando sin validación completa...")

        # Seleccionar función de lógica
        nombre_ejercicio = ejercicio["nombre"].lower()
        funcion_logica = None
        for key, func in logica_funciones.items():
            if key in nombre_ejercicio:
                funcion_logica = func
                break
        
        if funcion_logica is None:
            error_msg = f"Lógica no implementada para {ejercicio['nombre']}"
            print(error_msg)
            cap.release()
            cv2.destroyAllWindows()
            return {"total": 0, "correctas": 0, "incorrectas": 0, "errores": [error_msg]}

        print("Ejercicio en progreso...")
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error leyendo frame")
                break

            frame_count += 1
            mensajes_actuales = []

            try:
                keypoints = detect_pose(model, frame)

                if keypoints is not None:
                    # Dibujar keypoints
                    frame = draw_keypoints(frame, keypoints)

                    resultado_funcion = funcion_logica(
                        keypoints, estado_anterior, paso_abajo, correctas, incorrectas
                    )
                    
                    if len(resultado_funcion) == 6:  # logica_flexion retorna 6 valores
                        estado_anterior, paso_abajo, correctas, incorrectas, mensajes_actuales, tipo_flexion = resultado_funcion
                    else:  # Otras funciones retornan 5 valores
                        estado_anterior, paso_abajo, correctas, incorrectas, mensajes_actuales = resultado_funcion
                        tipo_flexion = "NORMAL"  # Valor por defecto
                   
                    if "squat" in nombre_ejercicio:
                        if len(keypoints) > 13:  # Verificar que tenemos los keypoints necesarios
                            from core.pose_detection import safe_angle_calculation
                            ang_rodilla = safe_angle_calculation(
                                keypoints[11], keypoints[13], keypoints[15]
                            )
                            mostrar_indicador_estado_sentadilla(frame, estado_anterior, paso_abajo, ang_rodilla)
                    
                    elif "push-up" in nombre_ejercicio:
                        if len(keypoints) > 9:  # Verificar que tenemos los keypoints necesarios
                            from core.pose_detection import safe_angle_calculation
                            ang_codo = safe_angle_calculation(
                                keypoints[5], keypoints[7], keypoints[9]
                            )
                            mostrar_indicador_estado_flexion(frame, estado_anterior, paso_abajo, ang_codo, tipo_flexion)
                    
                    elif "peso muerto" in nombre_ejercicio or "deadlift" in nombre_ejercicio:
                        if len(keypoints) > 15:  # Verificar que tenemos los keypoints necesarios
                            from core.pose_detection import safe_angle_calculation
                            ang_espalda = safe_angle_calculation(
                                keypoints[5], keypoints[11], keypoints[15]
                            )
                            mostrar_indicador_estado_peso_muerto(frame, estado_anterior, paso_abajo, ang_espalda)
                    
                    errores_memoria.extend(mensajes_actuales)
                
                else:
                    mensajes_actuales = ["No se detecta persona"]

            except Exception as e:
                print(f"Error procesando frame {frame_count}: {e}")
                mensajes_actuales = ["Error de procesamiento"]

            # Dibujar interfaz
            frame_display = dibujar_interfaz(frame, correctas, incorrectas, 
                                           mensajes_actuales, ejercicio["nombre"])
            
            frame_final = cv2.resize(frame_display, (CameraConfig.DISPLAY_WIDTH, CameraConfig.DISPLAY_HEIGHT))
            cv2.imshow("PosesPro - Ejercicio", frame_final)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

        total_repeticiones = correctas + incorrectas
        if total_repeticiones == 0:
            errores_memoria.append("No se detectaron repeticiones válidas")

        print(f"Ejercicio completado: {correctas} correctas, {incorrectas} incorrectas")

        return {
            "total": total_repeticiones,
            "correctas": correctas,
            "incorrectas": incorrectas,
            "errores": list(errores_memoria)
        }

    except Exception as e:
        error_msg = f"Error crítico ejecutando ejercicio: {e}"
        print(error_msg)
        return {"total": 0, "correctas": 0, "incorrectas": 0, "errores": [error_msg]}

def clear():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def main():
    print("Iniciando PosesPro")
    clear()
    try:
        while True:
            print("\n" + "="*60)
            print(" POSESPRO - MENÚ PRINCIPAL")
            print("="*60)
            print("1. Realizar ejercicio")
            print("2. Ver estadísticas")
            print("3. Salir")
            print("-"*40)

            try:
                opcion = input("Selecciona una opción (1-3): ").strip()
            except KeyboardInterrupt:
                print("\n Saliendo del programa...")
                break

            if opcion == "1":
                try:
                    print("\nRegistro de usuario:")
                    usuario = pedir_datos_usuario()
                    
                    print("\n Selección de ejercicio:")
                    ejercicio = seleccionar_ejercicio()
                    
                    print(f"\nIniciando ejercicio: {ejercicio['nombre']}")
                    resultados = ejecutar_ejercicio(ejercicio)
                    
                    mostrar_resultados(ejercicio, resultados)
                    guardar_resultados(usuario["Nombre"], ejercicio, resultados)
                    
                except Exception as e:
                    print(f"Error en flujo de ejercicio: {e}")
                    print(f" Error realizando ejercicio: {e}")

            elif opcion == "2":
                try:
                    main_dashboard()
                except ImportError:
                    print(" Error: No se pudo importar el dashboard.")
                    print(" Asegúrate de que el archivo dashboard.py esté en el directorio correcto.")
                except Exception as e:
                    print(f"Error en dashboard: {e}")
                    print(f" Error en dashboard: {e}")

            elif opcion == "3":
                print("\n ¡Gracias por usar PosesPro! Mantente activo.")
                break

            else:
                print(" Opción inválida. Por favor selecciona 1, 2, o 3.")

    except KeyboardInterrupt:
        print("\n\n Programa interrumpido por el usuario")
    except Exception as e:
        print(f"Error crítico en main: {e}")
        print(f" Error crítico: {e}")
    finally:
        cv2.destroyAllWindows()
        print("PosesPro finalizado")

if __name__ == "__main__":
    main()




