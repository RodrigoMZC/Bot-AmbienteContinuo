"""
Configuración Global del Simulador de Robot Autónomo
"""

# ===========================
# CONFIGURACIÓN DE PANTALLA
# ===========================
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700
FPS = 60

# ===========================
# PALETA DE COLORES
# ===========================
BACKGROUND_COLOR = (42, 65, 86)        # Fondo principal
FRAME_COLOR = (245, 239, 235)          # Color del área de juego
CHARGING_STATION_COLOR = (255, 255, 0)  # Amarillo para estación

# ===========================
# ÁREA DE JUEGO
# ===========================
FRAME_START = (0, 100)                 # Inicio del frame de juego
FRAME_END = (SCREEN_WIDTH, SCREEN_HEIGHT)  # Fin del frame de juego

# ===========================
# CONFIGURACIÓN DEL ROBOT
# ===========================
# Propiedades físicas
ROBOT_SIZE = 30
ROBOT_SPEED = 4
ROBOT_COLOR = (130, 130, 130)          # Color normal del robot
ROBOT_CONTORNO_COLOR = (10, 10, 10)    # Color del contorno

# Sistema de batería
ROBOT_BATTERY_MAX = 100                 # Batería máxima (100%)
ROBOT_BATTERY_DRAIN = 0.05              # Consumo normal por frame
ROBOT_BATTERY_DRAIN_COLLECTING = 0.1    # Consumo extra al recoger
ROBOT_LOW_BATTERY_THRESHOLD = 25        # Umbral para cargar automáticamente (%)

# ===========================
# SISTEMA DE RECOLECCIÓN
# ===========================
COLLECTION_TIME = 0.7                  # Tiempo en segundos para recoger objeto
COLLECTION_DISTANCE = 15               # Distancia mínima para empezar recolección

# ===========================
# ALGORITMOS DE BÚSQUEDA
# ===========================
SEARCH_MODE = True                      # Activar modo búsqueda inteligente
VISION_RANGE = 100                      # Rango de visión para detectar objetos
TARGET_REACHED_DISTANCE = 20           # Distancia para considerar objetivo alcanzado

# ===========================
# ESTACIÓN DE CARGA
# ===========================
CHARGING_STATION_SIZE = 60             # Tamaño de la estación
CHARGING_STATION_X = 30                # Posición X (esquina superior izquierda)
CHARGING_STATION_Y = 130               # Posición Y
CHARGING_RATE = 0.5                    # Velocidad de carga por frame

# ===========================
# OBSTÁCULOS Y OBJETOS
# ===========================
NUM_GOALS = 10                     # Número de objetos a generar
GOAL_RADIUS = 10                   # Radio de los objetos

# ===========================
# INTERFAZ DE USUARIO
# ===========================
# Botones de control
BUTTON_WIDTH = 100
BUTTON_HEIGHT = 40
BUTTON_Y = 30
INICIO_BUTTON_X = 50                   # Posición botón Inicio
DETENER_BUTTON_X = 170                 # Posición botón Detener
REINICIO_BUTTON_X = 290                # Posición botón Reinicio


