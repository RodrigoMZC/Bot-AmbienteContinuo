import math
import config

class GreedySearch:
    def __init__(self):
        self.known_objects = []  # Lista de objetos conocidos
        self.current_target = None  # Objetivo actual
        self.target_history = []  # Historial de objetivos visitados
        
    def update_known_objects(self, robot_x, robot_y, environment):
        """Actualizar lista de objetos conocidos basado en el rango de visión"""
        for goal in environment.goals:
            # Calcular distancia al objeto
            distance = math.sqrt((robot_x - goal['x'])**2 + (robot_y - goal['y'])**2)
            
            # Si está en rango de visión y no está en la lista, agregarlo
            if distance <= config.VISION_RANGE:
                if goal not in self.known_objects:
                    self.known_objects.append(goal)
        
        # Limpiar objetos que ya no existen en el ambiente
        self.known_objects = [obj for obj in self.known_objects if obj in environment.goals]
    
    def find_nearest_object(self, robot_x, robot_y):
        """Encontrar el objeto más cercano al robot"""
        if not self.known_objects:
            return None
        
        nearest_object = None
        min_distance = float('inf')
        
        for obj in self.known_objects:
            distance = math.sqrt((robot_x - obj['x'])**2 + (robot_y - obj['y'])**2)
            if distance < min_distance:
                min_distance = distance
                nearest_object = obj
        
        return nearest_object
    
    def get_next_target(self, robot_x, robot_y, environment, battery_level):
        """Obtener el siguiente objetivo usando algoritmo voraz"""
        # Actualizar objetos conocidos
        #self.update_known_objects(robot_x, robot_y, environment)#
        
        # Si no hay objetos conocidos, no hay objetivo
        if not self.known_objects:
            return None
        
        # Si no hay objetivo actual o ya se recogió, buscar uno nuevo
        if (self.current_target is None or 
            self.current_target not in self.known_objects or
            self.has_reached_target(robot_x, robot_y)):
            
            # Encontrar el objeto más cercano
            self.current_target = self.find_nearest_object(robot_x, robot_y)
        
        return self.current_target
    
    def has_reached_target(self, robot_x, robot_y):
        """Verificar si el robot ha llegado al objetivo actual"""
        if self.current_target is None:
            return True
        
        distance = math.sqrt((robot_x - self.current_target['x'])**2 + 
                           (robot_y - self.current_target['y'])**2)
        
        return distance <= config.TARGET_REACHED_DISTANCE
    
    def get_direction_to_target(self, robot_x, robot_y):
        """Obtener la dirección para moverse hacia el objetivo"""
        if self.current_target is None:
            return None
        
        # Calcular diferencias
        dx = self.current_target['x'] - robot_x
        dy = self.current_target['y'] - robot_y
        
        # Determinar dirección prioritaria (la de mayor diferencia)
        if abs(dx) > abs(dy):
            # Mover horizontalmente
            if dx > 0:
                return 0  # Derecha
            else:
                return 2  # Izquierda
        else:
            # Mover verticalmente
            if dy > 0:
                return 1  # Abajo
            else:
                return 3  # Arriba
    
    def clear_target(self):
        """Limpiar el objetivo actual (cuando se recoge)"""
        if self.current_target:
            self.target_history.append(self.current_target)
            self.current_target = None
    
    def reset(self):
        """Reiniciar el algoritmo de búsqueda"""
        self.known_objects.clear()
        self.current_target = None
        self.target_history.clear()
    
    def get_stats(self):
        """Obtener estadísticas del algoritmo"""
        return {
            'known_objects': len(self.known_objects),
            'has_target': self.current_target is not None,
            'targets_visited': len(self.target_history)
        }
