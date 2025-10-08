"""
=================================================================
AGENTE INTELIGENTE MEJORADO
Agente con percepción, planificación A* y exploración anti-ciclos
=================================================================
"""

import random
import math
import numpy as np
from discrete_config import CFG, TerrainType
from discrete_pathfinding import AStarPathfinder
from discrete_world import DiscreteWorld

class IntelligentAgent:
    def __init__(self, world):
        self.world = world
        self.position = world.agent_pos
        self.initial_position = world.agent_pos
        self.known_map = np.full((CFG.GRID_HEIGHT, CFG.GRID_WIDTH), -1, dtype=int)
        self.pathfinder = AStarPathfinder()
        self.current_path = []
        self.optimal_path = []
        self.path_index = 0
        self.moves_count = 0
        self.goal_found = False
        self.goal_position = None
        self.path_cost = 0.0
        
        # Variables anti-ciclos
        self.visited_positions = []
        self.max_history = 20
        self.stuck_counter = 0
        self.last_positions = []
        
        self.perceive_environment()
    
    def perceive_environment(self):
        """Percibir entorno en rango de visión"""
        x, y = self.position
        
        for dy in range(-CFG.VISION_RANGE, CFG.VISION_RANGE + 1):
            for dx in range(-CFG.VISION_RANGE, CFG.VISION_RANGE + 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < CFG.GRID_WIDTH and 0 <= ny < CFG.GRID_HEIGHT:
                    distance = math.sqrt(dx*dx + dy*dy)
                    if distance <= CFG.VISION_RANGE:
                        terrain = self.world.get_terrain_at(nx, ny)
                        self.known_map[ny, nx] = terrain.value
                        
                        if terrain == TerrainType.OBJETIVO or (nx, ny) == self.world.goal_pos:
                            self.goal_found = True
                            self.goal_position = (nx, ny)
    
    def plan_path_to_goal(self):
        """Planificar camino hacia objetivo conocido"""
        if not self.goal_found:
            return False
        
        temp_map = self.known_map.copy()
        temp_map[temp_map == -1] = TerrainType.VACIO.value
        
        path = self.pathfinder.find_path(temp_map, self.position, self.goal_position)
        
        if path:
            self.current_path = path[1:]
            self.path_index = 0
            
            optimal_path_full = self.pathfinder.find_path(temp_map, self.initial_position, self.goal_position)
            if optimal_path_full:
                self.optimal_path = optimal_path_full
                
                total_cost = 0
                for i in range(len(optimal_path_full)):
                    px, py = optimal_path_full[i]
                    if i > 0:
                        terrain = TerrainType(temp_map[py, px])
                        cost = CFG.TERRAIN_COSTS[terrain]
                        total_cost += cost
                
                self.path_cost = total_cost
                print(f"Camino óptimo encontrado con costo total: {total_cost:.1f}")
            
            return True
        
        return False
    
    def explore_unknown(self):
        """Exploración mejorada con detección anti-ciclos"""
        # Actualizar historial
        self.last_positions.append(self.position)
        if len(self.last_positions) > 5:
            self.last_positions.pop(0)
        
        # Detectar ciclos
        if len(self.last_positions) >= 4:
            unique_positions = len(set(self.last_positions))
            if unique_positions <= 2:
                self.stuck_counter += 1
                if self.stuck_counter > 10:
                    return self.escape_strategy()
        else:
            self.stuck_counter = 0
        
        best_move = None
        best_score = -1
        
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        
        for dx, dy in directions:
            nx, ny = self.position[0] + dx, self.position[1] + dy
            
            if not (0 <= nx < CFG.GRID_WIDTH and 0 <= ny < CFG.GRID_HEIGHT):
                continue
            
            # Evitar posiciones visitadas recientemente
            if (nx, ny) in self.visited_positions[-10:]:
                continue
            
            if self.known_map[ny, nx] != -1:
                terrain = TerrainType(self.known_map[ny, nx])
                if terrain == TerrainType.OBSTACULO:
                    continue
            
            # Calcular score mejorado
            score = self.calculate_exploration_score(nx, ny)
            
            if score > best_score:
                best_score = score
                best_move = (nx, ny)
        
        if not best_move:
            return self.escape_strategy()
        
        # Ejecutar movimiento
        self.position = best_move
        self.moves_count += 1
        
        # Actualizar historial
        self.visited_positions.append(best_move)
        if len(self.visited_positions) > self.max_history:
            self.visited_positions.pop(0)
        
        return True
    
    def calculate_exploration_score(self, x, y):
        """Calcular score de exploración mejorado"""
        score = 0
        
        # Cercanía a áreas desconocidas
        for ddy in range(-2, 3):
            for ddx in range(-2, 3):
                nnx, nny = x + ddx, y + ddy
                if (0 <= nnx < CFG.GRID_WIDTH and 0 <= nny < CFG.GRID_HEIGHT and
                    self.known_map[nny, nnx] == -1):
                    score += 2
        
        # Evitar bordes
        center_x, center_y = CFG.GRID_WIDTH // 2, CFG.GRID_HEIGHT // 2
        distance_to_center = abs(x - center_x) + abs(y - center_y)
        score -= distance_to_center * 0.5
        
        # Penalizar bordes del mapa
        if x <= 1 or x >= CFG.GRID_WIDTH - 2 or y <= 1 or y >= CFG.GRID_HEIGHT - 2:
            score -= 5
        
        # Bonus por vecinos desconocidos
        unknown_neighbors = 0
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx2, ny2 = x + dx, y + dy
            if (0 <= nx2 < CFG.GRID_WIDTH and 0 <= ny2 < CFG.GRID_HEIGHT and
                self.known_map[ny2, nx2] == -1):
                unknown_neighbors += 1
        
        score += unknown_neighbors * 3
        
        return score
    
    def escape_strategy(self):
        """Estrategia de escape cuando está atrapado"""
        print("Ejecutando estrategia de escape...")
        
        self.stuck_counter = 0
        self.last_positions.clear()
        
        target = self.find_largest_unknown_area()
        
        if target:
            temp_map = self.known_map.copy()
            temp_map[temp_map == -1] = TerrainType.VACIO.value
            
            path = self.pathfinder.find_path(temp_map, self.position, target)
            if path and len(path) > 1:
                next_step = path[1]
                self.position = next_step
                self.moves_count += 1
                self.visited_positions.append(next_step)
                return True
        
        return self.random_valid_move()
    
    def find_largest_unknown_area(self):
        """Encontrar el centro del área desconocida más grande"""
        unknown_areas = []
        
        for y in range(1, CFG.GRID_HEIGHT - 1):
            for x in range(1, CFG.GRID_WIDTH - 1):
                if self.known_map[y, x] == -1:
                    unknown_neighbors = 0
                    for dy in range(-2, 3):
                        for dx in range(-2, 3):
                            nx, ny = x + dx, y + dy
                            if (0 <= nx < CFG.GRID_WIDTH and 0 <= ny < CFG.GRID_HEIGHT and
                                self.known_map[ny, nx] == -1):
                                unknown_neighbors += 1
                    
                    if unknown_neighbors > 10:
                        unknown_areas.append(((x, y), unknown_neighbors))
        
        if unknown_areas:
            best_area = max(unknown_areas, key=lambda x: x[1])
            return best_area[0]
        
        return None
    
    def random_valid_move(self):
        """Movimiento aleatorio válido como último recurso"""
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            nx, ny = self.position[0] + dx, self.position[1] + dy
            
            if (0 <= nx < CFG.GRID_WIDTH and 0 <= ny < CFG.GRID_HEIGHT):
                if self.known_map[ny, nx] == -1 or TerrainType(self.known_map[ny, nx]) != TerrainType.OBSTACULO:
                    self.position = (nx, ny)
                    self.moves_count += 1
                    return True
        
        return False
    
    def follow_path(self):
        """Seguir camino planificado"""
        if not self.current_path or self.path_index >= len(self.current_path):
            return False
        
        next_pos = self.current_path[self.path_index]
        
        terrain = TerrainType(self.known_map[next_pos[1], next_pos[0]])
        if terrain == TerrainType.OBSTACULO:
            return self.plan_path_to_goal()
        
        self.position = next_pos
        self.path_index += 1
        self.moves_count += 1
        
        if self.position == self.goal_position:
            return "OBJETIVO_ALCANZADO"
        
        return True
    
    def move_step(self):
        """Ejecutar un paso de movimiento"""
        self.perceive_environment()
        
        if self.goal_found and not self.current_path:
            self.plan_path_to_goal()
        
        if self.current_path and self.path_index < len(self.current_path):
            result = self.follow_path()
            if result == "OBJETIVO_ALCANZADO":
                return "OBJETIVO_ALCANZADO"
            elif result:
                return "SIGUIENDO_CAMINO"
            else:
                self.current_path = []
                self.path_index = 0
        
        if self.explore_unknown():
            return "EXPLORANDO"
        else:
            return "SIN_MOVIMIENTOS"
    
    def reset(self, world):
        """Reiniciar agente"""
        self.world = world
        self.position = world.agent_pos
        self.initial_position = world.agent_pos
        self.known_map = np.full((CFG.GRID_HEIGHT, CFG.GRID_WIDTH), -1, dtype=int)
        self.current_path = []
        self.optimal_path = []
        self.path_index = 0
        self.moves_count = 0
        self.goal_found = False
        self.goal_position = None
        self.path_cost = 0.0
        
        # Reiniciar variables anti-ciclos
        self.visited_positions = []
        self.stuck_counter = 0
        self.last_positions = []
        
        self.perceive_environment()
