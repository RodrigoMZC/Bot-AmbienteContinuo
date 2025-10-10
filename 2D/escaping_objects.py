import pygame as pg
import random
import math
import threading
import time
import config
from typing import List, Tuple, Optional


class EscapeStrategy:
    """Estrategias de escape para objetos fugitivos"""
    
    @staticmethod
    def direct_flee(obj_pos: Tuple[float, float], robot_pos: Tuple[float, float], 
                   speed: float) -> Tuple[float, float]:
        """Escape directo: alejarse en línea recta del robot"""
        dx = obj_pos[0] - robot_pos[0]
        dy = obj_pos[1] - robot_pos[1]
        distance = math.sqrt(dx*dx + dy*dy)
        
        if distance > 0:
            # Normalizar y multiplicar por velocidad
            return (dx/distance * speed, dy/distance * speed)
        return (random.uniform(-speed, speed), random.uniform(-speed, speed))
    
    @staticmethod
    def perpendicular_escape(obj_pos: Tuple[float, float], robot_pos: Tuple[float, float], 
                           speed: float) -> Tuple[float, float]:
        """Escape perpendicular: moverse perpendicular a la línea de persecución"""
        dx = obj_pos[0] - robot_pos[0]
        dy = obj_pos[1] - robot_pos[1]
        
        # Rotar 90 grados para obtener dirección perpendicular
        perp_dx = -dy
        perp_dy = dx
        
        distance = math.sqrt(perp_dx*perp_dx + perp_dy*perp_dy)
        if distance > 0:
            return (perp_dx/distance * speed, perp_dy/distance * speed)
        return (random.uniform(-speed, speed), random.uniform(-speed, speed))
    
    @staticmethod
    def zigzag_escape(obj_pos: Tuple[float, float], robot_pos: Tuple[float, float], 
                     speed: float, time_factor: float) -> Tuple[float, float]:
        """Escape en zigzag: combinar huida directa con movimiento lateral"""
        # Componente de huida directa
        direct_vel = EscapeStrategy.direct_flee(obj_pos, robot_pos, speed * 0.7)
        
        # Componente de zigzag
        zigzag_amplitude = speed * 0.5
        zigzag_x = math.sin(time_factor * 5) * zigzag_amplitude
        zigzag_y = math.cos(time_factor * 3) * zigzag_amplitude
        
        return (direct_vel[0] + zigzag_x, direct_vel[1] + zigzag_y)
    
    @staticmethod
    def predictive_escape(obj_pos: Tuple[float, float], robot_pos: Tuple[float, float],
                         robot_velocity: Tuple[float, float], speed: float) -> Tuple[float, float]:
        """Escape predictivo: anticipar la posición futura del robot"""
        # Predecir posición del robot en el próximo segundo
        prediction_time = 1.0
        predicted_robot_x = robot_pos[0] + robot_velocity[0] * prediction_time
        predicted_robot_y = robot_pos[1] + robot_velocity[1] * prediction_time
        
        # Escapar de la posición predicha
        return EscapeStrategy.direct_flee(obj_pos, (predicted_robot_x, predicted_robot_y), speed)


class EscapingObject:
    """Objeto fugitivo inteligente que escapa del robot"""
    
    def __init__(self, x: float, y: float, object_id: int, environment=None):
        # Posición y movimiento
        self.x = x
        self.y = y
        self.object_id = object_id
        self.radius = config.GOAL_RADIUS
        
        # Referencia al ambiente para verificar obstáculos
        self.environment = environment
        
        # Propiedades de escape
        self.base_speed = random.uniform(1.5, 3.0)  # Velocidad más moderada
        self.max_speed = self.base_speed * 2.0      # Velocidad máxima reducida
        self.current_speed = self.base_speed
        
        # Velocidad actual
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        
        # Sistema de detección - BALANCEADO para gameplay justo
        self.detection_range = random.uniform(120, 160)  # Reducido para dar oportunidad al robot
        self.panic_range = 80                             # Rango de pánico reducido
        self.last_robot_pos = None
        self.robot_velocity = (0.0, 0.0)
        
        # Estados de escape
        self.is_escaping = False
        self.escape_intensity = 0.0  # 0.0 = calmado, 1.0 = pánico total
        self.escape_strategy = random.choice(['direct', 'perpendicular', 'zigzag', 'predictive'])
        
        # Sistema de memoria y adaptación
        self.memory_positions = []  # Posiciones recientes del robot
        self.direction_history = []  # Historial de direcciones de escape
        self.stuck_counter = 0      # Contador de estar atascado
        
        # Threading y temporización
        self.last_update_time = time.time()
        self.decision_interval = random.uniform(0.1, 0.3)  # Intervalo de decisión variable
        self.strategy_change_timer = 0.0
        
        # Apariencia visual
        self.color = self._generate_color()
        self.original_color = self.color
        self.pulse_phase = random.uniform(0, 2 * math.pi)
        
        # Límites del área
        self.frame_left = config.FRAME_START[0] + self.radius
        self.frame_top = config.FRAME_START[1] + self.radius
        self.frame_right = config.FRAME_END[0] - self.radius
        self.frame_bottom = config.FRAME_END[1] - self.radius
        
        # Threading lock para thread safety
        self.lock = threading.Lock()
        
        # Inicializar con movimiento aleatorio
        self._initialize_movement()
    
    def _initialize_movement(self):
        """Inicializar el objeto con movimiento aleatorio FUERTE"""
        angle = random.uniform(0, 2 * math.pi)
        initial_speed = self.base_speed * 0.9  # Velocidad inicial más alta
        self.velocity_x = math.cos(angle) * initial_speed
        self.velocity_y = math.sin(angle) * initial_speed
        
        # Doble verificación - asegurar que la velocidad sea significativa
        if abs(self.velocity_x) < 0.3:
            self.velocity_x = random.choice([-0.8, 0.8]) * self.base_speed
        if abs(self.velocity_y) < 0.3:
            self.velocity_y = random.choice([-0.8, 0.8]) * self.base_speed
    
    def _generate_color(self) -> Tuple[int, int, int]:
        """Generar color único para el objeto"""
        colors = [
            (255, 100, 100),  # Rojo suave
            (100, 255, 100),  # Verde suave
            (100, 100, 255),  # Azul suave
            (255, 255, 100),  # Amarillo suave
            (255, 100, 255),  # Magenta suave
            (100, 255, 255),  # Cian suave
            (255, 150, 100),  # Naranja suave
            (150, 100, 255),  # Violeta suave
        ]
        return colors[self.object_id % len(colors)]
    
    def manhattan_distance(self, x1: float, y1: float, x2: float, y2: float) -> float:
        """Calcular distancia Manhattan"""
        return abs(x1 - x2) + abs(y1 - y2)
    
    def euclidean_distance(self, x1: float, y1: float, x2: float, y2: float) -> float:
        """Calcular distancia Euclidiana"""
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)
    
    def detect_robot(self, robot_x: float, robot_y: float) -> bool:
        """Detectar si el robot está en rango - SIMPLIFICADO para mejor detección"""
        # Usar distancia euclidiana directa
        euclidean_dist = self.euclidean_distance(self.x, self.y, robot_x, robot_y)
        
        # Si está dentro del rango de detección, puede verlo
        # (simplificamos line-of-sight para mejor gameplay)
        return euclidean_dist <= self.detection_range
    
    def _has_line_of_sight(self, target_x: float, target_y: float) -> bool:
        """Verificar si hay línea de vista directa hacia el objetivo (simplificado)"""
        # Diferencias de posición
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx*dx + dy*dy)
        
        # Si está muy cerca, siempre puede ver
        if distance < 25:
            return True
        
        # Normalizar dirección
        if distance > 0:
            step_x = dx / distance
            step_y = dy / distance
        else:
            return True
        
        # Verificar obstáculos simples en algunos puntos del rayo
        steps = max(3, int(distance / 15))  # Menos verificaciones
        
        for i in range(1, steps):
            # Punto intermedio en el rayo
            check_x = self.x + step_x * i * (distance / steps)
            check_y = self.y + step_y * i * (distance / steps)
            
            # Solo verificar si está muy cerca de los bordes
            margin = 20
            
            if (check_x < self.frame_left + margin or 
                check_x > self.frame_right - margin or
                check_y < self.frame_top + margin or 
                check_y > self.frame_bottom - margin):
                
                # Solo bloquear si cruza realmente un borde
                if ((self.x > self.frame_left + margin and target_x < self.frame_left + margin) or
                    (self.x < self.frame_right - margin and target_x > self.frame_right - margin) or
                    (self.y > self.frame_top + margin and target_y < self.frame_top + margin) or
                    (self.y < self.frame_bottom - margin and target_y > self.frame_bottom - margin)):
                    return False
        
        return True  # Línea de vista clara
    
    def calculate_escape_intensity(self, robot_distance: float) -> float:
        """Calcular intensidad de escape basada en distancia"""
        if robot_distance >= self.detection_range:
            return 0.0
        
        # Intensidad inversa a la distancia
        if robot_distance <= self.panic_range:
            return 1.0  # Pánico total
        
        # Interpolación lineal entre panic_range y detection_range
        intensity = 1.0 - (robot_distance - self.panic_range) / (self.detection_range - self.panic_range)
        return max(0.0, min(1.0, intensity))
    
    def update_robot_tracking(self, robot_x: float, robot_y: float):
        """Actualizar información del robot y calcular velocidad"""
        current_time = time.time()
        
        if self.last_robot_pos is not None:
            dt = current_time - self.last_update_time
            if dt > 0:
                # Calcular velocidad del robot
                vel_x = (robot_x - self.last_robot_pos[0]) / dt
                vel_y = (robot_y - self.last_robot_pos[1]) / dt
                self.robot_velocity = (vel_x, vel_y)
        
        # Actualizar memoria de posiciones (mantener últimas 5 posiciones)
        self.memory_positions.append((robot_x, robot_y, current_time))
        if len(self.memory_positions) > 5:
            self.memory_positions.pop(0)
        
        self.last_robot_pos = (robot_x, robot_y)
        self.last_update_time = current_time
    
    def choose_escape_strategy(self, robot_distance: float) -> str:
        """Elegir estrategia de escape basada en situación"""
        # Cambiar estrategia ocasionalmente para ser impredecible
        self.strategy_change_timer += 1
        if self.strategy_change_timer > 180:  # Cambiar cada 3 segundos aprox
            self.strategy_change_timer = 0
            strategies = ['direct', 'perpendicular', 'zigzag', 'predictive']
            self.escape_strategy = random.choice(strategies)
        
        # Si está muy cerca, usar escape directo
        if robot_distance < self.panic_range:
            return 'direct'
        
        # Si detecta un patrón de persecución, usar estrategia predictiva
        if len(self.memory_positions) >= 3:
            return 'predictive'
        
        return self.escape_strategy
    
    def calculate_escape_velocity(self, robot_x: float, robot_y: float) -> Tuple[float, float]:
        """Calcular velocidad de escape usando la estrategia seleccionada"""
        strategy = self.choose_escape_strategy(
            self.euclidean_distance(self.x, self.y, robot_x, robot_y)
        )
        
        current_time = time.time()
        time_factor = current_time
        
        # Aplicar estrategia seleccionada
        if strategy == 'direct':
            vel = EscapeStrategy.direct_flee((self.x, self.y), (robot_x, robot_y), self.current_speed)
        elif strategy == 'perpendicular':
            vel = EscapeStrategy.perpendicular_escape((self.x, self.y), (robot_x, robot_y), self.current_speed)
        elif strategy == 'zigzag':
            vel = EscapeStrategy.zigzag_escape((self.x, self.y), (robot_x, robot_y), self.current_speed, time_factor)
        elif strategy == 'predictive':
            vel = EscapeStrategy.predictive_escape((self.x, self.y), (robot_x, robot_y), self.robot_velocity, self.current_speed)
        else:
            vel = (0, 0)
        
        return vel
    
    def avoid_walls_and_obstacles(self, vel_x: float, vel_y: float) -> Tuple[float, float]:
        """Evitar chocar con las paredes del área de juego y obstáculos manteniendo movimiento"""
        # Distancia a las paredes
        dist_to_left = self.x - self.frame_left
        dist_to_right = self.frame_right - self.x
        dist_to_top = self.y - self.frame_top
        dist_to_bottom = self.frame_bottom - self.y
        
        wall_avoid_distance = 25  # Distancia para empezar a evitar paredes
        
        # En lugar de reducir velocidad, rebotar o cambiar dirección manteniendo energía
        original_speed = math.sqrt(vel_x**2 + vel_y**2)
        
        # Evitar pared izquierda
        if dist_to_left < wall_avoid_distance and vel_x < 0:
            vel_x = abs(vel_x)  # Rebotar hacia la derecha
        
        # Evitar pared derecha
        if dist_to_right < wall_avoid_distance and vel_x > 0:
            vel_x = -abs(vel_x)  # Rebotar hacia la izquierda
        
        # Evitar pared superior
        if dist_to_top < wall_avoid_distance and vel_y < 0:
            vel_y = abs(vel_y)  # Rebotar hacia abajo
        
        # Evitar pared inferior
        if dist_to_bottom < wall_avoid_distance and vel_y > 0:
            vel_y = -abs(vel_y)  # Rebotar hacia arriba
        
        # NUEVA FUNCIONALIDAD: Evitar obstáculos si el ambiente está disponible
        if self.environment and hasattr(self.environment, 'obstacles'):
            obstacle_avoid_distance = 35  # Distancia de evitación de obstáculos
            
            for obstacle in self.environment.obstacles:
                # Calcular distancia al obstáculo
                obstacle_center_x = obstacle['x'] + obstacle['size'] // 2
                obstacle_center_y = obstacle['y'] + obstacle['size'] // 2
                
                dx = self.x - obstacle_center_x
                dy = self.y - obstacle_center_y
                distance_to_obstacle = math.sqrt(dx*dx + dy*dy)
                
                # Si está cerca del obstáculo
                if distance_to_obstacle < obstacle_avoid_distance + obstacle['size'] // 2:
                    # Calcular fuerza de repulsión
                    if distance_to_obstacle > 0:
                        repulsion_force = 1.0 - (distance_to_obstacle / (obstacle_avoid_distance + obstacle['size'] // 2))
                        
                        # Dirección de repulsión (alejarse del obstáculo)
                        repulsion_x = (dx / distance_to_obstacle) * repulsion_force * original_speed * 0.8
                        repulsion_y = (dy / distance_to_obstacle) * repulsion_force * original_speed * 0.8
                        
                        # Aplicar repulsión
                        vel_x += repulsion_x
                        vel_y += repulsion_y
                
                # Verificar colisión directa con obstáculo
                next_x = self.x + vel_x
                next_y = self.y + vel_y
                
                if self.environment.check_collision_with_obstacles(next_x, next_y, self.radius * 2):
                    # Si hay colisión, cambiar dirección completamente
                    # Calcular dirección perpendicular al obstáculo
                    if abs(dx) > abs(dy):
                        vel_x = -vel_x if dx > 0 else abs(vel_x)  # Rebotar horizontalmente
                        vel_y += random.uniform(-original_speed*0.3, original_speed*0.3)  # Variación vertical
                    else:
                        vel_y = -vel_y if dy > 0 else abs(vel_y)  # Rebotar verticalmente
                        vel_x += random.uniform(-original_speed*0.3, original_speed*0.3)  # Variación horizontal
        
        # Mantener la velocidad original para evitar que se vuelva muy lento
        current_speed = math.sqrt(vel_x**2 + vel_y**2)
        if current_speed > 0 and original_speed > 0:
            factor = original_speed / current_speed
            vel_x *= factor
            vel_y *= factor
        
        return vel_x, vel_y
    
    def update(self, robot_x: float, robot_y: float):
        """Actualizar estado del objeto fugitivo - FORZAR MOVIMIENTO SIEMPRE"""
        with self.lock:  # Thread safety
            # FORZAR MOVIMIENTO ANTES DE CUALQUIER LÓGICA
            # Esto garantiza que nunca se quede inmóvil
            current_speed = math.sqrt(self.velocity_x**2 + self.velocity_y**2)
            if current_speed < 0.2:  # Si está muy lento, darle velocidad
                angle = random.uniform(0, 2 * math.pi)
                self.velocity_x = math.cos(angle) * self.base_speed * 0.7
                self.velocity_y = math.sin(angle) * self.base_speed * 0.7
            
            # Actualizar información del robot
            self.update_robot_tracking(robot_x, robot_y)
            
            # Verificar si el robot está en rango de detección
            robot_detected = self.detect_robot(robot_x, robot_y)
            
            if robot_detected:
                # Calcular distancia y intensidad de escape
                robot_distance = self.euclidean_distance(self.x, self.y, robot_x, robot_y)
                self.escape_intensity = self.calculate_escape_intensity(robot_distance)
                
                # Ajustar velocidad basada en intensidad
                self.current_speed = self.base_speed + (self.max_speed - self.base_speed) * self.escape_intensity
                
                # Calcular velocidad de escape
                escape_vel = self.calculate_escape_velocity(robot_x, robot_y)
                self.velocity_x, self.velocity_y = escape_vel
                
                # Evitar paredes PERO manteniendo movimiento
                self.velocity_x, self.velocity_y = self.avoid_walls_and_obstacles(self.velocity_x, self.velocity_y)
                
                self.is_escaping = True
            else:
                # No hay robot cerca, movimiento constante exploratorio
                self.escape_intensity = 0.0
                self.current_speed = self.base_speed * 0.8  # Velocidad más alta para explorar
                
                # FORZAR MOVIMIENTO CONSTANTE - cambiar dirección más frecuentemente
                if random.random() < 0.20 or (abs(self.velocity_x) < 0.5 and abs(self.velocity_y) < 0.5):
                    angle = random.uniform(0, 2 * math.pi)
                    self.velocity_x = math.cos(angle) * self.current_speed
                    self.velocity_y = math.sin(angle) * self.current_speed
                
                self.is_escaping = False
            
            # DOBLE VERIFICACIÓN - asegurar movimiento mínimo antes de aplicar
            total_velocity = math.sqrt(self.velocity_x**2 + self.velocity_y**2)
            if total_velocity < 0.5:  # Si sigue muy lento, fuerza más
                angle = random.uniform(0, 2 * math.pi)
                min_speed = self.base_speed * 0.8
                self.velocity_x = math.cos(angle) * min_speed
                self.velocity_y = math.sin(angle) * min_speed
            
            # Evitar paredes Y OBSTÁCULOS PERO manteniendo movimiento
            self.velocity_x, self.velocity_y = self.avoid_walls_and_obstacles(self.velocity_x, self.velocity_y)
            
            # TRIPLE VERIFICACIÓN - verificar que después de avoid_walls_and_obstacles sigue moviéndose
            final_velocity = math.sqrt(self.velocity_x**2 + self.velocity_y**2)
            if final_velocity < 0.3:  # Si avoid_walls_and_obstacles lo detuvo, corregir
                if abs(self.velocity_x) < 0.15:
                    self.velocity_x = random.choice([-0.8, 0.8]) * self.base_speed
                if abs(self.velocity_y) < 0.15:
                    self.velocity_y = random.choice([-0.8, 0.8]) * self.base_speed
            
            # Aplicar movimiento - GARANTIZADO que hay velocidad
            self.x += self.velocity_x
            self.y += self.velocity_y
            
            # Mantener dentro de los límites
            self.x = max(self.frame_left, min(self.frame_right, self.x))
            self.y = max(self.frame_top, min(self.frame_bottom, self.y))
            
            # Actualizar color basado en estado de escape
            self._update_visual_state()
    
    def _update_visual_state(self):
        """Actualizar apariencia visual basada en estado"""
        if self.is_escaping:
            # Pulso rojo cuando está escapando
            self.pulse_phase += 0.3
            pulse_intensity = (math.sin(self.pulse_phase) + 1) / 2
            red_component = int(255 * pulse_intensity)
            self.color = (red_component, self.original_color[1] // 2, self.original_color[2] // 2)
        else:
            # Color normal cuando está calmado
            self.color = self.original_color
    
    def draw(self, screen):
        """Dibujar el objeto en la pantalla"""
        with self.lock:  # Thread safety
            # Dibujar círculo principal
            pg.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
            
            # Dibujar contorno
            contour_color = (0, 0, 0) if not self.is_escaping else (255, 0, 0)
            pg.draw.circle(screen, contour_color, (int(self.x), int(self.y)), self.radius, 2)
            
            # Dibujar indicador de velocidad cuando está escapando (más sutil)
            if self.is_escaping and (abs(self.velocity_x) > 0.1 or abs(self.velocity_y) > 0.1):
                end_x = self.x + self.velocity_x * 3  # Más corto
                end_y = self.y + self.velocity_y * 3
                pg.draw.line(screen, (255, 255, 0), (self.x, self.y), (end_x, end_y), 2)
            
            # Solo mostrar línea de vista cuando está escapando (más sutil)
            if self.is_escaping and self.last_robot_pos:
                pg.draw.line(screen, (255, 100, 100), 
                           (self.x, self.y), self.last_robot_pos, 1)
    
    def get_position(self) -> Tuple[float, float]:
        """Obtener posición actual thread-safe"""
        with self.lock:
            return (self.x, self.y)
    
    def is_collected(self, collector_x: float, collector_y: float, collection_distance: float) -> bool:
        """Verificar si el objeto ha sido recolectado"""
        distance = self.euclidean_distance(self.x, self.y, collector_x, collector_y)
        return distance <= collection_distance


class EscapingObjectManager:
    """Administrador de objetos fugitivos con threading"""
    
    def __init__(self, num_objects: int = 6, environment=None):  # Menos objetos por defecto
        self.objects: List[EscapingObject] = []
        self.num_objects = num_objects
        self.robot_position = (0, 0)
        self.environment = environment  # Referencia al ambiente para obstáculos
        
        # Threading
        self.update_thread = None
        self.running = False
        self.update_lock = threading.Lock()
        
        # Estadísticas
        self.total_escapes = 0
        self.total_captures = 0
        
        self._generate_objects()
    
    def _generate_objects(self):
        """Generar objetos fugitivos en posiciones aleatorias que no colisionen con obstáculos"""
        attempts = 0
        max_attempts = 100
        
        while len(self.objects) < self.num_objects and attempts < max_attempts:
            x = random.uniform(config.FRAME_START[0] + 50, config.FRAME_END[0] - 50)
            y = random.uniform(config.FRAME_START[1] + 50, config.FRAME_END[1] - 50)
            
            # Verificar que no colisione con obstáculos si el ambiente está disponible
            collision = False
            if self.environment and hasattr(self.environment, 'check_collision_with_obstacles'):
                collision = self.environment.check_collision_with_obstacles(x, y, config.GOAL_RADIUS * 2)
            
            # Si no hay colisión, crear el objeto
            if not collision:
                obj = EscapingObject(x, y, len(self.objects), self.environment)
                self.objects.append(obj)
            
            attempts += 1
    
    def start_threading(self):
        """Iniciar actualización en hilo separado"""
        if not self.running:
            self.running = True
            self.update_thread = threading.Thread(target=self._update_loop, daemon=True)
            self.update_thread.start()
    
    def stop_threading(self):
        """Detener actualización en hilo separado"""
        self.running = False
        if self.update_thread:
            self.update_thread.join(timeout=1.0)
    
    def _update_loop(self):
        """Loop de actualización en hilo separado"""
        while self.running:
            try:
                with self.update_lock:
                    robot_x, robot_y = self.robot_position
                    for obj in self.objects:
                        obj.update(robot_x, robot_y)
                
                time.sleep(1/60)  # 60 FPS
            except Exception as e:
                print(f"Error en update loop: {e}")
                break
    
    def update_robot_position(self, x: float, y: float):
        """Actualizar posición del robot thread-safe"""
        with self.update_lock:
            self.robot_position = (x, y)
    
    def update_single_threaded(self, robot_x: float, robot_y: float):
        """Actualización single-threaded para compatibilidad"""
        self.robot_position = (robot_x, robot_y)
        for obj in self.objects:
            obj.update(robot_x, robot_y)
    
    def check_collections(self, collector_x: float, collector_y: float, 
                         collection_distance: float) -> List[EscapingObject]:
        """Verificar qué objetos han sido recolectados"""
        collected = []
        remaining = []
        
        with self.update_lock:
            for obj in self.objects:
                if obj.is_collected(collector_x, collector_y, collection_distance):
                    collected.append(obj)
                    self.total_captures += 1
                else:
                    remaining.append(obj)
            
            self.objects = remaining
        
        return collected
    
    def draw_all(self, screen):
        """Dibujar todos los objetos"""
        with self.update_lock:
            for obj in self.objects:
                obj.draw(screen)
    
    def get_nearest_object(self, x: float, y: float) -> Optional[EscapingObject]:
        """Obtener el objeto más cercano"""
        if not self.objects:
            return None
        
        nearest = None
        min_distance = float('inf')
        
        with self.update_lock:
            for obj in self.objects:
                distance = obj.euclidean_distance(x, y, obj.x, obj.y)
                if distance < min_distance:
                    min_distance = distance
                    nearest = obj
        
        return nearest
    
    def get_statistics(self) -> dict:
        """Obtener estadísticas del sistema"""
        return {
            'active_objects': len(self.objects),
            'total_escapes': self.total_escapes,
            'total_captures': self.total_captures,
            'objects_escaping': sum(1 for obj in self.objects if obj.is_escaping)
        }
    
    def reset(self):
        """Reiniciar el administrador de objetos"""
        self.stop_threading()
        self.objects.clear()
        self.total_escapes = 0
        self.total_captures = 0
        self._generate_objects()