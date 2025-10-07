"""
Ambiente del Simulador - Manejo del entorno visual y estación de carga
ACTUALIZADO: Los objetivos ahora son todos fugitivos (manejados en escaping_objects.py)
"""

import pygame as pg
import config

class Environment:
    def __init__(self):
        # Configuración del frame
        self.frame_color = config.FRAME_COLOR
        self.start_frame = config.FRAME_START
        self.end_frame = config.FRAME_END
        
        # Los objetos son manejados por EscapingObjectManager
        self.goals = []  # Lista dinámica - se llena desde main.py con objetos fugitivos

    # MÉTODO NO UTILIZADO - Los objetivos son manejados por escaping_objects.py
    # def generate_goals(self):
    #     """DESHABILITADO - Objetos estáticos reemplazados por sistema fugitivo"""
    #     pass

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

        # NOTA: Los objetos fugitivos se dibujan desde main.py usando EscapingObjectManager

    def reset_goals(self):
        """Limpiar objetivos (mantenido para compatibilidad con bot.py)"""
        self.goals = []

    def reset(self):
        """Reiniciar el ambiente"""
        self.goals = []
