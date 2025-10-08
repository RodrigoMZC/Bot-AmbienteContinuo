"""
=================================================================
CONFIGURACIÓN GLOBAL PARA MUNDO DISCRETO
Configuraciones, tipos de terreno y constantes del sistema
=================================================================
"""

from dataclasses import dataclass
from enum import Enum

# =====================
# TIPOS DE TERRENO
# =====================

class TerrainType(Enum):
    VACIO = 0          # Espacio libre
    HIERBA = 1         # Terreno normal
    AGUA = 2           # Terreno costoso
    MONTAÑA = 3        # Terreno muy costoso
    OBSTACULO = 4      # Infranqueable
    OBJETIVO = 5       # Meta
    AGENTE = 6         # Posición del agente

# =====================
# CONFIGURACIÓN GLOBAL
# =====================

@dataclass
class Config:
    # Mundo discreto
    GRID_WIDTH: int = 25          # Ancho en celdas
    GRID_HEIGHT: int = 20         # Alto en celdas
    CELL_SIZE: int = 30           # Tamaño de cada celda en píxeles
    
    # Pantalla
    SCREEN_WIDTH: int = GRID_WIDTH * CELL_SIZE + 300  # Espacio para UI
    SCREEN_HEIGHT: int = GRID_HEIGHT * CELL_SIZE + 100
    FPS: int = 10                 # Más lento para ver el proceso paso a paso
    
    # Colores del terreno (más claros y vibrantes)
    COLORS = {
        TerrainType.VACIO: (250, 250, 250),      # Blanco casi puro
        TerrainType.HIERBA: (144, 238, 144),     # Verde claro
        TerrainType.AGUA: (173, 216, 230),       # Azul claro
        TerrainType.MONTAÑA: (210, 180, 140),    # Beige/arena claro
        TerrainType.OBSTACULO: (105, 105, 105),  # Gris medio
        TerrainType.OBJETIVO: (255, 223, 0),     # Dorado brillante
        TerrainType.AGENTE: (255, 69, 0)         # Rojo-naranja brillante
    }
    
    # Costos de movimiento por terreno
    TERRAIN_COSTS = {
        TerrainType.VACIO: 1.0,
        TerrainType.HIERBA: 1.5,
        TerrainType.AGUA: 3.0,
        TerrainType.MONTAÑA: 5.0,
        TerrainType.OBSTACULO: float('inf'),     # Infranqueable
        TerrainType.OBJETIVO: 1.0,
        TerrainType.AGENTE: 1.0
    }
    
    # Probabilidades de generación de terreno
    TERRAIN_PROBS = {
        TerrainType.VACIO: 0.40,
        TerrainType.HIERBA: 0.35,
        TerrainType.AGUA: 0.15,
        TerrainType.MONTAÑA: 0.08,
        TerrainType.OBSTACULO: 0.02
    }
    
    # Agente
    VISION_RANGE: int = 3         # Rango de visión en celdas
    SENSOR_RANGE: int = 1         # Rango de sensores adyacentes
    
    # A*
    HEURISTIC_WEIGHT: float = 1.2

# Instancia global de configuración
CFG = Config()