import math
import config
from config import VISION_RANGE

class ASARPathfinder:
    """Algoritmo ASAR: Algoritmo de Búsqueda con Atascamiento y Recuperación"""
    
    def __init__(self):
        # Variables de exploración
        self.exploration_index = 0
        self.stuck_counter = 0
        self.last_position = None
        
        # Atributos para compatibilidad con el sistema existente
        self.current_target = None
        self.known_objects = []
        self.target_history = []
        self.path = []
        self.path_index = 0

    def euclidean_distance(self, x1, y1, x2, y2):
        """Calcular distancia Euclidiana"""
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

    def get_next_target(self, robot_x, robot_y, environment):
        """Obtener el siguiente objetivo para el robot"""
        # Verificar si hay frutas visibles
        robot_vision_range = VISION_RANGE
        fruits = []
        
        for fruit in environment.goals:
            distance = self.euclidean_distance(robot_x, robot_y, fruit['x'], fruit['y'])
            if distance <= robot_vision_range:
                fruits.append((fruit, distance))

        # Si hay frutas, ir a la más cercana
        if fruits:
            closest_fruit_obj = min(fruits, key=lambda x: x[1])[0]
            closest_fruit = {'x': closest_fruit_obj['x'], 'y': closest_fruit_obj['y'], 'radio': 10}
            self.current_target = closest_fruit
            return closest_fruit

        # No hay frutas, usar exploración secuencial
        exploration_target = self._get_sequential_exploration_target(robot_x, robot_y, environment)
        self.current_target = exploration_target
        return exploration_target

    def clear_target(self):
        """Limpiar el objetivo actual"""
        self.current_target = None

    def reset(self):
        """Resetear el algoritmo"""
        self.current_target = None
        self.known_objects = []
        self.target_history = []
        self.path = []
        self.path_index = 0
        self.exploration_index = 0
        self.stuck_counter = 0
        self.last_position = None

    def get_direction_to_target(self, robot_x, robot_y):
        """Obtener dirección hacia el objetivo actual"""
        if not self.current_target:
            return None
        
        target_x = self.current_target['x']
        target_y = self.current_target['y']
        dx = target_x - robot_x
        dy = target_y - robot_y
        
        # Determinar dirección principal (4 direcciones)
        if abs(dx) > abs(dy):
            return 0 if dx > 0 else 2  # Derecha o Izquierda
        else:
            return 1 if dy > 0 else 3  # Abajo o Arriba

    def _get_sequential_exploration_target(self, robot_x, robot_y, environment):
        """Exploración secuencial que evita ciclos"""
        center_x = (config.FRAME_START[0] + config.FRAME_END[0]) / 2
        center_y = (config.FRAME_START[1] + config.FRAME_END[1]) / 2
        
        # 8 puntos de exploración alrededor del centro
        exploration_radius = 200
        exploration_points = [
            (center_x + exploration_radius, center_y),                    # 0: Derecha
            (center_x + exploration_radius*0.7, center_y + exploration_radius*0.7),  # 1: Abajo-Derecha
            (center_x, center_y + exploration_radius),                    # 2: Abajo
            (center_x - exploration_radius*0.7, center_y + exploration_radius*0.7),  # 3: Abajo-Izquierda
            (center_x - exploration_radius, center_y),                    # 4: Izquierda
            (center_x - exploration_radius*0.7, center_y - exploration_radius*0.7),  # 5: Arriba-Izquierda
            (center_x, center_y - exploration_radius),                    # 6: Arriba
            (center_x + exploration_radius*0.7, center_y - exploration_radius*0.7),  # 7: Arriba-Derecha
        ]
        
        # Usar el punto actual del índice secuencial
        target_point = exploration_points[self.exploration_index]
        
        # Asegurar que esté dentro de límites con margen
        margin = 80
        x = max(config.FRAME_START[0] + margin, min(config.FRAME_END[0] - margin, target_point[0]))
        y = max(config.FRAME_START[1] + margin, min(config.FRAME_END[1] - margin, target_point[1]))
        
        # Verificar si ya llegó al punto actual
        distance_to_target = self.euclidean_distance(robot_x, robot_y, x, y)
        
        if distance_to_target < 60:  # Si llegó al punto, ir al siguiente
            self.exploration_index = (self.exploration_index + 1) % 8
            target_point = exploration_points[self.exploration_index]
            x = max(config.FRAME_START[0] + margin, min(config.FRAME_END[0] - margin, target_point[0]))
            y = max(config.FRAME_START[1] + margin, min(config.FRAME_END[1] - margin, target_point[1]))
        
        return {'x': x, 'y': y, 'radio': 10}

    def _detect_stuck_state(self, robot_x, robot_y):
        """Detectar si el robot está atascado en el mismo lugar"""
        current_pos = (robot_x, robot_y)
        
        if self.last_position:
            distance_moved = self.euclidean_distance(
                robot_x, robot_y, self.last_position[0], self.last_position[1]
            )
            
            # Si se ha movido menos de 2 píxeles, incrementar contador
            if distance_moved < 2:
                self.stuck_counter += 1
            else:
                self.stuck_counter = 0  # Reset si se está moviendo
        
        self.last_position = current_pos
        
        # Si está atascado por mucho tiempo, cambiar estrategia
        if self.stuck_counter > 30:  # ~0.5 segundos a 60 FPS
            self.exploration_index = (self.exploration_index + 1) % 8  # Cambiar punto de exploración
            self.stuck_counter = 0

# Alias para compatibilidad con código existente
AStar = ASARPathfinder