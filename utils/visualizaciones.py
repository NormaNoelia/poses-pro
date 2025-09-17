import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

plt.style.use('default')
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9
plt.rcParams['legend.fontsize'] = 9

COLORES = {
    'primario': '#2E86AB',
    'secundario': '#A23B72',
    'exito': '#F18F01',
    'error': '#C73E1D',
    'neutro': '#6C757D',
    'verde': '#28A745',
    'azul_claro': '#17A2B8',
    'amarillo': '#FFC107'
}

def configurar_layout_dashboard(fig):
    """
    Configura el layout del dashboard para evitar warnings de tight_layout.
    
    Args:
        fig: Figura de matplotlib
    """
    try:
        plt.tight_layout(pad=1.5)
    except:
        plt.subplots_adjust(hspace=0.4, wspace=0.4, top=0.9, bottom=0.1, left=0.1, right=0.95)

def configurar_estilo_grafico(ax, titulo, xlabel="", ylabel="", grid=True):
    """
    Configura el estilo común para todos los gráficos.
    
    Args:
        ax: Eje de matplotlib
        titulo (str): Título del gráfico
        xlabel (str): Etiqueta del eje X
        ylabel (str): Etiqueta del eje Y
        grid (bool): Si mostrar grid o no
    """
    ax.set_title(titulo, fontweight='bold', pad=20)
    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    if grid:
        ax.grid(True, alpha=0.3)

def formatear_etiquetas_dos_lineas(ejercicios):
    """
    Formatea una lista de nombres de ejercicios para mostrarlos en 2 líneas.
    
    Args:
        ejercicios: Lista o array de nombres de ejercicios
        
    Returns:
        list: Lista de etiquetas formateadas en 2 líneas
    """
    etiquetas_dos_lineas = []
    for ejercicio in ejercicios:
        if '(' in ejercicio and ')' in ejercicio:
            partes = ejercicio.split(' (')
            nombre_principal = partes[0]
            nombre_ingles = partes[1].rstrip(')')
            etiqueta = f"{nombre_principal}\n({nombre_ingles})"
        else:
            if len(ejercicio) > 15:
                palabras = ejercicio.split()
                if len(palabras) > 1:
                    mitad = len(palabras) // 2
                    etiqueta = ' '.join(palabras[:mitad]) + '\n' + ' '.join(palabras[mitad:])
                else:
                    etiqueta = ejercicio
            else:
                etiqueta = ejercicio
        etiquetas_dos_lineas.append(etiqueta)
    
    return etiquetas_dos_lineas

def formatear_eje_fechas(ax, df_temp):
    """
    Formatea el eje de fechas de manera inteligente según la cantidad de datos.
    
    Args:
        ax: Eje de matplotlib
        df_temp: DataFrame con datos temporales
    """
    num_datos = len(df_temp)
    
    if num_datos <= 5:
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=1))
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
    elif num_datos <= 15:
        intervalo = max(3, num_datos // 5)
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=intervalo))
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
    elif num_datos <= 30:
        intervalo = max(3, num_datos // 8)
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=intervalo))
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
    else:
        if num_datos <= 90:
            ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
        else:
            ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%y'))
    
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=25, ha='center', fontsize=8)
    ax.tick_params(axis='x', which='major', pad=0)
    
    if not df_temp.empty:
        fecha_min = df_temp["Fecha"].min()
        fecha_max = df_temp["Fecha"].max()
        margen = (fecha_max - fecha_min) * 0.05
        ax.set_xlim(fecha_min - margen, fecha_max + margen)

def grafico_progreso_temporal(df_usuario: pd.DataFrame, ax=None) -> None:
    """
    Crea un gráfico de progreso temporal del rendimiento.
    
    Args:
        df_usuario (pd.DataFrame): DataFrame con datos del usuario
        ax: Eje de matplotlib (opcional)
    """
    if df_usuario.empty:
        if ax:
            ax.text(0.5, 0.5, 'No hay datos disponibles', 
                   ha='center', va='center', transform=ax.transAxes)
        return
    
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6))
    
    df_temp = df_usuario.copy()
    df_temp["Fecha"] = pd.to_datetime(df_temp["Fecha"])
    df_temp = df_temp.sort_values("Fecha")
    df_temp["Porcentaje_Sesion"] = (df_temp["Correctas"] / df_temp["Repeticiones_Totales"]) * 100
    
    ax.plot(df_temp["Fecha"], df_temp["Porcentaje_Sesion"], 
            marker='o', linewidth=2, markersize=6, 
            color=COLORES['primario'], label='Porcentaje de Éxito')
    
    if len(df_temp) > 1:
        z = np.polyfit(range(len(df_temp)), df_temp["Porcentaje_Sesion"], 1)
        p = np.poly1d(z)
        ax.plot(df_temp["Fecha"], p(range(len(df_temp))), 
                '--', color=COLORES['neutro'], alpha=0.7, linewidth=1.5, 
                label='Tendencia')
    
    configurar_estilo_grafico(ax, 'Progreso Temporal del Rendimiento', 
                             'Fecha', 'Porcentaje de Éxito (%)')
    ax.legend()
    
    formatear_eje_fechas(ax, df_temp)
    
    ax.set_ylim(0, 100)

def grafico_distribucion_ejercicios(df_usuario: pd.DataFrame, ax=None) -> None:
    """
    Crea un gráfico de distribución de ejercicios realizados.
    
    Args:
        df_usuario (pd.DataFrame): DataFrame con datos del usuario
        ax: Eje de matplotlib (opcional)
    """
    if df_usuario.empty:
        if ax:
            ax.text(0.5, 0.5, 'No hay datos disponibles', 
                   ha='center', va='center', transform=ax.transAxes)
        return
    
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6))
    
    ejercicios_count = df_usuario["Ejercicio"].value_counts()
    
    colores = [COLORES['primario'], COLORES['secundario'], COLORES['exito'], 
               COLORES['azul_claro'], COLORES['amarillo']]
    
    bars = ax.barh(range(len(ejercicios_count)), ejercicios_count.values, 
                   color=colores[:len(ejercicios_count)])
    
    ax.set_yticks(range(len(ejercicios_count)))
    etiquetas_dos_lineas = formatear_etiquetas_dos_lineas(ejercicios_count.index)
    ax.set_yticklabels(etiquetas_dos_lineas, fontsize=9)
    
    configurar_estilo_grafico(ax, 'Distribución de Ejercicios Realizados', 
                             'Número de Sesiones', grid=True)
    
    for i, bar in enumerate(bars):
        width = bar.get_width()
        ax.text(width + 0.1, bar.get_y() + bar.get_height()/2, 
                f'{int(width)}', ha='left', va='center', fontweight='bold')
    
    ax.grid(True, alpha=0.3, axis='x')

def grafico_rendimiento_ejercicios(df_usuario: pd.DataFrame, ax=None) -> None:
    """
    Crea un gráfico de rendimiento por ejercicio (correctas vs incorrectas).
    
    Args:
        df_usuario (pd.DataFrame): DataFrame con datos del usuario
        ax: Eje de matplotlib (opcional)
    """
    if df_usuario.empty:
        if ax:
            ax.text(0.5, 0.5, 'No hay datos disponibles', 
                   ha='center', va='center', transform=ax.transAxes)
        return
    
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6))
    
    ejercicios_stats = df_usuario.groupby("Ejercicio").agg({
        "Correctas": "sum",
        "Incorrectas": "sum"
    }).reset_index()
    
    x = np.arange(len(ejercicios_stats))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, ejercicios_stats["Correctas"], width, 
                   label='Correctas', color=COLORES['verde'], alpha=0.8)
    bars2 = ax.bar(x + width/2, ejercicios_stats["Incorrectas"], width, 
                   label='Incorrectas', color=COLORES['error'], alpha=0.8)
    
    ax.set_xticks(x)
    etiquetas_dos_lineas = formatear_etiquetas_dos_lineas(ejercicios_stats["Ejercicio"])
    ax.set_xticklabels(etiquetas_dos_lineas, ha='center', fontsize=9)
    
    configurar_estilo_grafico(ax, 'Rendimiento por Ejercicio', 
                             'Ejercicio', 'Número de Repeticiones', grid=True)
    ax.legend()
    
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{int(height)}', ha='center', va='bottom', fontsize=8)

def grafico_errores_frecuentes(df_usuario: pd.DataFrame, ax=None) -> None:
    """
    Crea un gráfico de errores más frecuentes.
    
    Args:
        df_usuario (pd.DataFrame): DataFrame con datos del usuario
        ax: Eje de matplotlib (opcional)
    """
    if df_usuario.empty:
        if ax:
            ax.text(0.5, 0.5, 'No hay datos disponibles', 
                   ha='center', va='center', transform=ax.transAxes)
        return
    
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6))
    
    from .estadisticas import procesar_errores_frecuentes
    errores_frecuentes = procesar_errores_frecuentes(df_usuario)
    
    if not errores_frecuentes:
        ax.text(0.5, 0.5, '¡No hay errores registrados!', 
               ha='center', va='center', transform=ax.transAxes,
               fontsize=14, color=COLORES['verde'])
        configurar_estilo_grafico(ax, 'Errores Más Frecuentes')
        return
    
    top_errores = errores_frecuentes[:10]
    errores, frecuencias = zip(*top_errores)
    
    bars = ax.bar(range(len(errores)), frecuencias, 
                  color=COLORES['error'], alpha=0.7)
    
    ax.set_xticks(range(len(errores)))
    etiquetas_dos_lineas = formatear_etiquetas_dos_lineas(errores)
    ax.set_xticklabels(etiquetas_dos_lineas, ha='center')
    
    configurar_estilo_grafico(ax, 'Errores Más Frecuentes', 
                             'Tipo de Error', 'Frecuencia', grid=True)
    
    for i, bar in enumerate(bars):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                f'{int(height)}', ha='center', va='bottom', fontweight='bold')

def crear_dashboard_completo(df_usuario: pd.DataFrame, nombre_usuario: str) -> plt.Figure:
    """
    Crea un dashboard completo con todos los gráficos.
    
    Args:
        df_usuario (pd.DataFrame): DataFrame con datos del usuario
        nombre_usuario (str): Nombre del usuario
        
    Returns:
        plt.Figure: Figura de matplotlib con el dashboard
    """
    fig = plt.figure(figsize=(18, 14))
    fig.suptitle(f'PosesPro Dashboard - {nombre_usuario}', 
                 fontsize=16, fontweight='bold', y=0.95)
    
    gs = fig.add_gridspec(2, 2, hspace=0.4, wspace=0.4)
    
    ax1 = fig.add_subplot(gs[0, 0])
    grafico_progreso_temporal(df_usuario, ax1)
    
    ax2 = fig.add_subplot(gs[0, 1])
    grafico_distribucion_ejercicios(df_usuario, ax2)
    
    ax3 = fig.add_subplot(gs[1, 0])
    grafico_rendimiento_ejercicios(df_usuario, ax3)
    
    ax4 = fig.add_subplot(gs[1, 1])
    grafico_errores_frecuentes(df_usuario, ax4)
    
    if not df_usuario.empty:
        from .estadisticas import calcular_metricas_generales
        metricas = calcular_metricas_generales(df_usuario)
        
        resumen_texto = f"""Resumen General: \nTotal Sesiones: {metricas.get('total_sesiones', 0)} \nTotal Repeticiones: {metricas.get('total_repeticiones', 0)} \nPorcentaje de Éxito: {metricas.get('porcentaje_global', 0):.1f}%"""
        
        fig.text(0.02, 0.88, resumen_texto, fontsize=10, 
                bbox=dict(boxstyle="round,pad=0.5", facecolor=COLORES['azul_claro'], alpha=0.3))
    
    return fig

def mostrar_dashboard_grafico(df_usuario: pd.DataFrame, nombre_usuario: str) -> None:
    """
    Muestra el dashboard en una ventana interactiva.
    
    Args:
        df_usuario (pd.DataFrame): DataFrame con datos del usuario
        nombre_usuario (str): Nombre del usuario
    """
    try:
        fig = crear_dashboard_completo(df_usuario, nombre_usuario)
        
        try:
            manager = plt.get_current_fig_manager()
            if hasattr(manager, 'window'):
                manager.window.wm_attributes('-topmost', 1)
        except:
            pass
        
        configurar_layout_dashboard(fig)
        
        plt.show()
        
        print(f"\n Dashboard mostrado para {nombre_usuario}")
        print("***Puedes hacer zoom, guardar la imagen o cerrar la ventana***")
        
    except Exception as e:
        print(f"Error mostrando dashboard: {e}")
        print(f" Error mostrando dashboard: {e}")
        print("Asegúrate de tener matplotlib instalado correctamente")

def mostrar_resultados(ejercicio: dict, resultados: dict) -> None:
    """Muestra los resultados del ejercicio de forma clara."""
    print("\n" + "="*50)
    print(" RESULTADOS DEL EJERCICIO")
    print("="*50)
    print(f"Ejercicio: {ejercicio['nombre']}")
    print(f"Total repeticiones: {resultados['total']}")
    print(f"Correctas: {resultados['correctas']}")
    print(f"Incorrectas: {resultados['incorrectas']}")
    
    if resultados['total'] > 0:
        porcentaje = (resultados['correctas'] / resultados['total']) * 100
        print(f"Porcentaje de éxito: {porcentaje:.1f}%")
        
        if porcentaje >= 80:
            print("¡Excelente técnica!")
        elif porcentaje >= 60:
            print("Buena técnica, sigue mejorando")
        else:
            print("  Necesitas trabajar en la técnica")
    
    if resultados["errores"]:
        print(f"\n Errores detectados ({len(resultados['errores'])}):")
        from collections import Counter
        errores_conteo = Counter(resultados["errores"])
        for error, count in errores_conteo.most_common(5):
            print(f"  • {error} ({count} veces)")
    else:
        print("\n ¡No se detectaron errores técnicos!")
    
    print("="*50)
