import pygame as pg
import config
import random

class Environment:
    def __init__(self):
        # Configuración del frame
        self.frame_color = config.FRAME_COLOR
        self.start_frame = config.FRAME_START
        self.end_frame = config.FRAME_END
        
        # Los objetos son manejados por EscapingObjectManager
        self.goals = []  # Lista dinámica - se llena desde main.py con objetos fugitivos
        
        # Obstáculos aleatorios
        self.obstacles = []
        self._generate_random_obstacles()

    def _generate_random_obstacles(self):
        """Generar obstáculos aleatorios en el entorno"""
        self.obstacles = []
        
        # Área segura alrededor de la estación de carga
        safe_zone_charging = {
            'x': config.CHARGING_STATION_X - 50,
            'y': config.CHARGING_STATION_Y - 50,
            'width': config.CHARGING_STATION_SIZE + 100,
            'height': config.CHARGING_STATION_SIZE + 100
        }
        
        # Área central que debe mantenerse relativamente libre
        center_x = (config.FRAME_START[0] + config.FRAME_END[0]) // 2
        center_y = (config.FRAME_START[1] + config.FRAME_END[1]) // 2
        safe_zone_center = {
            'x': center_x - 100,
            'y': center_y - 100,
            'width': 200,
            'height': 200
        }
        
        attempts = 0
        max_attempts = 100
        
        while len(self.obstacles) < config.NUM_OBSTACLES and attempts < max_attempts:
            # Tamaño aleatorio del obstáculo
            size = random.randint(config.OBSTACLE_MIN_SIZE, config.OBSTACLE_MAX_SIZE)
            
            # Posición aleatoria dentro del área de juego
            x = random.randint(config.FRAME_START[0] + 20, config.FRAME_END[0] - size - 20)
            y = random.randint(config.FRAME_START[1] + 20, config.FRAME_END[1] - size - 20)
            
            # Verificar que no colisione con zonas seguras
            obstacle_rect = pg.Rect(x, y, size, size)
            charging_rect = pg.Rect(safe_zone_charging['x'], safe_zone_charging['y'], 
                                  safe_zone_charging['width'], safe_zone_charging['height'])
            center_rect = pg.Rect(safe_zone_center['x'], safe_zone_center['y'],
                                safe_zone_center['width'], safe_zone_center['height'])
            
            # Verificar que no colisione con otros obstáculos
            collision = False
            for existing_obstacle in self.obstacles:
                existing_rect = pg.Rect(existing_obstacle['x'], existing_obstacle['y'],
                                      existing_obstacle['size'], existing_obstacle['size'])
                if obstacle_rect.colliderect(existing_rect):
                    collision = True
                    break
            
            # Si no hay colisiones, agregar el obstáculo
            if (not obstacle_rect.colliderect(charging_rect) and 
                not obstacle_rect.colliderect(center_rect) and 
                not collision):
                
                self.obstacles.append({
                    'x': x,
                    'y': y,
                    'size': size,
                    'rect': obstacle_rect
                })
            
            attempts += 1

    def draw(self, display):
        """Dibujar el ambiente (frame y estación de carga)"""
        # Dibujar frame principal
        pg.draw.rect(display, self.frame_color, 
                    (self.start_frame[0], self.start_frame[1], 
                     self.end_frame[0] - self.start_frame[0], 
                     self.end_frame[1] - self.start_frame[1]), 0, 15)
        
        # Dibujar estación de carga
        pg.draw.rect(display, config.CHARGING_STATION_COLOR,
                    (config.CHARGING_STATION_X, config.CHARGING_STATION_Y,
                     config.CHARGING_STATION_SIZE, config.CHARGING_STATION_SIZE), 0, 10)
        
        # Dibujar símbolo de rayo en la estación de carga
        center_x = config.CHARGING_STATION_X + config.CHARGING_STATION_SIZE // 2
        center_y = config.CHARGING_STATION_Y + config.CHARGING_STATION_SIZE // 2
        
        lightning_points = [
            (center_x - 8, center_y - 15),
            (center_x + 2, center_y - 5),
            (center_x - 3, center_y - 5),
            (center_x + 8, center_y + 15),
            (center_x - 2, center_y + 5),
            (center_x + 3, center_y + 5)
        ]
        
        pg.draw.polygon(display, (0, 0, 0), lightning_points)

        # Dibujar obstáculos aleatorios
        for obstacle in self.obstacles:
            # Dibujar el obstáculo principal
            pg.draw.rect(display, config.OBSTACLE_COLOR,
                        (obstacle['x'], obstacle['y'], obstacle['size'], obstacle['size']), 0, 8)
            
            # Dibujar borde del obstáculo
            pg.draw.rect(display, config.OBSTACLE_BORDER_COLOR,
                        (obstacle['x'], obstacle['y'], obstacle['size'], obstacle['size']), 3, 8)

        # NOTA: Los objetos fugitivos se dibujan desde main.py usando EscapingObjectManager

    def reset_goals(self):
        """Limpiar objetivos (mantenido para compatibilidad con bot.py)"""
        self.goals = []

    def reset(self):
        """Reiniciar el ambiente"""
        self.goals = []
        # Regenerar obstáculos aleatorios
        self._generate_random_obstacles()

    def check_collision_with_obstacles(self, x, y, size):
        """Verificar si una posición colisiona con algún obstáculo"""
        entity_rect = pg.Rect(x - size//2, y - size//2, size, size)
        
        for obstacle in self.obstacles:
            if entity_rect.colliderect(obstacle['rect']):
                return True
        return False

    def get_obstacles(self):
        """Obtener lista de obstáculos para uso externo"""
        return self.obstacles
