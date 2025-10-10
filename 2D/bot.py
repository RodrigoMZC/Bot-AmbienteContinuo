import pygame as pg
import random
import math
import time
import config
from search_algorithm import ASARPathfinder


class Bot:
    """Robot autónomo con inteligencia artificial para navegación y recolección"""
    
    def __init__(self, x, y):
        """Inicializar el robot en la posición especificada"""
        # Propiedades físicas
        self.x = x
        self.y = y
        self.width = config.ROBOT_SIZE
        self.height = config.ROBOT_SIZE
        self.speed = config.ROBOT_SPEED
        
        # Sistema de movimiento optimizado
        self._setup_movement_system()
        
        # Apariencia visual
        self._setup_appearance()
        
        # Sistemas del robot
        self._setup_battery_system()
        self._setup_collection_system()
        self._setup_ai_system()
        
        # Configurar límites del área de juego
        self._setup_boundaries()
    
    def _setup_movement_system(self):
        """Configurar el sistema de movimiento en 4 direcciones"""
        # Direcciones: 0=derecha, 1=abajo, 2=izquierda, 3=arriba
        self.directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        self.current_direction = random.randint(0, 3)
        
        # Sistema anti-rebote
        self.direction_history = []  # Historial de direcciones recientes
        self.stuck_counter = 0       # Contador de veces que no puede moverse
        
        # Sistema de evitación de obstáculos
        self.obstacle_avoidance_mode = False
        self.obstacle_direction = None
        self.avoidance_steps = 0
        self.max_avoidance_steps = 10
    
    def _setup_appearance(self):
        """Configurar la apariencia visual del robot"""
        self.color = config.ROBOT_COLOR
        self.contorno_color = config.ROBOT_CONTORNO_COLOR
        self.contorno_width = 2
    
    def _setup_battery_system(self):
        """Configurar el sistema de batería"""
        self.battery = config.ROBOT_BATTERY_MAX
        self.is_charging = False
        self.needs_charging = False
    
    def _setup_collection_system(self):
        """Configurar el sistema de recolección"""
        self.is_collecting = False
        self.collection_timer = 0
        self.collecting_goal = None
        self.collected_count = 0
        self.interrupted_collection = None
    
    def _setup_ai_system(self):
        """Configurar el sistema de inteligencia artificial"""
        self.search_algorithm = ASARPathfinder()
        self.search_mode = config.SEARCH_MODE
        
        # Planificación T+1
        self.future_states = []  # Estados futuros planificados
        self.decision_history = []  # Historial de decisiones
        self.prediction_horizon = config.ASAR_FUTURE_STEPS
        
        # Sistema de rastreo de camino
        self._setup_path_tracking()
    
    def _setup_path_tracking(self):
        """Configurar el sistema de rastreo de camino"""
        self.path_history = []  # Historial completo del camino
        self.visited_positions = {}  # Mapa de posiciones visitadas con timestamps
        self.visited_grid = {}  # Grid de posiciones visitadas para optimización
        self.last_position = (self.x, self.y)  # Última posición para detectar movimiento
    
    def _setup_boundaries(self):
        """Configurar los límites del área de juego"""
        self.frame_left = config.FRAME_START[0]
        self.frame_top = config.FRAME_START[1]
        self.frame_right = config.FRAME_END[0]
        self.frame_bottom = config.FRAME_END[1]
    
    
    def _predict_future_states(self, environment):
        """Predecir estados futuros (T+1, T+2, T+3) para toma de decisiones"""
        self.future_states = []
        
        # Estado actual
        current_state = {
            'x': self.x,
            'y': self.y,
            'battery': self.battery,
            'collecting': self.is_collecting,
            'needs_charging': self.needs_charging
        }
        
        # Simular estados futuros
        for step in range(1, self.prediction_horizon + 1):
            future_state = self._simulate_future_state(current_state, step, environment)
            self.future_states.append(future_state)
            current_state = future_state  # El siguiente step usa el estado anterior
        
        return self.future_states
    
    def _simulate_future_state(self, current_state, steps_ahead, environment):
        """Simular un estado futuro específico"""
        # Copiar estado actual
        future_state = current_state.copy()
        
        # Predecir consumo de batería
        battery_drain = config.ROBOT_BATTERY_DRAIN * steps_ahead
        if current_state['collecting']:
            battery_drain += config.ROBOT_BATTERY_DRAIN_COLLECTING * steps_ahead
        
        future_state['battery'] = max(0, current_state['battery'] - battery_drain)
        
        # Predecir si necesitará carga
        future_state['needs_charging'] = future_state['battery'] <= config.ROBOT_LOW_BATTERY_THRESHOLD
        
        # Predecir posición futura basada en el objetivo actual
        if self.search_algorithm.current_target and not current_state['needs_charging']:
            target = self.search_algorithm.current_target
            dx = target['x'] - current_state['x']
            dy = target['y'] - current_state['y']
            
            # Normalizar y multiplicar por velocidad y pasos
            distance = math.sqrt(dx**2 + dy**2)
            if distance > 0:
                move_distance = self.speed * steps_ahead
                if move_distance >= distance:
                    future_state['x'] = target['x']
                    future_state['y'] = target['y']
                    future_state['collecting'] = True
                else:
                    future_state['x'] = current_state['x'] + (dx / distance) * move_distance
                    future_state['y'] = current_state['y'] + (dy / distance) * move_distance
        
        return future_state
    
    def _evaluate_decision_quality(self, decision, environment):
        """Evaluar la calidad de una decisión considerando estados futuros T+1"""
        if not self.future_states:
            return 0.5  # Neutral si no hay predicciones
        
        score = 0.0
        
        # Evaluar cada estado futuro
        for i, future_state in enumerate(self.future_states):
            weight = 1.0 / (i + 1)  # Dar más peso a estados cercanos
            
            # Evaluar batería futura
            if future_state['battery'] > config.ROBOT_LOW_BATTERY_THRESHOLD:
                score += 0.3 * weight
            
            # Evaluar progreso hacia objetivos
            if future_state['collecting']:
                score += 0.4 * weight
            elif self.search_algorithm.current_target:
                target = self.search_algorithm.current_target
                distance = math.sqrt(
                    (future_state['x'] - target['x'])**2 + 
                    (future_state['y'] - target['y'])**2
                )
                # Puntuación inversamente proporcional a la distancia
                score += (0.3 * weight) / (1 + distance / 100)
            
            # Penalizar necesidad de carga urgente
            if future_state['needs_charging']:
                score -= 0.2 * weight
        
        return max(0.0, min(1.0, score))  # Normalizar entre 0 y 1
    
    def _make_intelligent_decision(self, environment):
        """Tomar decisión inteligente considerando T+1"""
        # Predecir estados futuros
        self._predict_future_states(environment)
        
        # Evaluar la calidad de continuar con la acción actual
        current_decision = {
            'action': 'continue',
            'target': self.search_algorithm.current_target
        }
        
        decision_quality = self._evaluate_decision_quality(current_decision, environment)
        
        # Guardar decisión en historial
        self.decision_history.append({
            'timestamp': time.time(),
            'decision': current_decision,
            'quality': decision_quality,
            'battery': self.battery,
            'position': (self.x, self.y)
        })
        
        # Mantener historial limitado
        if len(self.decision_history) > 10:
            self.decision_history.pop(0)
        
        return decision_quality > 0.6  # Umbral para considerar buena decisión
    
    def _update_path_tracking(self):
        """Actualizar el rastreo del camino del robot"""
        if not config.PATH_TRACKING_ENABLED:
            return
        
        current_pos = (self.x, self.y)
        
        # Solo actualizar si el robot se ha movido significativamente
        if self._has_moved_significantly(current_pos):
            self._add_to_path_history(current_pos)
            self._update_visited_positions_if_enabled(current_pos)
            self.last_position = current_pos
    
    def _has_moved_significantly(self, current_pos):
        """Verificar si el robot se ha movido lo suficiente para registrar"""
        if not self.last_position:
            return True
        
        distance = math.sqrt(
            (current_pos[0] - self.last_position[0])**2 + 
            (current_pos[1] - self.last_position[1])**2
        )
        return distance > 3  # Evitar ruido de pequeños movimientos
    
    def _add_to_path_history(self, current_pos):
        """Agregar posición actual al historial del camino"""
        self.path_history.append({
            'x': current_pos[0],
            'y': current_pos[1],
            'timestamp': time.time(),
            'battery': self.battery,
            'collecting': self.is_collecting
        })
        # Nota: Sin límites - camino completamente permanente
    
    def _update_visited_positions_if_enabled(self, current_pos):
        """Actualizar posiciones visitadas si está habilitado"""
        if config.PATH_AVOIDANCE_ENABLED:
            self._update_visited_positions(current_pos, time.time())
    
    def _update_visited_positions(self, position, timestamp):
        """Actualizar el mapa de posiciones visitadas"""
        # Convertir a grid para optimización
        grid_x = int(position[0] // config.VISITED_GRID_SIZE)
        grid_y = int(position[1] // config.VISITED_GRID_SIZE)
        grid_key = (grid_x, grid_y)
        
        # Agregar o actualizar posición visitada
        self.visited_positions[position] = timestamp
        
        # Actualizar grid de visitados
        if grid_key not in self.visited_grid:
            self.visited_grid[grid_key] = []
        
        self.visited_grid[grid_key].append({
            'position': position,
            'timestamp': timestamp
        })
        
        # Limpiar posiciones antiguas
        self._cleanup_old_visited_positions(timestamp)
    
    def _cleanup_old_visited_positions(self, current_time):
        """Limpiar posiciones visitadas que ya son demasiado antiguas"""
        cutoff_time = current_time - config.VISITED_DECAY_TIME
        
        # Limpiar posiciones visitadas
        positions_to_remove = []
        for pos, timestamp in self.visited_positions.items():
            if timestamp < cutoff_time:
                positions_to_remove.append(pos)
        
        for pos in positions_to_remove:
            del self.visited_positions[pos]
        
        # Limpiar grid
        for grid_key in list(self.visited_grid.keys()):
            grid_positions = self.visited_grid[grid_key]
            valid_positions = [
                entry for entry in grid_positions 
                if entry['timestamp'] >= cutoff_time
            ]
            
            if valid_positions:
                self.visited_grid[grid_key] = valid_positions
            else:
                del self.visited_grid[grid_key]
    
    def _get_position_visit_penalty(self, x, y):
        """Obtener penalización por haber visitado una posición"""
        if not config.PATH_AVOIDANCE_ENABLED:
            return 0.0
        
        current_time = time.time()
        penalty = 0.0
        visit_count = 0
        
        # Verificar en un radio alrededor de la posición
        check_radius = config.VISITED_GRID_SIZE * 2.0  # Radio más amplio
        
        for (pos_x, pos_y), timestamp in self.visited_positions.items():
            distance = math.sqrt((x - pos_x)**2 + (y - pos_y)**2)
            
            if distance <= check_radius:
                visit_count += 1
                # Calcular penalización basada en tiempo transcurrido
                time_elapsed = current_time - timestamp
                time_factor = max(0.1, 1 - (time_elapsed / config.VISITED_DECAY_TIME))  # Mínimo 0.1
                distance_factor = max(0.1, 1 - (distance / check_radius))
                
                # Penalización base
                position_penalty = config.VISITED_PENALTY_FACTOR * time_factor * distance_factor
                
                # Penalización extra por densidad de visitas
                if visit_count > 1:
                    density_penalty = (visit_count - 1) * 0.5
                    position_penalty *= (1 + density_penalty)
                
                penalty += position_penalty
        
        # Penalización extra por estar cerca de bordes si ya se visitaron
        if visit_count > 0:
            border_penalty = self._get_border_penalty(x, y)
            penalty += border_penalty
        
        # Bonificación por explorar áreas completamente nuevas
        if visit_count == 0:
            unexplored_bonus = self._get_exploration_bonus(x, y)
            penalty -= unexplored_bonus  # Bonus negativo (reduce el costo)
        
        return max(0.0, penalty)
    
    def _get_border_penalty(self, x, y):
        """Calcular penalización por estar cerca de bordes ya explorados"""
        border_distance = min(
            x - self.frame_left,
            y - self.frame_top,
            self.frame_right - x,
            self.frame_bottom - y
        )
        
        # Si está cerca del borde (menos de 50 píxeles)
        if border_distance < 50:
            # Verificar si hay visitas cerca de este borde
            nearby_visits = 0
            check_radius = 40
            
            for (pos_x, pos_y) in self.visited_positions.keys():
                if math.sqrt((x - pos_x)**2 + (y - pos_y)**2) <= check_radius:
                    nearby_visits += 1
            
            if nearby_visits > 0:
                # Más penalización cuanto más cerca del borde y más visitas
                border_factor = (50 - border_distance) / 50.0
                visit_factor = min(nearby_visits / 5.0, 1.0)
                return config.BORDER_PENALTY_FACTOR * border_factor * visit_factor
        
        return 0.0
    
    def _get_exploration_bonus(self, x, y):
        """Calcular bonificación por explorar áreas nuevas"""
        # Verificar qué tan lejos está de cualquier posición visitada
        min_distance_to_visited = float('inf')
        
        for (pos_x, pos_y) in self.visited_positions.keys():
            distance = math.sqrt((x - pos_x)**2 + (y - pos_y)**2)
            min_distance_to_visited = min(min_distance_to_visited, distance)
        
        # Si está lejos de cualquier lugar visitado, dar bonificación
        if min_distance_to_visited > config.VISITED_GRID_SIZE * 2:
            exploration_factor = min(min_distance_to_visited / 100.0, 1.0)
            return config.EXPLORATION_BONUS * exploration_factor
        
        return 0.0
    
    def update(self, environment, escaping_objects=None):
        """Actualizar el estado del robot"""
        # Guardar referencia al environment y objetos fugitivos
        self.current_environment = environment
        self.escaping_objects = escaping_objects
        
        # Actualizar rastreo de camino
        self._update_path_tracking()
        
        # Verificaciones básicas
        if not self._basic_checks(environment):
            return
        
        # Procesamiento por prioridad
        if self._handle_charging_behavior():
            return
            
        if self._handle_battery_management(environment):
            return
            
        if self._handle_interrupted_collection(environment):
            return
            
        if self._handle_collection_process(environment):
            return
        
        # Movimiento normal (búsqueda inteligente o aleatorio)
        self._handle_movement(environment)
    
    def _basic_checks(self, environment):
        """Realizar verificaciones básicas antes de procesar"""
        # Verificar estado de carga
        self._check_charging_station()
        
        # Verificar batería crítica
        if self.battery <= 0:
            return False
            
        return True
    
    def _handle_charging_behavior(self):
        """Manejar el comportamiento de carga"""
        if self.is_charging and self.battery < config.ROBOT_BATTERY_MAX:
            self.battery = min(config.ROBOT_BATTERY_MAX, self.battery + config.CHARGING_RATE)
            return True
        return False
    
    def _handle_battery_management(self, environment):
        """Gestionar el sistema de batería"""
        # Verificar si necesita cargar
        if self.battery <= config.ROBOT_LOW_BATTERY_THRESHOLD and not self.is_charging:
            if not self.needs_charging:
                self.needs_charging = True
                self._interrupt_collection_for_charging()
        elif self.battery >= config.ROBOT_BATTERY_MAX * 0.9:
            self.needs_charging = False
        
        # Si necesita cargar, ir a la estación con prioridad alta
        if self.needs_charging:
            success = self._move_to_charging_station()
            self._consume_battery(config.ROBOT_BATTERY_DRAIN)
            
            # Si no pudo moverse hacia la estación, incrementar contador de intentos fallidos
            if not success:
                self.charging_blocked_counter = getattr(self, 'charging_blocked_counter', 0) + 1
                
                # Si está bloqueado por mucho tiempo, usar navegación de emergencia
                if self.charging_blocked_counter > 5:
                    self._emergency_charging_navigation()
                    self.charging_blocked_counter = 0
            else:
                self.charging_blocked_counter = 0
            
            return True
            
        return False
    
    def _interrupt_collection_for_charging(self):
        """Interrumpir recolección actual para ir a cargar"""
        if self.is_collecting and self.collecting_goal:
            self.interrupted_collection = {
                'goal': self.collecting_goal,
                'timer': self.collection_timer
            }
            self._reset_collection_state()
    
    def _handle_interrupted_collection(self, environment):
        """Manejar la reanudación de recolección interrumpida"""
        if not self.interrupted_collection or self.needs_charging:
            return False
        
        interrupted_obj = self.interrupted_collection['goal']
        
        # Verificar que el objeto aún existe
        if interrupted_obj not in environment.goals:
            self.interrupted_collection = None
            return False
        
        distance = self._calculate_distance(self.x, self.y, interrupted_obj['x'], interrupted_obj['y'])
        
        if distance <= config.COLLECTION_DISTANCE:
            # Reanudar recolección
            self.is_collecting = True
            self.collecting_goal = interrupted_obj
            self.collection_timer = self.interrupted_collection['timer']
            self.interrupted_collection = None
        else:
            # Moverse hacia el objeto interrumpido
            self._move_to_position(interrupted_obj['x'], interrupted_obj['y'])
            self._consume_battery(config.ROBOT_BATTERY_DRAIN)
        
        return True
    
    def _handle_collection_process(self, environment):
        """Manejar el proceso de recolección"""
        # Verificar si puede empezar a recoger
        if not self.is_collecting:
            self._check_collection_start(environment)
        
        if not self.is_collecting:
            return False
        
        # Procesar recolección
        self.collection_timer += 1/config.FPS
        self._consume_battery(config.ROBOT_BATTERY_DRAIN + config.ROBOT_BATTERY_DRAIN_COLLECTING)
        
        # Completar recolección si es tiempo
        if self.collection_timer >= config.COLLECTION_TIME:
            self._complete_collection(environment)
        
        return True
    
    def _handle_movement(self, environment):
        """Manejar el movimiento del robot con planificación T+1"""
        # Verificar recolección nuevamente
        if not self.is_collecting:
            self._check_collection_start(environment)
        
        if self.is_collecting:
            return
        
        # NUEVA LÓGICA: Perseguir objetos fugitivos si existen
        if self.escaping_objects and self._try_pursue_escaping_objects():
            return
        
        # Tomar decisión inteligente considerando T+1
        if self.search_mode:
            good_decision = self._make_intelligent_decision(environment)
            
            if good_decision and self._try_intelligent_movement(environment):
                return
            else:
                # Si la decisión no es buena, recalcular estrategia
                self.search_algorithm.clear_target()
                if self._try_intelligent_movement(environment):
                    return
        
        # Movimiento aleatorio como respaldo
        self._try_random_movement()
    
    def _try_pursue_escaping_objects(self):
        """Intentar perseguir objetos fugitivos - SELECCIÓN DINÁMICA DEL MÁS CERCANO"""
        if not self.escaping_objects or not self.escaping_objects.objects:
            return False
        
        # SIEMPRE buscar el objeto más cercano (cambio dinámico de objetivo)
        nearest_obj = None
        min_distance = float('inf')
        
        for obj in self.escaping_objects.objects:
            distance = self._calculate_distance(self.x, self.y, obj.x, obj.y)
            
            # Priorizar objetos que están escapando, pero considerar TODOS los cercanos
            priority_distance = distance
            if obj.is_escaping:
                priority_distance *= 0.7  # Dar algo de prioridad a objetos que están escapando
            
            # CAMBIO DINÁMICO: Siempre seleccionar el más cercano disponible
            if priority_distance < min_distance and distance < config.VISION_RANGE:
                min_distance = distance
                nearest_obj = obj
        
        if nearest_obj and min_distance < config.VISION_RANGE:
            # Calcular dirección hacia el objeto más cercano (puede cambiar cada frame)
            dx = nearest_obj.x - self.x
            dy = nearest_obj.y - self.y
            
            # Determinar dirección principal (4 direcciones)
            if abs(dx) > abs(dy):
                # Movimiento horizontal prioritario
                if dx > 0:
                    target_direction = 0  # derecha
                else:
                    target_direction = 2  # izquierda
            else:
                # Movimiento vertical prioritario
                if dy > 0:
                    target_direction = 1  # abajo
                else:
                    target_direction = 3  # arriba
            
            # Intentar mover en esa dirección
            self.current_direction = target_direction
            if self._try_move():
                self._consume_battery(config.ROBOT_BATTERY_DRAIN)
                return True
        
        return False
    
    # ===============================
    # MÉTODOS AUXILIARES OPTIMIZADOS
    # ===============================
    
    def _calculate_distance(self, x1, y1, x2, y2):
        """Calcular distancia euclidiana entre dos puntos"""
        return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
    
    def _get_charging_station_center(self):
        """Obtener coordenadas del centro de la estación de carga"""
        return (
            config.CHARGING_STATION_X + config.CHARGING_STATION_SIZE // 2,
            config.CHARGING_STATION_Y + config.CHARGING_STATION_SIZE // 2
        )
    
    def _consume_battery(self, amount):
        """Consumir batería de forma segura"""
        self.battery = max(0, self.battery - amount)
    
    def _reset_collection_state(self):
        """Resetear el estado de recolección"""
        self.is_collecting = False
        self.collection_timer = 0
        self.collecting_goal = None
    
    def _try_intelligent_movement(self, environment):
        """MOVIMIENTO INTELIGENTE CON DETECCIÓN DE BLOQUEOS Y EVITACIÓN DE OBSTÁCULOS"""
        # ESTRATEGIA ANTI-BORDEADO: Si está muy cerca de bordes, ir al centro
        if self._is_too_close_to_borders():
            if self._try_move_towards_center():
                self._consume_battery(config.ROBOT_BATTERY_DRAIN)
                return True
        
        # Verificar si está en modo de evitación de obstáculos
        if self._is_in_obstacle_avoidance_mode():
            if self._update_obstacle_avoidance():
                # Continuar con movimiento de rodeo
                if self._try_move():
                    self._consume_battery(config.ROBOT_BATTERY_DRAIN)
                    return True
                else:
                    # Si no puede continuar el rodeo, salir del modo
                    self._exit_obstacle_avoidance_mode()
        
        # Obtener objetivo usando búsqueda simplificada
        target = self.search_algorithm.get_next_target(
            self.x, self.y, environment
        )
        
        if not target:
            # Sin objetivo: movimiento simple hacia el centro
            return self._try_simple_center_movement()
        
        # Con objetivo: usar dirección DIRECTA
        target_direction = self.search_algorithm.get_direction_to_target(self.x, self.y)
        
        if target_direction is not None:
            self.current_direction = target_direction
            
            # Intentar moverse en esa dirección
            if self._try_move():
                self._consume_battery(config.ROBOT_BATTERY_DRAIN)
                return True
            else:
                # Si no puede moverse, probar direcciones alternativas
                return self._try_alternative_directions(target_direction)
        
        # Si no hay dirección válida, explorar
        return self._try_simple_center_movement()
    
    def _try_alternative_directions(self, blocked_direction):
        """Intentar direcciones alternativas con estrategia de rodeo de obstáculos"""
        # NUEVA ESTRATEGIA: Navegación con rodeo (wall-following)
        
        # Primero intentar direcciones perpendiculares (rodear el obstáculo)
        perpendicular_directions = [
            (blocked_direction + 1) % 4,  # 90 grados sentido horario
            (blocked_direction + 3) % 4   # 90 grados sentido antihorario
        ]
        
        # Probar direcciones perpendiculares primero
        for direction in perpendicular_directions:
            self.current_direction = direction
            if self._can_move_in_direction(direction):
                if self._try_move():
                    self._consume_battery(config.ROBOT_BATTERY_DRAIN)
                    # Iniciar modo "rodeo" para bordear el obstáculo
                    self._start_obstacle_avoidance_mode(blocked_direction)
                    return True
        
        # Si las perpendiculares no funcionan, intentar retroceder
        backward_direction = (blocked_direction + 2) % 4
        self.current_direction = backward_direction
        if self._can_move_in_direction(backward_direction):
            if self._try_move():
                self._consume_battery(config.ROBOT_BATTERY_DRAIN)
                return True
        
        # Como último recurso, usar la lógica de escape de emergencia
        self._emergency_escape_sequence()
        return self._try_move()

    def _start_obstacle_avoidance_mode(self, blocked_direction):
        """Iniciar modo de evitación de obstáculos"""
        # Guardar información del obstáculo encontrado
        self.obstacle_avoidance_mode = True
        self.obstacle_direction = blocked_direction
        self.avoidance_steps = 0
        self.max_avoidance_steps = 10  # Máximo 10 pasos de rodeo

    def _is_in_obstacle_avoidance_mode(self):
        """Verificar si está en modo de evitación de obstáculos"""
        return getattr(self, 'obstacle_avoidance_mode', False)

    def _update_obstacle_avoidance(self):
        """Actualizar el modo de evitación de obstáculos"""
        if not self._is_in_obstacle_avoidance_mode():
            return False
        
        self.avoidance_steps += 1
        
        # Si ha dado muchos pasos de rodeo, salir del modo
        if self.avoidance_steps >= self.max_avoidance_steps:
            self._exit_obstacle_avoidance_mode()
            return False
        
        # Si tiene un objetivo específico (como estación de carga), verificar si puede ir directo
        if hasattr(self, 'avoidance_target_x') and hasattr(self, 'avoidance_target_y'):
            direct_direction = self._get_direction_to_position(
                self.avoidance_target_x, self.avoidance_target_y
            )
            if direct_direction is not None and self._can_move_in_direction(direct_direction):
                # Puede ir directo al objetivo, salir del modo de rodeo
                self.current_direction = direct_direction
                self._exit_obstacle_avoidance_mode()
                return False
        
        # Intentar volver a la dirección original si ya no está bloqueada
        elif self._can_move_in_direction(self.obstacle_direction):
            self._exit_obstacle_avoidance_mode()
            return False
        
        return True

    def _exit_obstacle_avoidance_mode(self):
        """Salir del modo de evitación de obstáculos"""
        self.obstacle_avoidance_mode = False
        self.obstacle_direction = None
        self.avoidance_steps = 0
        # Limpiar objetivo específico si existe
        if hasattr(self, 'avoidance_target_x'):
            delattr(self, 'avoidance_target_x')
        if hasattr(self, 'avoidance_target_y'):
            delattr(self, 'avoidance_target_y')
    
    def _try_simple_center_movement(self):
        """Movimiento simple y directo hacia el centro - SIN patrones erráticos"""
        center_x = (config.FRAME_START[0] + config.FRAME_END[0]) / 2
        center_y = (config.FRAME_START[1] + config.FRAME_END[1]) / 2
        
        # Crear objetivo persistente hacia el centro
        if not hasattr(self, '_simple_exploration_target'):
            self._simple_exploration_target = {'x': center_x, 'y': center_y}
        
        # Verificar si está cerca del centro
        distance_to_center = math.sqrt(
            (self.x - center_x)**2 + (self.y - center_y)**2
        )
        
        # Si está cerca del centro, crear nuevo objetivo en área central
        if distance_to_center < 50:
            # Alternar entre esquinas del área central para exploración sistemática
            if not hasattr(self, '_exploration_corner'):
                self._exploration_corner = 0
            
            corners = [
                (center_x - 80, center_y - 60),  # Superior izquierda
                (center_x + 80, center_y - 60),  # Superior derecha  
                (center_x + 80, center_y + 60),  # Inferior derecha
                (center_x - 80, center_y + 60),  # Inferior izquierda
            ]
            
            corner = corners[self._exploration_corner % 4]
            self._simple_exploration_target = {'x': corner[0], 'y': corner[1]}
            self._exploration_corner += 1
        
        # Calcular dirección hacia el objetivo simple
        target_x = self._simple_exploration_target['x']
        target_y = self._simple_exploration_target['y']
        
        dx = target_x - self.x
        dy = target_y - self.y
        
        # Usar dirección predominante para evitar zigzag
        if abs(dx) > abs(dy) + 15:  # Margen para evitar cambios constantes
            self.current_direction = 0 if dx > 0 else 2  # derecha o izquierda
        elif abs(dy) > abs(dx) + 15:
            self.current_direction = 1 if dy > 0 else 3  # abajo o arriba
        else:
            # Si está muy cerca, mantener la dirección actual
            pass  # No cambiar dirección
        
        if self._try_move():
            self._consume_battery(config.ROBOT_BATTERY_DRAIN)
            return True
        
        return False
    
    def _is_stuck_in_pattern(self):
        """Detectar si el robot está atascado en un patrón repetitivo"""
        if len(self.path_history) < 10:
            return False
        
        # Verificar los últimos 10 movimientos
        recent_positions = self.path_history[-10:]
        
        # Verificar patrón vertical (arriba-abajo repetitivo)
        vertical_changes = 0
        horizontal_changes = 0
        
        for i in range(1, len(recent_positions)):
            prev_pos = recent_positions[i-1]
            curr_pos = recent_positions[i]
            
            # Acceder a las coordenadas como diccionario
            dx = abs(curr_pos['x'] - prev_pos['x'])
            dy = abs(curr_pos['y'] - prev_pos['y'])
            
            if dy > dx:
                vertical_changes += 1
            else:
                horizontal_changes += 1
        
        # Si más del 70% son movimientos verticales, está atascado
        if vertical_changes > horizontal_changes * 2:
            return True
        
        # Verificar si está en una área pequeña (radio < 100)
        if len(recent_positions) >= 5:
            min_x = min(pos['x'] for pos in recent_positions)
            max_x = max(pos['x'] for pos in recent_positions)
            min_y = min(pos['y'] for pos in recent_positions)
            max_y = max(pos['y'] for pos in recent_positions)
            
            area_width = max_x - min_x
            area_height = max_y - min_y
            
            if area_width < 80 and area_height < 80:
                return True
        
        return False
    
    def _try_escape_stuck_pattern(self):
        """Intentar escapar de un patrón atascado"""
        # Calcular centro del mapa
        center_x = (config.FRAME_START[0] + config.FRAME_END[0]) / 2
        center_y = (config.FRAME_START[1] + config.FRAME_END[1]) / 2
        
        # Si está en el lado derecho, forzar movimiento hacia la izquierda
        if self.x > config.FRAME_END[0] * 0.6:
            escape_x = center_x - 100  # Punto más a la izquierda del centro
            escape_y = center_y + random.randint(-100, 100)
        else:
            # Elegir un punto aleatorio en el centro
            escape_x = center_x + random.randint(-150, 150)
            escape_y = center_y + random.randint(-150, 150)
        
        # Asegurar que esté dentro de límites
        margin = 80
        escape_x = max(config.FRAME_START[0] + margin, 
                      min(config.FRAME_END[0] - margin, escape_x))
        escape_y = max(config.FRAME_START[1] + margin, 
                      min(config.FRAME_END[1] - margin, escape_y))
        
        # Calcular dirección hacia punto de escape
        dx = escape_x - self.x
        dy = escape_y - self.y
        
        # Priorizar movimiento horizontal si está atascado verticalmente
        if abs(dx) > 20:  # Movimiento horizontal prioritario
            target_direction = 0 if dx > 0 else 2  # derecha o izquierda
        else:
            target_direction = 1 if dy > 0 else 3  # abajo o arriba
        
        # Intentar mover en esa dirección
        old_direction = self.current_direction
        self.current_direction = target_direction
        
        if self._try_move():
            # NUNCA borrar historial - mantener línea de recorrido completa
            return True
        else:
            self.current_direction = old_direction
            return False
    
    def _is_too_close_to_borders(self):
        """Verificar si el robot está demasiado cerca de los bordes"""
        margin = 80  # Margen de seguridad de los bordes
        
        return (
            self.x < config.FRAME_START[0] + margin or
            self.x > config.FRAME_END[0] - margin or
            self.y < config.FRAME_START[1] + margin or
            self.y > config.FRAME_END[1] - margin
        )
    
    def _try_move_towards_center(self):
        """Intentar moverse hacia el centro del mapa"""
        center_x = (config.FRAME_START[0] + config.FRAME_END[0]) / 2
        center_y = (config.FRAME_START[1] + config.FRAME_END[1]) / 2
        
        # Calcular dirección hacia el centro
        dx = center_x - self.x
        dy = center_y - self.y
        
        # Determinar dirección principal (4 direcciones)
        if abs(dx) > abs(dy):
            # Movimiento horizontal prioritario
            if dx > 0:
                target_direction = 0  # derecha
            else:
                target_direction = 2  # izquierda
        else:
            # Movimiento vertical prioritario
            if dy > 0:
                target_direction = 1  # abajo
            else:
                target_direction = 3  # arriba
        
        # Intentar mover en esa dirección
        old_direction = self.current_direction
        self.current_direction = target_direction
        
        if self._try_move():
            return True
        else:
            # Si no puede moverse hacia el centro, restaurar dirección anterior
            self.current_direction = old_direction
            return False
    
    def _is_doing_horizontal_pattern(self):
        """Detectar si está haciendo patrón horizontal repetitivo"""
        if len(self.path_history) < 6:
            return False
        
        # Verificar los últimos 6 movimientos
        recent_positions = self.path_history[-6:]
        
        horizontal_moves = 0
        total_moves = len(recent_positions) - 1
        
        for i in range(1, len(recent_positions)):
            prev_pos = recent_positions[i-1]
            curr_pos = recent_positions[i]
            
            dx = abs(curr_pos['x'] - prev_pos['x'])
            dy = abs(curr_pos['y'] - prev_pos['y'])
            
            # Contar como movimiento horizontal si dx > dy
            if dx > dy:
                horizontal_moves += 1
        
        # Si más del 80% son movimientos horizontales
        return horizontal_moves > total_moves * 0.8
    
    def _is_target_on_border(self, target):
        """Verificar si un objetivo está muy cerca de los bordes"""
        border_margin = 60
        
        return (
            target['x'] < config.FRAME_START[0] + border_margin or
            target['x'] > config.FRAME_END[0] - border_margin or
            target['y'] < config.FRAME_START[1] + border_margin or
            target['y'] > config.FRAME_END[1] - border_margin
        )
    
    def _find_central_alternative_target(self, environment):
        """Buscar un objetivo alternativo más central"""
        center_x = (config.FRAME_START[0] + config.FRAME_END[0]) / 2
        center_y = (config.FRAME_START[1] + config.FRAME_END[1]) / 2
        
        # Buscar objetos en el área central
        best_target = None
        best_score = float('inf')
        
        for obj in environment.objects:
            # Verificar si el objeto está en el rango de visión
            distance = math.sqrt((obj.x - self.x)**2 + (obj.y - self.y)**2)
            if distance > config.VISION_RANGE:
                continue
            
            # Calcular puntuación (menor es mejor)
            center_distance = math.sqrt((obj.x - center_x)**2 + (obj.y - center_y)**2)
            border_penalty = 0
            
            # Penalizar objetos cerca de bordes
            if self._is_position_near_border(obj.x, obj.y):
                border_penalty = 100
            
            score = distance + center_distance + border_penalty
            
            if score < best_score:
                best_score = score
                best_target = {
                    'x': obj.x,
                    'y': obj.y,
                    'radio': obj.radio
                }
        
        return best_target
    
    def _is_position_near_border(self, x, y):
        """Verificar si una posición está cerca de los bordes"""
        border_margin = 80
        
        return (
            x < config.FRAME_START[0] + border_margin or
            x > config.FRAME_END[0] - border_margin or
            y < config.FRAME_START[1] + border_margin or
            y > config.FRAME_END[1] - border_margin
        )
    
    def _try_random_movement(self):
        """Intentar movimiento aleatorio con anti-rebote y evitación de bordes"""
        # ESTRATEGIA ANTI-BORDEADO: Si estamos cerca de bordes, priorizar moverse hacia el centro
        if self._is_too_close_to_borders():
            if self._try_move_towards_center():
                self._consume_battery(config.ROBOT_BATTERY_DRAIN)
                self.stuck_counter = 0
                self.is_charging = False
                return
        
        # Movimiento aleatorio normal
        if not self._try_move():
            self.stuck_counter += 1
            # RESPUESTA INMEDIATA: Si no puede moverse, aplicar lógica anti-rebote inmediatamente
            self._apply_anti_bounce_logic()
        else:
            self.stuck_counter = 0
            self._consume_battery(config.ROBOT_BATTERY_DRAIN)
            self.is_charging = False
    
    def _choose_smart_direction_avoiding_borders(self):
        """Elegir una nueva dirección evitando patrones de rebote y bordes"""
        self._update_direction_history()
        
        # Detectar y romper patrones de rebote
        if self._detect_and_break_patterns():
            return
        
        # Seleccionar dirección disponible priorizando alejarse de bordes
        available_directions = self._get_available_directions_avoiding_borders()
        if available_directions:
            self.current_direction = random.choice(available_directions)
        else:
            # Si no hay direcciones que eviten bordes, usar cualquier dirección disponible
            fallback_directions = self._get_available_directions()
            self.current_direction = random.choice(fallback_directions) if fallback_directions else random.randint(0, 3)
    
    def _get_available_directions_avoiding_borders(self):
        """Obtener direcciones disponibles que eviten los bordes"""
        available = []
        border_margin = 80
        
        for direction in range(4):
            # Calcular nueva posición
            dx, dy = self.directions[direction]
            new_x = self.x + dx * self.speed
            new_y = self.y + dy * self.speed
            
            # Verificar si la nueva posición es válida y no muy cerca de bordes
            if (self.frame_left <= new_x <= self.frame_right - self.width and
                self.frame_top <= new_y <= self.frame_bottom - self.height):
                
                # Verificar que no esté demasiado cerca de bordes
                if (new_x > config.FRAME_START[0] + border_margin and
                    new_x < config.FRAME_END[0] - border_margin and
                    new_y > config.FRAME_START[1] + border_margin and
                    new_y < config.FRAME_END[1] - border_margin):
                    
                    available.append(direction)
        
        return available
    
    def _update_direction_history(self):
        """Actualizar historial de direcciones"""
        self.direction_history.append(self.current_direction)
        if len(self.direction_history) > 8:
            self.direction_history.pop(0)
    
    def _detect_and_break_patterns(self):
        """Detectar patrones de rebote y romperlos si es necesario"""
        # Patrón simple A-B-A
        if len(self.direction_history) >= 3:
            recent = self.direction_history[-3:]
            if recent[0] == recent[2] and recent[0] != recent[1]:
                self._break_bounce_pattern(recent[0], recent[1])
                return True
        
        # Patrón complejo A-B-A-B
        if len(self.direction_history) >= 4:
            recent = self.direction_history[-4:]
            if (recent[0] == recent[2] and recent[1] == recent[3] and recent[0] != recent[1]):
                self._break_bounce_pattern(recent[0], recent[1])
                return True
        
        return False
    
    def _get_available_directions(self):
        """Obtener direcciones disponibles evitando patrones recientes"""
        opposite_direction = (self.current_direction + 2) % 4
        available_directions = [d for d in range(4) if d != opposite_direction]
        
        # Evitar direcciones usadas recientemente
        if len(self.direction_history) >= 2:
            recent_directions = self.direction_history[-2:]
            less_used = [d for d in available_directions if d not in recent_directions]
            if less_used:
                available_directions = less_used
        
        return available_directions
    
    def _break_bounce_pattern(self, dir1, dir2):
        """Romper un patrón de rebote eligiendo una dirección perpendicular"""
        # Encontrar direcciones que no sean dir1 ni dir2
        other_directions = [d for d in range(4) if d != dir1 and d != dir2]
        
        if other_directions:
            self.current_direction = random.choice(other_directions)
            # Resetear historial para evitar influencia del patrón anterior
            self.direction_history = []
        else:
            self.current_direction = random.randint(0, 3)
    
    def _apply_anti_bounce_logic(self):
        """Aplicar lógica avanzada anti-rebote cuando el robot está atascado"""
        # NUEVA: Verificar primero si está tocando un obstáculo
        if self._is_touching_obstacle():
            self._escape_from_contact_with_obstacle()
            self.stuck_counter = 0
            self.direction_history = []
            return
        
        # Detectar si está completamente rodeado por obstáculos
        blocked_directions = []
        for i in range(4):
            if not self._can_move_in_direction(i):
                blocked_directions.append(i)
        
        # Si tiene 3 o 4 direcciones bloqueadas, usar estrategia de escape agresiva
        if len(blocked_directions) >= 3:
            self._emergency_escape_sequence()
            return
        
        # Detectar patrones de rebote específicos
        if len(self.direction_history) >= 4:
            recent = self.direction_history[-4:]
            
            # Patrón de rebote 2-direcciones (ida y vuelta)
            if len(set(recent)) == 2 and recent[0] == recent[2] and recent[1] == recent[3]:
                self._break_two_direction_bounce()
                return
            
            # Patrón circular (4 direcciones rotando)
            if recent == [0, 1, 2, 3] or recent == [3, 2, 1, 0]:
                self._break_circular_pattern()
                return
        
        # Lógica estándar mejorada: elegir dirección que más se aleje de la posición actual
        self._choose_escape_direction()
        
        # Resetear contadores después de aplicar lógica
        self.stuck_counter = 0
        self.direction_history = []

    def _emergency_escape_sequence(self):
        """Secuencia de escape de emergencia cuando está completamente bloqueado"""
        # Verificar si está tocando un obstáculo (situación crítica)
        if self._is_touching_obstacle():
            self._escape_from_contact_with_obstacle()
            return
        
        # Estrategia 1: Intentar mover hacia el centro del área con más agresividad
        center_x = (self.frame_left + self.frame_right) / 2
        center_y = (self.frame_top + self.frame_bottom) / 2
        
        dx = center_x - self.x
        dy = center_y - self.y
        
        # Elegir dirección hacia el centro
        if abs(dx) > abs(dy):
            target_direction = 0 if dx > 0 else 2  # Derecha o Izquierda
        else:
            target_direction = 1 if dy > 0 else 3  # Abajo o Arriba
        
        # Verificar si puede moverse hacia el centro
        if self._can_move_in_direction(target_direction):
            self.current_direction = target_direction
            return
        
        # Estrategia 2: Buscar la dirección con más espacio libre
        best_direction = self._find_most_open_direction()
        if best_direction is not None:
            self.current_direction = best_direction
            return
        
        # Estrategia 3: Movimiento forzado más suave (sin teleportación)
        self.current_direction = random.randint(0, 3)

    def _is_touching_obstacle(self):
        """Verificar si el robot está tocando o muy cerca de un obstáculo"""
        if not hasattr(self, 'current_environment') or not self.current_environment:
            return False
        
        # Verificar en un radio muy pequeño alrededor del robot
        touch_radius = max(self.width, self.height) + 5  # Radio un poco mayor que el robot
        return self.current_environment.check_collision_with_obstacles(self.x, self.y, touch_radius)

    def _escape_from_contact_with_obstacle(self):
        """Escape específico cuando está tocando un obstáculo"""
        # Probar todas las direcciones con movimiento mínimo para encontrar una salida
        escape_distance = 3  # Movimiento muy pequeño para salir del contacto
        
        for direction in range(4):
            dx, dy = self.directions[direction]
            test_x = self.x + dx * escape_distance
            test_y = self.y + dy * escape_distance
            
            # Verificar si esta posición está libre Y dentro de los límites
            if (self._is_within_bounds(test_x, test_y) and 
                not self.current_environment.check_collision_with_obstacles(test_x, test_y, max(self.width, self.height))):
                
                # Encontró una dirección de escape, mover gradualmente
                self.current_direction = direction
                self.x = test_x
                self.y = test_y
                return
        
        # Si no puede escapar con movimiento mínimo, usar movimiento forzado más agresivo
        self._force_separation_from_obstacle()

    def _is_within_bounds(self, x, y):
        """Verificar si una posición está dentro de los límites del área de juego"""
        return (x - self.width//2 > self.frame_left and 
                x + self.width//2 < self.frame_right and
                y - self.height//2 > self.frame_top and 
                y + self.height//2 < self.frame_bottom)

    def _force_separation_from_obstacle(self):
        """Forzar separación del obstáculo con movimiento más agresivo"""
        # Calcular centro del área libre
        center_x = (self.frame_left + self.frame_right) / 2
        center_y = (self.frame_top + self.frame_bottom) / 2
        
        # Mover hacia el centro con pasos más grandes
        dx = center_x - self.x
        dy = center_y - self.y
        
        # Normalizar y aplicar movimiento forzado
        distance = math.sqrt(dx*dx + dy*dy)
        if distance > 0:
            move_distance = 10  # Movimiento más agresivo
            self.x += (dx / distance) * move_distance
            self.y += (dy / distance) * move_distance
            
            # Asegurar que permanece dentro de los límites
            self.x = max(self.frame_left + self.width//2, 
                        min(self.frame_right - self.width//2, self.x))
            self.y = max(self.frame_top + self.height//2, 
                        min(self.frame_bottom - self.height//2, self.y))

    def _find_most_open_direction(self):
        """Encontrar la dirección con más espacio libre disponible"""
        best_direction = None
        max_free_space = 0
        
        for direction in range(4):
            free_space = self._calculate_free_space_in_direction(direction)
            if free_space > max_free_space:
                max_free_space = free_space
                best_direction = direction
        
        return best_direction if max_free_space > 0 else None

    def _calculate_free_space_in_direction(self, direction):
        """Calcular cuánto espacio libre hay en una dirección específica"""
        dx, dy = self.directions[direction]
        current_x, current_y = self.x, self.y
        steps = 0
        max_steps = 10  # Mirar hasta 10 pasos adelante
        
        for step in range(1, max_steps + 1):
            test_x = current_x + dx * self.speed * step
            test_y = current_y + dy * self.speed * step
            
            # Verificar si esta posición está libre
            if not self._is_position_valid(test_x, test_y):
                break
            
            steps = step
        
        return steps

    def _break_two_direction_bounce(self):
        """Romper patrón de rebote entre dos direcciones"""
        # Obtener las dos direcciones que están causando el rebote
        recent = self.direction_history[-4:]
        used_directions = set(recent)
        
        # Elegir una dirección perpendicular
        available_perpendicular = [d for d in range(4) if d not in used_directions]
        
        if available_perpendicular:
            # Priorizar direcciones que puedan moverse
            valid_perpendicular = [d for d in available_perpendicular if self._can_move_in_direction(d)]
            if valid_perpendicular:
                self.current_direction = random.choice(valid_perpendicular)
            else:
                self.current_direction = random.choice(available_perpendicular)
        else:
            # Si no hay direcciones perpendiculares, usar escape de emergencia
            self._emergency_escape_sequence()

    def _break_circular_pattern(self):
        """Romper patrón circular (rotación en 4 direcciones)"""
        # En un patrón circular, invertir la dirección
        self.current_direction = (self.current_direction + 2) % 4
        
        # Si la dirección opuesta no está disponible, buscar otra
        if not self._can_move_in_direction(self.current_direction):
            # Probar direcciones laterales
            side_directions = [(self.current_direction + 1) % 4, (self.current_direction + 3) % 4]
            for direction in side_directions:
                if self._can_move_in_direction(direction):
                    self.current_direction = direction
                    return
            
            # Si nada funciona, usar escape de emergencia
            self._emergency_escape_sequence()

    def _choose_escape_direction(self):
        """Elegir dirección de escape que maximice la distancia de obstáculos"""
        # Calcular el centro del área libre
        center_x = (self.frame_left + self.frame_right) / 2
        center_y = (self.frame_top + self.frame_bottom) / 2
        
        # Priorizar direcciones hacia áreas más abiertas
        direction_scores = []
        
        for direction in range(4):
            if self._can_move_in_direction(direction):
                dx, dy = self.directions[direction]
                
                # Calcular posición después del movimiento
                future_x = self.x + dx * self.speed * 3  # Mirar 3 pasos adelante
                future_y = self.y + dy * self.speed * 3
                
                # Puntuación basada en qué tan cerca está del centro
                distance_to_center = math.sqrt((future_x - center_x)**2 + (future_y - center_y)**2)
                
                # Puntuación basada en qué tan lejos está de los bordes
                distance_to_border = min(
                    future_x - self.frame_left,
                    self.frame_right - future_x,
                    future_y - self.frame_top,
                    self.frame_bottom - future_y
                )
                
                # Combinar puntuaciones (menor distancia al centro + mayor distancia al borde = mejor)
                score = distance_to_border - (distance_to_center * 0.3)
                direction_scores.append((direction, score))
        
        if direction_scores:
            # Elegir la dirección con mejor puntuación
            direction_scores.sort(key=lambda x: x[1], reverse=True)
            self.current_direction = direction_scores[0][0]
        else:
            # Si no hay direcciones válidas, usar escape de emergencia
            self._emergency_escape_sequence()
    
    def _can_move_in_direction(self, direction, environment=None):
        """Verificar si puede moverse en una dirección específica"""
        env = environment or getattr(self, 'current_environment', None)
        dx, dy = self.directions[direction]
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        return self._is_position_valid(new_x, new_y, env)
    
    def _try_move(self, environment=None):
        """Intentar mover en la dirección actual"""
        env = environment or getattr(self, 'current_environment', None)
        dx, dy = self.directions[self.current_direction]
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        
        if self._is_position_valid(new_x, new_y, env):
            self.x = new_x
            self.y = new_y
            return True
        
        return False
    
    def _is_position_valid(self, x, y, environment=None):
        """Verificar si una posición está dentro de los límites y no colisiona con obstáculos"""
        # Verificar límites del área de juego
        within_bounds = (x - self.width//2 > self.frame_left and 
                        x + self.width//2 < self.frame_right and
                        y - self.height//2 > self.frame_top and 
                        y + self.height//2 < self.frame_bottom)
        
        if not within_bounds:
            return False
        
        # Verificar colisiones con obstáculos si se proporciona el entorno
        if environment and hasattr(environment, 'check_collision_with_obstacles'):
            if environment.check_collision_with_obstacles(x, y, max(self.width, self.height)):
                return False
        
        return True
    
    def _check_collection_start(self, environment):
        """Verificar si puede empezar a recoger un objeto"""
        if self.is_collecting:
            return
        
        for goal in environment.goals:
            distance = self._calculate_distance(self.x, self.y, goal['x'], goal['y'])
            
            if distance < config.COLLECTION_DISTANCE:
                self.is_collecting = True
                self.collection_timer = 0
                self.collecting_goal = goal
                break
    
    def _complete_collection(self, environment):
        """Completar la recolección de un objeto"""
        if self.collecting_goal in environment.goals:
            environment.goals.remove(self.collecting_goal)
            self.collected_count += 1
        
        self._reset_collection_state()
        self.search_algorithm.clear_target()
    
    def _move_to_position(self, target_x, target_y):
        """Mover hacia una posición específica con evitación de obstáculos"""
        target_direction = self._get_direction_to_position(target_x, target_y)
        
        if target_direction is not None:
            self.current_direction = target_direction
            
            # Intentar moverse directamente
            if self._try_move():
                return True
            else:
                # Si no puede moverse directamente, usar estrategias de evitación
                return self._navigate_around_obstacles_to_target(target_x, target_y, target_direction)
        
        return False

    def _navigate_around_obstacles_to_target(self, target_x, target_y, blocked_direction):
        """Navegar alrededor de obstáculos hacia un objetivo específico"""
        # Verificar si ya está en modo de evitación de obstáculos
        if self._is_in_obstacle_avoidance_mode():
            if self._update_obstacle_avoidance():
                # Continuar con movimiento de rodeo hacia el objetivo
                if self._try_move():
                    return True
                else:
                    # Si no puede continuar el rodeo, recalcular
                    self._exit_obstacle_avoidance_mode()
        
        # Estrategia 1: Probar direcciones perpendiculares (rodeo)
        perpendicular_directions = [
            (blocked_direction + 1) % 4,  # 90 grados sentido horario
            (blocked_direction + 3) % 4   # 90 grados sentido antihorario
        ]
        
        # Evaluar cuál dirección perpendicular es mejor para llegar al objetivo
        best_direction = self._choose_best_perpendicular_direction(
            target_x, target_y, perpendicular_directions
        )
        
        if best_direction is not None:
            self.current_direction = best_direction
            if self._try_move():
                # Iniciar modo de rodeo hacia el objetivo específico
                self._start_targeted_obstacle_avoidance(blocked_direction, target_x, target_y)
                return True
        
        # Estrategia 2: Si las perpendiculares no funcionan, retroceder temporalmente
        backward_direction = (blocked_direction + 2) % 4
        if self._can_move_in_direction(backward_direction):
            self.current_direction = backward_direction
            if self._try_move():
                return True
        
        # Estrategia 3: Usar escape de emergencia
        self._emergency_escape_sequence()
        return self._try_move()

    def _choose_best_perpendicular_direction(self, target_x, target_y, perpendicular_directions):
        """Elegir la mejor dirección perpendicular para acercarse al objetivo"""
        best_direction = None
        min_distance_after_move = float('inf')
        
        for direction in perpendicular_directions:
            if self._can_move_in_direction(direction):
                # Calcular posición después del movimiento
                dx, dy = self.directions[direction]
                future_x = self.x + dx * self.speed
                future_y = self.y + dy * self.speed
                
                # Calcular distancia al objetivo desde esa posición
                distance_to_target = math.sqrt(
                    (future_x - target_x)**2 + (future_y - target_y)**2
                )
                
                if distance_to_target < min_distance_after_move:
                    min_distance_after_move = distance_to_target
                    best_direction = direction
        
        return best_direction

    def _start_targeted_obstacle_avoidance(self, blocked_direction, target_x, target_y):
        """Iniciar modo de evitación de obstáculos hacia un objetivo específico"""
        self.obstacle_avoidance_mode = True
        self.obstacle_direction = blocked_direction
        self.avoidance_steps = 0
        self.max_avoidance_steps = 15  # Más pasos para objetivos específicos
        self.avoidance_target_x = target_x
        self.avoidance_target_y = target_y
    
    def _get_direction_to_position(self, target_x, target_y):
        """Obtener dirección hacia una posición específica"""
        dx = target_x - self.x
        dy = target_y - self.y
        
        if abs(dx) > abs(dy):
            return 0 if dx > 0 else 2  # Derecha o Izquierda
        else:
            return 1 if dy > 0 else 3  # Abajo o Arriba
    
    # ================================
    # MÉTODOS PÚBLICOS MANTENIDOS
    # ================================
    def _check_charging_station(self):
        """Verificar si el robot está en la estación de carga"""
        station_center = self._get_charging_station_center()
        distance = self._calculate_distance(self.x, self.y, station_center[0], station_center[1])
        self.is_charging = distance < config.CHARGING_STATION_SIZE // 2
    
    def _move_to_charging_station(self):
        """Mover hacia la estación de carga con navegación inteligente"""
        station_center = self._get_charging_station_center()
        # Guardar referencia al environment para validación de movimientos
        self.current_environment = getattr(self, 'current_environment', None)
        success = self._move_to_position(station_center[0], station_center[1])
        
        # Si no pudo moverse y no está en modo de evitación, forzar búsqueda de ruta alternativa
        if not success and not self._is_in_obstacle_avoidance_mode():
            self._force_charging_navigation(station_center[0], station_center[1])
            return False  # Indicar que tuvo que usar navegación forzada
        
        return success
    
    def _force_charging_navigation(self, target_x, target_y):
        """Navegación forzada hacia la estación de carga cuando está completamente bloqueado"""
        # Buscar la dirección con más espacio libre hacia la estación
        best_direction = None
        best_score = -1
        
        for direction in range(4):
            if self._can_move_in_direction(direction):
                # Calcular score basado en acercamiento al objetivo y espacio libre
                dx, dy = self.directions[direction]
                future_x = self.x + dx * self.speed
                future_y = self.y + dy * self.speed
                
                # Distancia al objetivo (menor es mejor)
                distance_to_target = math.sqrt((future_x - target_x)**2 + (future_y - target_y)**2)
                
                # Espacio libre en esa dirección (más es mejor)
                free_space = self._calculate_free_space_in_direction(direction)
                
                # Score combinado (priorizar llegar al objetivo pero considerando espacio libre)
                score = free_space * 10 - distance_to_target * 0.1
                
                if score > best_score:
                    best_score = score
                    best_direction = direction
        
        if best_direction is not None:
            self.current_direction = best_direction
            self._try_move()

    def _emergency_charging_navigation(self):
        """Navegación de emergencia cuando está completamente bloqueado para llegar a cargar"""
        station_center = self._get_charging_station_center()
        
        # Verificar primero si está tocando un obstáculo
        if self._is_touching_obstacle():
            self._escape_from_contact_with_obstacle()
            return
        
        # Estrategia 1: Moverse hacia cualquier área más abierta primero
        most_open_direction = self._find_most_open_direction()
        if most_open_direction is not None:
            self.current_direction = most_open_direction
            if self._try_move():
                return
        
        # Estrategia 2: Movimiento aleatorio para cambiar de posición
        available_directions = []
        for direction in range(4):
            if self._can_move_in_direction(direction):
                available_directions.append(direction)
        
        if available_directions:
            self.current_direction = random.choice(available_directions)
            self._try_move()
        else:
            # Estrategia 3: Si realmente no puede moverse, usar separación forzada
            self._force_separation_from_obstacle()
        
        # Estrategia 4: Si aún no funciona, resetear sistema de evitación
        self._exit_obstacle_avoidance_mode()
        self.stuck_counter = 0
        self.direction_history = []

    def reset(self):
        """Reiniciar el robot a su estado inicial"""
        # Posición inicial centrada
        self.x = config.SCREEN_WIDTH // 2
        self.y = config.SCREEN_HEIGHT // 2
        
        # Reiniciar dirección
        self.current_direction = random.randint(0, 3)
        
        # Reiniciar sistema anti-rebote
        self.direction_history = []
        self.stuck_counter = 0
        
        # Reiniciar sistema de evitación de obstáculos
        self.obstacle_avoidance_mode = False
        self.obstacle_direction = None
        self.avoidance_steps = 0
        self.charging_blocked_counter = 0
        
        # Reiniciar batería y estados
        self.battery = config.ROBOT_BATTERY_MAX
        self.is_charging = False
        self.needs_charging = False
        self.is_collecting = False
        self.collection_timer = 0
        self.collecting_goal = None
        self.interrupted_collection = None
        self.collected_count = 0
        
        # Reiniciar planificación T+1
        self.future_states = []
        self.decision_history = []
        
        # Reiniciar rastreo de camino (MANTENER historial completo)
        # NO borrar path_history - mantener línea de recorrido visible
        self.visited_positions = {}
        self.visited_grid = {}
        self.last_position = (self.x, self.y)
        
        # Reiniciar algoritmo de búsqueda
        self.search_algorithm.reset()
    
    def draw(self, display):
        """Dibujar el robot con todos sus elementos visuales"""
        # Dibujar áreas visitadas PRIMERO (fondo)
        self._draw_visited_areas(display)
        
        # Dibujar camino ENCIMA de las áreas visitadas (NUNCA debe ser tapado)
        self._draw_path_history(display)
        
        # Determinar color del robot según su estado
        robot_color = self._get_robot_color()
        
        # Dibujar robot y sus elementos
        self._draw_robot_body(display, robot_color)
        self._draw_direction_indicator(display)
        self._draw_battery_bar(display)
        self._draw_collection_progress(display)
        self._draw_target_indicators(display)
    
    def _get_robot_color(self):
        """Obtener el color del robot según su estado actual"""
        if self.is_charging:
            return (0, 255, 0)  # Verde
        elif self.needs_charging:
            return (255, 255, 0)  # Amarillo
        elif self.interrupted_collection:
            return (255, 100, 255)  # Magenta
        elif self.is_collecting:
            return (255, 165, 0)  # Naranja
        elif self.battery <= 20:
            return (255, 0, 0)  # Rojo
        else:
            return self.color  # Color normal
    
    def _draw_robot_body(self, display, color):
        """Dibujar el cuerpo principal del robot"""
        robot_rect = (self.x - self.width//2, self.y - self.height//2, self.width, self.height)
        
        # Cuerpo relleno
        pg.draw.rect(display, color, robot_rect)
        
        # Contorno
        pg.draw.rect(display, self.contorno_color, robot_rect, self.contorno_width)
    
    def _draw_direction_indicator(self, display):
        """Dibujar indicador de dirección del robot"""
        dx, dy = self.directions[self.current_direction]
        end_x = self.x + dx * 15
        end_y = self.y + dy * 15
        pg.draw.line(display, (255, 255, 0), (self.x, self.y), (end_x, end_y), 2)
    
    def _draw_battery_bar(self, display):
        """Dibujar barra de batería encima del robot"""
        battery_width = self.width
        battery_height = 4
        battery_x = self.x - battery_width // 2
        battery_y = self.y - self.height // 2 - 8
        
        # Fondo de la barra
        pg.draw.rect(display, (100, 100, 100), (battery_x, battery_y, battery_width, battery_height))
        
        # Nivel de batería
        battery_fill_width = int((self.battery / config.ROBOT_BATTERY_MAX) * battery_width)
        if battery_fill_width > 0:
            battery_color = self._get_battery_color()
            pg.draw.rect(display, battery_color, (battery_x, battery_y, battery_fill_width, battery_height))
    
    def _get_battery_color(self):
        """Obtener color de la batería según el nivel"""
        if self.battery > 50:
            return (0, 255, 0)  # Verde
        elif self.battery > 20:
            return (255, 255, 0)  # Amarillo
        else:
            return (255, 0, 0)  # Rojo
    
    def _draw_collection_progress(self, display):
        """Dibujar barra de progreso de recolección"""
        if not self.is_collecting:
            return
        
        progress_width = self.width
        progress_height = 4
        progress_x = self.x - progress_width // 2
        progress_y = self.y - self.height // 2 - 14
        
        # Fondo
        pg.draw.rect(display, (50, 50, 50), (progress_x, progress_y, progress_width, progress_height))
        
        # Progreso actual
        progress_fill_width = int((self.collection_timer / config.COLLECTION_TIME) * progress_width)
        if progress_fill_width > 0:
            pg.draw.rect(display, (255, 165, 0), (progress_x, progress_y, progress_fill_width, progress_height))
    
    def _draw_target_indicators(self, display):
        """Dibujar líneas hacia objetivos"""        
        # Objeto interrumpido
        if self.interrupted_collection:
            interrupted_obj = self.interrupted_collection['goal']
            pg.draw.line(display, (255, 100, 255), (self.x, self.y), (interrupted_obj['x'], interrupted_obj['y']), 3)
            pg.draw.circle(display, (255, 100, 255), (interrupted_obj['x'], interrupted_obj['y']), interrupted_obj['radio'] + 8, 3)
    
    def _draw_path_history(self, display):
        """Dibujar el historial completo del camino - OPTIMIZADO"""
        if not config.PATH_TRACKING_ENABLED or len(self.path_history) < 2:
            return
        
        # Convertir todos los puntos a coordenadas enteras
        points = [(int(point['x']), int(point['y'])) for point in self.path_history]
        
        # Dibujar línea continua permanente
        try:
            pg.draw.lines(display, config.PATH_LINE_COLOR, False, points, config.PATH_LINE_WIDTH)
        except ValueError:
            # Fallback: dibujar líneas individuales si hay error
            for i in range(len(points) - 1):
                pg.draw.line(display, config.PATH_LINE_COLOR, points[i], points[i + 1], config.PATH_LINE_WIDTH)
        
        # Dibujar puntos de recolección
        for point in self.path_history:
            if point.get('collecting', False):
                pg.draw.circle(display, (255, 165, 0), (int(point['x']), int(point['y'])), 3)
    
    def _draw_visited_areas(self, display):
        """Dibujar áreas visitadas de forma optimizada"""
        if not config.PATH_AVOIDANCE_ENABLED or not self.visited_grid:
            return
        
        # Superficie con transparencia fija
        visited_surface = pg.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pg.SRCALPHA)
        
        # Color fijo muy transparente que no interfiere con el camino
        AREA_COLOR = (50, 50, 100, 30)
        
        # Dibujar todas las áreas visitadas
        for grid_key, grid_entries in self.visited_grid.items():
            if grid_entries:  # Si hay entradas
                grid_x, grid_y = grid_key
                world_x = grid_x * config.VISITED_GRID_SIZE
                world_y = grid_y * config.VISITED_GRID_SIZE
                
                rect = pg.Rect(world_x, world_y, config.VISITED_GRID_SIZE, config.VISITED_GRID_SIZE)
                pg.draw.rect(visited_surface, AREA_COLOR, rect)
        
        display.blit(visited_surface, (0, 0))
