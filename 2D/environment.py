import pygame as pg
import random
import config

class Environment:
    def __init__(self):
        # Configuración del frame
        self.frame_color = config.FRAME_COLOR
        self.start_frame = config.FRAME_START
        self.end_frame = config.FRAME_END
        
        # Generar obstáculos (circunferencias) aleatorios
        self.goals = []
        self.generate_goals()

    def generate_goals(self):
        """Generar circunferencias en posiciones aleatorias"""
        for i in range(config.NUM_GOALS):
            # Radio fijo
            radio = config.GOAL_RADIUS

            # Generar posición que no interfiera con el centro de carga
            while True:
                x = random.randint(radio, config.SCREEN_WIDTH - radio)
                y = random.randint(config.FRAME_START[1] + radio, config.SCREEN_HEIGHT - radio)
                
                # Verificar que no esté en el área del centro de carga
                if not (config.CHARGING_STATION_X - radio < x < config.CHARGING_STATION_X + config.CHARGING_STATION_SIZE + radio and
                        config.CHARGING_STATION_Y - radio < y < config.CHARGING_STATION_Y + config.CHARGING_STATION_SIZE + radio):
                    break
            
            # Color aleatorio
            color = (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))
            
            goal = {
                'x': x,
                'y': y,
                'radio': radio,
                'color': color
            }
            self.goals.append(goal)

    def draw(self, display):
        """Dibujar el ambiente"""
        # Dibujar frame
        pg.draw.rect(display, self.frame_color, 
                    (self.start_frame[0], self.start_frame[1], 
                     self.end_frame[0] - self.start_frame[0], 
                     self.end_frame[1] - self.start_frame[1]), 0, 15)
        
        # Dibujar centro de carga en la esquina superior izquierda
        pg.draw.rect(display, config.CHARGING_STATION_COLOR,
                    (config.CHARGING_STATION_X, config.CHARGING_STATION_Y,
                     config.CHARGING_STATION_SIZE, config.CHARGING_STATION_SIZE), 0, 10)
        
        # Dibujar símbolo de rayo en el centro de carga
        center_x = config.CHARGING_STATION_X + config.CHARGING_STATION_SIZE // 2
        center_y = config.CHARGING_STATION_Y + config.CHARGING_STATION_SIZE // 2
        
        # Crear puntos para el rayo
        lightning_points = [
            (center_x - 8, center_y - 15),
            (center_x + 2, center_y - 5),
            (center_x - 3, center_y - 5),
            (center_x + 8, center_y + 15),
            (center_x - 2, center_y + 5),
            (center_x + 3, center_y + 5)
        ]
        
        pg.draw.polygon(display, (0, 0, 0), lightning_points)

        # Dibujar objetivos (circunferencias)
        for goal in self.goals:
            pg.draw.circle(display, goal['color'],
                           (goal['x'], goal['y']), goal['radio'])

    def reset_goals(self):
        """Regenerar objetivos en nuevas posiciones"""
        self.goals.clear()
        self.generate_goals()

    def reset(self):
        """Reiniciar el ambiente completamente"""
        self.reset_goals()
