"""
Configuración Global del Simulador de Robot Autónomo con Objetos Fugitivos
ACTUALIZADO: Sistema unificado donde todos los objetos son fugitivos
"""

# ===================================
# CONFIGURACIÓN DE PANTALLA Y COLORES
# ===================================
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700
FPS = 60

# Paleta de colores
BACKGROUND_COLOR = (42, 65, 86)        # Fondo principal
FRAME_COLOR = (245, 239, 235)          # Color del área de juego
CHARGING_STATION_COLOR = (255, 255, 0) # Amarillo para estación

# Área de juego
FRAME_START = (0, 100)                 # Inicio del frame de juego
FRAME_END = (SCREEN_WIDTH, SCREEN_HEIGHT)  # Fin del frame de juego

# ===============================
# CONFIGURACIÓN DEL ROBOT
# ===============================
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

# Sistema de recolección
COLLECTION_TIME = 0.7                  # Tiempo en segundos para recoger objeto
COLLECTION_DISTANCE = 20               # Distancia mínima para empezar recolección

# ===============================
# ALGORITMOS DE BÚSQUEDA Y A*
# ===============================
SEARCH_MODE = True                      # Activar modo búsqueda inteligente
VISION_RANGE = 150                      # Reducido para mejor rendimiento
TARGET_REACHED_DISTANCE = 25           # Incrementado para evitar micro-ajustes

# Configuración A* optimizada para rendimiento
ASAR_HEURISTIC_WEIGHT = 1.3             # Balanceado para eficiencia
ASAR_MAX_ITERATIONS = 800               # Reducido para mejor rendimiento
ASAR_GRID_SIZE = 25                     # Incrementado para menos nodos
ASAR_CONSIDER_BATTERY = True            # Considerar batería en el costo
ASAR_FUTURE_STEPS = 2                   # Reducido para mejor rendimiento

# ===============================
# SISTEMA DE RASTREO DE CAMINO
# ===============================
PATH_TRACKING_ENABLED = True            # Activar rastreo del camino
PATH_AVOIDANCE_ENABLED = True           # Activar evitación de lugares visitados
VISITED_PENALTY_FACTOR = 12.0           # Reducido para mejor rendimiento
VISITED_DECAY_TIME = 100.0              # Reducido para mejor rendimiento
VISITED_GRID_SIZE = 30                  # Incrementado para menos cálculos
MAX_PATH_POINTS = 8000                  # Reducido para mejor rendimiento
BORDER_PENALTY_FACTOR = 15.0            # Reducido pero aún efectivo
EXPLORATION_BONUS = 3.0                 # Balanceado
CENTER_ATTRACTION_FACTOR = 2.0          # Reducido para mejor balance

# Visualización del camino
PATH_LINE_COLOR = (0, 150, 255)         # Azul brillante para línea de camino
PATH_LINE_WIDTH = 3                     # Grosor de línea
VISITED_AREA_COLOR = (50, 50, 100)      # Color de áreas visitadas

# ===============================
# ESTACIÓN DE CARGA
# ===============================
CHARGING_STATION_SIZE = 50             # Tamaño de la estación
CHARGING_STATION_X = 20                # Posición X (lado izquierdo)
CHARGING_STATION_Y = 200               # Posición Y (dentro del área de juego)
CHARGING_RATE = 0.5                    # Velocidad de carga por frame

# ===============================
# OBJETOS FUGITIVOS
# ===============================
NUM_GOALS = 10                         # Número total de objetos fugitivos
GOAL_RADIUS = 10                       # Radio de los objetos

# ===============================
# OBSTÁCULOS ALEATORIOS
# ===============================
NUM_OBSTACLES = 8                      # Número de obstáculos
OBSTACLE_MIN_SIZE = 30                 # Tamaño mínimo de obstáculo
OBSTACLE_MAX_SIZE = 80                 # Tamaño máximo de obstáculo
OBSTACLE_COLOR = (80, 60, 40)          # Color marrón oscuro
OBSTACLE_BORDER_COLOR = (40, 30, 20)   # Color del borde

# ===============================
# INTERFAZ DE USUARIO
# ===============================
# Botones de control
BUTTON_WIDTH = 100
BUTTON_HEIGHT = 40
BUTTON_Y = 30
INICIO_BUTTON_X = 50
DETENER_BUTTON_X = 170
REINICIO_BUTTON_X = 290