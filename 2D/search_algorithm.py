import math
import heapq
import config

class Node:
    """Nodo para el algoritmo A*"""
    def __init__(self, x, y, g_cost=0, h_cost=0, parent=None):
        self.x = x
        self.y = y
        self.g_cost = g_cost  # Costo desde el inicio
        self.h_cost = h_cost  # Heurística
        self.f_cost = g_cost + h_cost  # Costo total
        self.parent = parent
    
    def __lt__(self, other):
        return self.f_cost < other.f_cost
    
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y
    
    def __hash__(self):
        return hash((self.x, self.y))

class AStar:
    """Implementación del algoritmo A* con planificación T+1"""
    def __init__(self):
        self.known_objects = []  # Lista de objetos conocidos
        self.current_target = None  # Objetivo actual
        self.target_history = []  # Historial de objetivos visitados
        self.path = []  # Ruta planificada
        self.path_index = 0  # Índice actual en la ruta
        self.grid_size = config.ASAR_GRID_SIZE
        
    def manhattan_distance(self, x1, y1, x2, y2):
        """Calcular distancia Manhattan (heurística admisible)"""
        return abs(x1 - x2) + abs(y1 - y2)
    
    def euclidean_distance(self, x1, y1, x2, y2):
        """Calcular distancia Euclidiana"""
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)
    
    def get_grid_position(self, x, y):
        """Convertir coordenadas del mundo a posición de cuadrícula"""
        grid_x = int(x // self.grid_size)
        grid_y = int(y // self.grid_size)
        return (grid_x, grid_y)
    
    def get_world_position(self, grid_x, grid_y):
        """Convertir posición de cuadrícula a coordenadas del mundo"""
        world_x = grid_x * self.grid_size + self.grid_size // 2
        world_y = grid_y * self.grid_size + self.grid_size // 2
        return (world_x, world_y)
    
    def is_valid_position(self, x, y):
        """Verificar si una posición es válida dentro del área de juego"""
        return (config.FRAME_START[0] <= x <= config.FRAME_END[0] and
                config.FRAME_START[1] <= y <= config.FRAME_END[1])
    
    def calculate_movement_cost(self, from_node, to_node, battery_level, robot=None):
        """Calcular el costo de movimiento entre dos nodos considerando batería y lugares visitados"""
        base_cost = self.euclidean_distance(from_node.x, from_node.y, to_node.x, to_node.y)
        
        # Factor de batería
        if config.ASAR_CONSIDER_BATTERY:
            battery_factor = 1.0
            if battery_level < config.ROBOT_LOW_BATTERY_THRESHOLD:
                battery_factor = 2.0  # Doble costo con batería baja
            elif battery_level < config.ROBOT_LOW_BATTERY_THRESHOLD * 2:
                battery_factor = 1.5  # 50% más costo con batería media-baja
            
            base_cost *= battery_factor
        
        # Penalización por lugares visitados
        if robot and config.PATH_AVOIDANCE_ENABLED:
            world_x, world_y = self.get_world_position(to_node.x, to_node.y)
            visit_penalty = robot._get_position_visit_penalty(world_x, world_y)
            base_cost += visit_penalty
        
        return base_cost
    
    def predict_future_state(self, current_pos, target_pos, steps_ahead):
        """Predecir el estado futuro considerando T+1, T+2, etc."""
        future_states = []
        
        for step in range(1, steps_ahead + 1):
            # Calcular posición intermedia hacia el objetivo
            progress = step / steps_ahead
            future_x = current_pos[0] + (target_pos[0] - current_pos[0]) * progress
            future_y = current_pos[1] + (target_pos[1] - current_pos[1]) * progress
            
            future_states.append((future_x, future_y))
        
        return future_states
    
    def enhanced_heuristic(self, node, target, battery_level, environment, robot=None):
        """Heurística mejorada que considera múltiples factores incluyendo exploración"""
        # Heurística base (distancia Manhattan)
        h_distance = self.manhattan_distance(node.x, node.y, target['x'], target['y'])
        
        # Factor de batería
        battery_factor = 1.0
        if config.ASAR_CONSIDER_BATTERY:
            if battery_level < config.ROBOT_LOW_BATTERY_THRESHOLD:
                # Si la batería está baja, penalizar objetivos lejanos
                station_x = config.CHARGING_STATION_X + config.CHARGING_STATION_SIZE // 2
                station_y = config.CHARGING_STATION_Y + config.CHARGING_STATION_SIZE // 2
                distance_to_station = self.manhattan_distance(node.x, node.y, station_x, station_y)
                battery_factor = 1.0 + (distance_to_station / 100.0)
        
        # Factor de exploración mejorado
        exploration_factor = 0
        if robot and config.PATH_AVOIDANCE_ENABLED:
            world_x, world_y = self.get_world_position(node.x, node.y)
            
            # Penalización por lugares visitados (ya incluida en movement_cost, pero también en heurística)
            visit_penalty = robot._get_position_visit_penalty(world_x, world_y) * 0.5
            
            # Bonificación por áreas no exploradas
            exploration_bonus = robot._get_exploration_bonus(world_x, world_y)
            
            exploration_factor = visit_penalty - exploration_bonus
        
        # Considerar estados futuros (T+1) con exploración
        future_penalty = 0
        if config.ASAR_FUTURE_STEPS > 0:
            current_pos = (node.x, node.y)
            target_pos = (target['x'], target['y'])
            future_states = self.predict_future_state(current_pos, target_pos, config.ASAR_FUTURE_STEPS)
            
            # Evaluar si los estados futuros son beneficiosos para exploración
            for i, future_state in enumerate(future_states):
                weight = 1.0 / (i + 1)  # Menos peso para estados más lejanos
                
                # Verificar si el estado futuro está cerca de otros objetivos
                for other_goal in environment.goals:
                    if other_goal != target:
                        future_distance = self.euclidean_distance(
                            future_state[0], future_state[1], 
                            other_goal['x'], other_goal['y']
                        )
                        if future_distance < config.VISION_RANGE:
                            future_penalty -= 10 * weight  # Bonificación por estar cerca de otros objetivos
                
                # Bonificación por explorar áreas nuevas en el futuro
                if robot:
                    future_exploration = robot._get_exploration_bonus(future_state[0], future_state[1])
                    future_penalty -= future_exploration * weight * 0.5
        
        total_heuristic = (h_distance * battery_factor + exploration_factor + future_penalty) * config.ASAR_HEURISTIC_WEIGHT
        
        return max(0, total_heuristic)  # Asegurar que no sea negativo
    
    def find_path_astar(self, start_x, start_y, target, battery_level, environment, robot=None):
        """Implementar algoritmo A* con heurística mejorada y evitación de lugares visitados"""
        start_grid = self.get_grid_position(start_x, start_y)
        target_grid = self.get_grid_position(target['x'], target['y'])
        
        # Listas para A*
        open_list = []
        closed_set = set()
        
        # Nodo inicial
        start_node = Node(start_grid[0], start_grid[1])
        start_node.h_cost = self.enhanced_heuristic(
            Node(start_x, start_y), target, battery_level, environment, robot
        )
        start_node.f_cost = start_node.g_cost + start_node.h_cost
        
        heapq.heappush(open_list, start_node)
        node_map = {start_grid: start_node}
        
        # Direcciones de movimiento (8 direcciones)
        directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]
        
        iterations = 0
        while open_list and iterations < config.ASAR_MAX_ITERATIONS:
            iterations += 1
            
            current_node = heapq.heappop(open_list)
            
            # Si llegamos al objetivo
            if (current_node.x, current_node.y) == target_grid:
                path = []
                while current_node:
                    world_pos = self.get_world_position(current_node.x, current_node.y)
                    path.append(world_pos)
                    current_node = current_node.parent
                return path[::-1]  # Invertir para obtener el camino desde inicio
            
            closed_set.add((current_node.x, current_node.y))
            
            # Explorar vecinos
            for dx, dy in directions:
                neighbor_x = current_node.x + dx
                neighbor_y = current_node.y + dy
                neighbor_pos = (neighbor_x, neighbor_y)
                
                # Verificar límites
                world_x, world_y = self.get_world_position(neighbor_x, neighbor_y)
                if not self.is_valid_position(world_x, world_y):
                    continue
                
                if neighbor_pos in closed_set:
                    continue
                
                # Calcular costos (ahora incluye penalización por lugares visitados)
                movement_cost = self.calculate_movement_cost(
                    current_node, Node(neighbor_x, neighbor_y), battery_level, robot
                )
                tentative_g_cost = current_node.g_cost + movement_cost
                
                # Crear o actualizar nodo vecino
                if neighbor_pos not in node_map:
                    neighbor_node = Node(neighbor_x, neighbor_y)
                    neighbor_node.g_cost = tentative_g_cost
                    neighbor_node.h_cost = self.enhanced_heuristic(
                        Node(world_x, world_y), target, battery_level, environment, robot
                    )
                    neighbor_node.f_cost = neighbor_node.g_cost + neighbor_node.h_cost
                    neighbor_node.parent = current_node
                    
                    node_map[neighbor_pos] = neighbor_node
                    heapq.heappush(open_list, neighbor_node)
                else:
                    neighbor_node = node_map[neighbor_pos]
                    if tentative_g_cost < neighbor_node.g_cost:
                        neighbor_node.g_cost = tentative_g_cost
                        neighbor_node.f_cost = neighbor_node.g_cost + neighbor_node.h_cost
                        neighbor_node.parent = current_node
        
        return []  # No se encontró camino
    
    def update_known_objects(self, robot_x, robot_y, environment):
        """Actualizar lista de objetos conocidos basado en el rango de visión"""
        for goal in environment.goals:
            distance = self.euclidean_distance(robot_x, robot_y, goal['x'], goal['y'])
            
            if distance <= config.VISION_RANGE:
                if goal not in self.known_objects:
                    self.known_objects.append(goal)
        
        # Limpiar objetos que ya no existen
        self.known_objects = [obj for obj in self.known_objects if obj in environment.goals]
    
    def select_best_target(self, robot_x, robot_y, battery_level, environment, robot=None):
        """Seleccionar el mejor objetivo usando evaluación heurística y exploración"""
        if not self.known_objects:
            return None
        
        best_target = None
        best_score = float('inf')
        
        for obj in self.known_objects:
            # Calcular score considerando distancia, heurística y exploración
            distance = self.euclidean_distance(robot_x, robot_y, obj['x'], obj['y'])
            heuristic_score = self.enhanced_heuristic(
                Node(robot_x, robot_y), obj, battery_level, environment, robot
            )
            
            # Factor de exploración: penalizar objetivos en áreas ya muy visitadas
            exploration_penalty = 0
            if robot and config.PATH_AVOIDANCE_ENABLED:
                exploration_penalty = robot._get_position_visit_penalty(obj['x'], obj['y']) * 0.3
            
            # Score combinado (menor es mejor)
            combined_score = distance + heuristic_score + exploration_penalty
            
            if combined_score < best_score:
                best_score = combined_score
                best_target = obj
        
        return best_target
    
    def get_next_target(self, robot_x, robot_y, environment, battery_level, robot=None):
        """Obtener el siguiente objetivo usando A* con planificación T+1"""
        # Actualizar objetos conocidos
        self.update_known_objects(robot_x, robot_y, environment)
        
        if not self.known_objects:
            return None
        
        # SELECCIÓN DINÁMICA DE OBJETIVOS
        # Verificar si hay un objetivo significativamente más cercano
        current_target_distance = float('inf')
        if self.current_target:
            current_target_distance = self.euclidean_distance(
                robot_x, robot_y, self.current_target['x'], self.current_target['y']
            )
        
        # Buscar objetivo más cercano disponible
        closest_target = None
        closest_distance = float('inf')
        for obj in self.known_objects:
            distance = self.euclidean_distance(robot_x, robot_y, obj['x'], obj['y'])
            if distance < closest_distance:
                closest_distance = distance
                closest_target = obj
        
        # CAMBIAR objetivo si hay uno significativamente más cercano (30% más cerca)
        should_change_target = (
            self.current_target is None or 
            self.current_target not in self.known_objects or
            self.has_reached_target(robot_x, robot_y) or
            self.path_index >= len(self.path) or
            (closest_target and closest_distance < current_target_distance * 0.7)  # 30% más cercano
        )
        
        if should_change_target:
            # Seleccionar nuevo objetivo (priorizar el más cercano)
            self.current_target = closest_target if closest_target else self.select_best_target(robot_x, robot_y, battery_level, environment, robot)
            
            if self.current_target:
                # Calcular nueva ruta con A* (pasando el robot para evitación)
                self.path = self.find_path_astar(
                    robot_x, robot_y, self.current_target, battery_level, environment, robot
                )
                self.path_index = 0
        
        return self.current_target
    
    def get_direction_to_target(self, robot_x, robot_y):
        """Obtener la dirección siguiendo la ruta planificada por A*"""
        if not self.path or self.path_index >= len(self.path):
            return None
        
        # Obtener próximo punto en la ruta
        next_point = self.path[self.path_index]
        
        # Verificar si llegamos al punto actual de la ruta
        distance_to_next = self.euclidean_distance(robot_x, robot_y, next_point[0], next_point[1])
        
        if distance_to_next <= config.TARGET_REACHED_DISTANCE:
            self.path_index += 1
            if self.path_index < len(self.path):
                next_point = self.path[self.path_index]
            else:
                return None
        
        # Calcular dirección hacia el próximo punto
        dx = next_point[0] - robot_x
        dy = next_point[1] - robot_y
        
        # Determinar dirección (4 direcciones principales)
        if abs(dx) > abs(dy):
            return 0 if dx > 0 else 2  # Derecha o Izquierda
        else:
            return 1 if dy > 0 else 3  # Abajo o Arriba
    
    def has_reached_target(self, robot_x, robot_y):
        """Verificar si el robot ha llegado al objetivo actual"""
        if self.current_target is None:
            return True
        
        distance = self.euclidean_distance(robot_x, robot_y, self.current_target['x'], self.current_target['y'])
        return distance <= config.TARGET_REACHED_DISTANCE
    
    def clear_target(self):
        """Limpiar el objetivo actual (cuando se recoge)"""
        if self.current_target:
            self.target_history.append(self.current_target)
            self.current_target = None
            self.path = []
            self.path_index = 0
    
    def reset(self):
        """Reiniciar el algoritmo de búsqueda"""
        self.known_objects.clear()
        self.current_target = None
        self.target_history.clear()
        self.path = []
        self.path_index = 0
    
    def get_stats(self):
        """Obtener estadísticas del algoritmo"""
        return {
            'known_objects': len(self.known_objects),
            'has_target': self.current_target is not None,
            'targets_visited': len(self.target_history),
            'path_length': len(self.path),
            'path_progress': f"{self.path_index}/{len(self.path)}"
        }
