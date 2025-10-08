"""
=================================================================
ALGORITMOS DE PATHFINDING PARA MUNDO DISCRETO
Implementación del algoritmo A* y estructura Node
=================================================================
"""

import heapq
import numpy as np
from typing import List, Tuple
from discrete_config import CFG, TerrainType

# =====================
# NODO PARA A*
# =====================

class Node:
    def __init__(self, x: int, y: int, g: float = 0, h: float = 0, parent=None):
        self.x = x
        self.y = y
        self.g = g  # Costo desde el inicio
        self.h = h  # Heurística
        self.f = g + h  # Costo total
        self.parent = parent
    
    def __lt__(self, other):
        return self.f < other.f
    
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y
    
    def __hash__(self):
        return hash((self.x, self.y))

# =====================
# ALGORITMO A*
# =====================

class AStarPathfinder:
    def __init__(self):
        self.path = []
        self.explored_nodes = set()
    
    def manhattan_distance(self, x1: int, y1: int, x2: int, y2: int) -> float:
        """Distancia Manhattan como heurística"""
        return abs(x1 - x2) + abs(y1 - y2)
    
    def get_neighbors(self, x: int, y: int) -> List[Tuple[int, int]]:
        """Obtener vecinos válidos (4-conectividad)"""
        neighbors = []
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # Arriba, Derecha, Abajo, Izquierda
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < CFG.GRID_WIDTH and 0 <= ny < CFG.GRID_HEIGHT:
                neighbors.append((nx, ny))
        
        return neighbors
    
    def find_path(self, world_map: np.ndarray, start: Tuple[int, int], 
                  goal: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Encontrar camino usando A*"""
        self.explored_nodes.clear()
        
        start_node = Node(start[0], start[1], 0, 
                         self.manhattan_distance(start[0], start[1], goal[0], goal[1]))
        
        open_list = [start_node]
        closed_set = set()
        node_map = {start: start_node}
        
        while open_list:
            # Obtener nodo con menor f
            current = heapq.heappop(open_list)
            current_pos = (current.x, current.y)
            
            self.explored_nodes.add(current_pos)
            
            # ¿Llegamos al objetivo?
            if current_pos == goal:
                path = []
                while current:
                    path.append((current.x, current.y))
                    current = current.parent
                return path[::-1]  # Invertir para obtener camino desde inicio
            
            closed_set.add(current_pos)
            
            # Explorar vecinos
            for nx, ny in self.get_neighbors(current.x, current.y):
                neighbor_pos = (nx, ny)
                
                if neighbor_pos in closed_set:
                    continue
                
                # Obtener costo del terreno
                terrain = TerrainType(world_map[ny, nx])
                terrain_cost = CFG.TERRAIN_COSTS[terrain]
                
                # Saltar si es obstáculo
                if terrain_cost == float('inf'):
                    continue
                
                tentative_g = current.g + terrain_cost
                
                if neighbor_pos not in node_map:
                    h = self.manhattan_distance(nx, ny, goal[0], goal[1]) * CFG.HEURISTIC_WEIGHT
                    neighbor = Node(nx, ny, tentative_g, h, current)
                    node_map[neighbor_pos] = neighbor
                    heapq.heappush(open_list, neighbor)
                else:
                    neighbor = node_map[neighbor_pos]
                    if tentative_g < neighbor.g:
                        neighbor.g = tentative_g
                        neighbor.f = neighbor.g + neighbor.h
                        neighbor.parent = current
                        if neighbor not in open_list:
                            heapq.heappush(open_list, neighbor)
        
        return []  # No se encontró camino