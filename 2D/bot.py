"""
Robot Autónomo Inteligente
"""

import pygame as pg
import random
import math
import time
import config
from search_algorithm import GreedySearch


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
        self.collecting_obstacle = None
        self.collected_count = 0
        self.interrupted_collection = None
    
    def _setup_ai_system(self):
        """Configurar el sistema de inteligencia artificial"""
        self.search_algorithm = GreedySearch()
        self.search_mode = config.SEARCH_MODE
    
    def _setup_boundaries(self):
        """Configurar los límites del área de juego"""
        self.frame_left = config.FRAME_START[0]
        self.frame_top = config.FRAME_START[1]
        self.frame_right = config.FRAME_END[0]
        self.frame_bottom = config.FRAME_END[1]
    
    
    def update(self, environment):
        """Actualizar el estado del robot"""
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
        
        # Si necesita cargar, ir a la estación
        if self.needs_charging:
            self._move_to_charging_station()
            self._consume_battery(config.ROBOT_BATTERY_DRAIN)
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
        """Manejar el movimiento del robot"""
        # Verificar recolección nuevamente
        if not self.is_collecting:
            self._check_collection_start(environment)
        
        if self.is_collecting:
            return
        
        # Movimiento inteligente o aleatorio
        if self.search_mode and self._try_intelligent_movement(environment):
            return
        
        self._try_random_movement()
    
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
        """Intentar movimiento inteligente usando algoritmo de búsqueda"""
        target = self.search_algorithm.get_next_target(self.x, self.y, environment, self.battery)
        
        if not target:
            return False
        
        target_direction = self.search_algorithm.get_direction_to_target(self.x, self.y)
        
        if target_direction is not None:
            self.current_direction = target_direction
            if self._try_move():
                self._consume_battery(config.ROBOT_BATTERY_DRAIN)
            return True
        
        return False
    
    def _try_random_movement(self):
        """Intentar movimiento aleatorio"""
        if not self._try_move():
            self.current_direction = random.randint(0, 3)
        else:
            self._consume_battery(config.ROBOT_BATTERY_DRAIN)
            self.is_charging = False
    
    def _try_move(self):
        """Intentar mover en la dirección actual"""
        dx, dy = self.directions[self.current_direction]
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        
        if self._is_position_valid(new_x, new_y):
            self.x = new_x
            self.y = new_y
            return True
        
        return False
    
    def _is_position_valid(self, x, y):
        """Verificar si una posición está dentro de los límites"""
        return (x - self.width//2 > self.frame_left and 
                x + self.width//2 < self.frame_right and
                y - self.height//2 > self.frame_top and 
                y + self.height//2 < self.frame_bottom)
    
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
        """Mover hacia una posición específica"""
        target_direction = self._get_direction_to_position(target_x, target_y)
        
        if target_direction is not None:
            self.current_direction = target_direction
            self._try_move()
    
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
        """Mover hacia la estación de carga"""
        station_center = self._get_charging_station_center()
        self._move_to_position(station_center[0], station_center[1])
    
    # Mantener métodos públicos para compatibilidad
    def check_charging_station(self):
        """Método público mantenido para compatibilidad"""
        self._check_charging_station()
    
    def move_to_charging_station(self):
        """Método público mantenido para compatibilidad"""
        self._move_to_charging_station()
    
    def get_direction_to_position(self, target_x, target_y):
        """Método público mantenido para compatibilidad"""
        return self._get_direction_to_position(target_x, target_y)
    
    def check_collection(self, environment):
        """Método público mantenido para compatibilidad"""
        self._check_collection_start(environment)
    
    def collect_goal(self, environment):
        """Método público mantenido para compatibilidad"""
        self._complete_collection(environment)
    
    def reset(self):
        """Reiniciar el robot a su estado inicial"""
        # Posición inicial centrada
        self.x = config.SCREEN_WIDTH // 2
        self.y = config.SCREEN_HEIGHT // 2
        
        # Reiniciar dirección
        self.current_direction = random.randint(0, 3)
        
        # Reiniciar batería y estados
        self.battery = config.ROBOT_BATTERY_MAX
        self.is_charging = False
        self.needs_charging = False
        self.is_collecting = False
        self.collection_timer = 0
        self.collecting_goal = None
        self.interrupted_collection = None
        self.collected_count = 0
        
        # Reiniciar algoritmo de búsqueda
        self.search_algorithm.reset()
    
    def draw(self, display):
        """Dibujar el robot con todos sus elementos visuales"""
        # Determinar color del robot según su estado
        robot_color = self._get_robot_color()
        
        # Dibujar elementos en orden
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
        # Objetivo del algoritmo de búsqueda
        if self.search_mode and self.search_algorithm.current_target:
            target = self.search_algorithm.current_target
            pg.draw.line(display, (255, 255, 0), (self.x, self.y), (target['x'], target['y']), 2)
            pg.draw.circle(display, (255, 255, 0), (target['x'], target['y']), target['radio'] + 5, 2)
        
        # Objeto interrumpido
        if self.interrupted_collection:
            interrupted_obj = self.interrupted_collection['goal']
            pg.draw.line(display, (255, 100, 255), (self.x, self.y), (interrupted_obj['x'], interrupted_obj['y']), 3)
            pg.draw.circle(display, (255, 100, 255), (interrupted_obj['x'], interrupted_obj['y']), interrupted_obj['radio'] + 8, 3)
