"""
=================================================================
AGENTE INTELIGENTE
Agente con percepción, planificación A* y exploración
=================================================================
"""

import random
import math
import numpy as np
from discrete_config import CFG, TerrainType
from discrete_pathfinding import AStarPathfinder
from discrete_world import DiscreteWorld

# =====================
# AGENTE INTELIGENTE
# =====================

class IntelligentAgent:
    def __init__(self, world: DiscreteWorld):
        self.world = world
        self.position = world.agent_pos
        self.initial_position = world.agent_pos  # Guardar posición inicial
        self.known_map = np.full((CFG.GRID_HEIGHT, CFG.GRID_WIDTH), -1, dtype=int)  # -1 = desconocido
        self.pathfinder = AStarPathfinder()
        self.current_path = []
        self.optimal_path = []  # Camino completo desde posición inicial
        self.path_index = 0
        self.moves_count = 0
        self.goal_found = False
        self.goal_position = None
        
        # Inicializar con percepción inicial
        self.perceive_environment()
    
    def perceive_environment(self):
        """Percibir entorno en rango de visión"""
        x, y = self.position
        
        # Visión en rango
        for dy in range(-CFG.VISION_RANGE, CFG.VISION_RANGE + 1):
            for dx in range(-CFG.VISION_RANGE, CFG.VISION_RANGE + 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < CFG.GRID_WIDTH and 0 <= ny < CFG.GRID_HEIGHT:
                    # Verificar si está en rango de visión (circular)
                    distance = math.sqrt(dx*dx + dy*dy)
                    if distance <= CFG.VISION_RANGE:
                        terrain = self.world.get_terrain_at(nx, ny)
                        self.known_map[ny, nx] = terrain.value
                        
                        # ¿Encontramos el objetivo?
                        if terrain == TerrainType.OBJETIVO or (nx, ny) == self.world.goal_pos:
                            self.goal_found = True
                            self.goal_position = (nx, ny)
    
    def plan_path_to_goal(self):
        """Planificar camino hacia objetivo conocido"""
        if not self.goal_found:
            return False
        
        # Crear mapa temporal para A* (convertir desconocido a espacio libre para exploración)
        temp_map = self.known_map.copy()
        temp_map[temp_map == -1] = TerrainType.VACIO.value  # Asumir espacio libre lo desconocido
        
        # Calcular camino desde posición actual hasta objetivo
        path = self.pathfinder.find_path(temp_map, self.position, self.goal_position)
        
        if path:
            self.current_path = path[1:]  # Excluir posición actual
            self.path_index = 0
            
            # Calcular camino completo desde posición inicial hasta objetivo
            optimal_path_full = self.pathfinder.find_path(temp_map, self.initial_position, self.goal_position)
            if optimal_path_full:
                self.optimal_path = optimal_path_full  # Camino completo incluye inicio y objetivo
            
            return True
        
        return False
            
            return True
        
        return FalseLIGENTE
Agente con percepción, planificación A* y exploración
=================================================================
"""

import random
import math
import numpy as np
from discrete_config import CFG, TerrainType
from discrete_pathfinding import AStarPathfinder
from discrete_world import DiscreteWorld

# =====================
# AGENTE INTELIGENTE
# =====================

class IntelligentAgent:
    def __init__(self, world: DiscreteWorld):
        self.world = world
        self.position = world.agent_pos
        self.initial_position = world.agent_pos  # Guardar posición inicial
        self.known_map = np.full((CFG.GRID_HEIGHT, CFG.GRID_WIDTH), -1, dtype=int)  # -1 = desconocido
        self.pathfinder = AStarPathfinder()
        self.current_path = []
        self.optimal_path = []  # Camino completo desde posición inicial
        self.path_index = 0
        self.moves_count = 0
        self.goal_found = False
        self.goal_position = None
        
        # Inicializar con percepción inicial
        self.perceive_environment()
    
    def perceive_environment(self):
        """Percibir entorno con sensores y visión"""
        x, y = self.position
        
        # Visión en rango
        for dy in range(-CFG.VISION_RANGE, CFG.VISION_RANGE + 1):
            for dx in range(-CFG.VISION_RANGE, CFG.VISION_RANGE + 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < CFG.GRID_WIDTH and 0 <= ny < CFG.GRID_HEIGHT:
                    # Verificar si está en rango de visión (circular)
                    distance = math.sqrt(dx*dx + dy*dy)
                    if distance <= CFG.VISION_RANGE:
                        terrain = self.world.get_terrain_at(nx, ny)
                        self.known_map[ny, nx] = terrain.value
                        
                        # ¿Encontramos el objetivo?
                        if terrain == TerrainType.OBJETIVO or (nx, ny) == self.world.goal_pos:
                            self.goal_found = True
                            self.goal_position = (nx, ny)
                            self.known_map[ny, nx] = TerrainType.OBJETIVO.value
        
        # Sensores adyacentes (información más detallada)
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < CFG.GRID_WIDTH and 0 <= ny < CFG.GRID_HEIGHT:
                terrain = self.world.get_terrain_at(nx, ny)
                self.known_map[ny, nx] = terrain.value
    
    def plan_path(self):
        """Planificar camino hacia objetivo conocido"""
        if not self.goal_found:
            return False
        
        # Crear mapa temporal para A* (convertir desconocido a espacio libre para exploración)
        temp_map = self.known_map.copy()
        temp_map[temp_map == -1] = TerrainType.VACIO.value  # Asumir espacio libre lo desconocido
        
        path = self.pathfinder.find_path(temp_map, self.position, self.goal_position)
        
        if path:
            self.current_path = path[1:]  # Excluir posición actual
            self.path_index = 0
            return True
        
        return False
    
    def explore_unknown(self):
        """Moverse hacia áreas desconocidas si no hay objetivo"""
        best_move = None
        best_score = -1
        
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        random.shuffle(directions)  # Añadir aleatoriedad
        
        for dx, dy in directions:
            nx, ny = self.position[0] + dx, self.position[1] + dy
            
            if not (0 <= nx < CFG.GRID_WIDTH and 0 <= ny < CFG.GRID_HEIGHT):
                continue
            
            # Si conocemos el terreno, verificar si es transitable
            if self.known_map[ny, nx] != -1:
                terrain = TerrainType(self.known_map[ny, nx])
                if terrain == TerrainType.OBSTACULO:
                    continue
            
            # Calcular score basado en cercanía a lo desconocido
            score = 0
            for ddy in range(-2, 3):
                for ddx in range(-2, 3):
                    nnx, nny = nx + ddx, ny + ddy
                    if (0 <= nnx < CFG.GRID_WIDTH and 0 <= nny < CFG.GRID_HEIGHT and
                        self.known_map[nny, nnx] == -1):
                        score += 1
            
            if score > best_score:
                best_score = score
                best_move = (nx, ny)
        
        if best_move:
            self.position = best_move
            self.moves_count += 1
            return True
        
        return False
    
    def move_step(self):
        """Ejecutar un paso de movimiento"""
        # Percibir entorno en nueva posición
        self.perceive_environment()
        
        # Si tenemos camino planeado, seguirlo
        if self.current_path and self.path_index < len(self.current_path):
            next_pos = self.current_path[self.path_index]
            
            # Verificar si el siguiente paso es válido según lo que conocemos ahora
            terrain = TerrainType(self.known_map[next_pos[1], next_pos[0]])
            if terrain != TerrainType.OBSTACULO:
                self.position = next_pos
                self.path_index += 1
                self.moves_count += 1
                
                # ¿Llegamos al objetivo?
                if self.position == self.goal_position:
                    return "OBJETIVO_ALCANZADO"
                
                return "SIGUIENDO_CAMINO"
            else:
                # El camino se bloqueó, replanificar
                self.current_path = []
        
        # Si encontramos el objetivo pero no tenemos camino, planificar
        if self.goal_found and not self.current_path:
            if self.plan_path():
                return "CAMINO_PLANEADO"
            else:
                return "SIN_CAMINO_POSIBLE"
        
        # Si no tenemos objetivo, explorar
        if not self.goal_found:
            if self.explore_unknown():
                return "EXPLORANDO"
            else:
                return "SIN_MOVIMIENTO"
        
        return "IDLE"
    
    def reset(self, world: DiscreteWorld):
        """Reiniciar agente"""
        self.world = world
        self.position = world.agent_pos
        self.initial_position = world.agent_pos  # Actualizar posición inicial
        self.known_map = np.full((CFG.GRID_HEIGHT, CFG.GRID_WIDTH), -1, dtype=int)
        self.current_path = []
        self.path_index = 0
        self.moves_count = 0
        self.goal_found = False
        self.goal_position = None
        self.perceive_environment()