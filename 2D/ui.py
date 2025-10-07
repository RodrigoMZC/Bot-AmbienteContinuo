"""
Interfaz de Usuario Optimizada
"""

import pygame as pg
import config

class UI:
    """Interfaz de usuario optimizada para el simulador de robot"""
    
    def __init__(self):
        """Inicializar la interfaz de usuario"""
        self._setup_buttons()
        self._setup_fonts()
        self._setup_colors()
        self._setup_info_panel()
    
    def _setup_buttons(self):
        """Configurar botones de control"""
        self.button_width = config.BUTTON_WIDTH
        self.button_height = config.BUTTON_HEIGHT
        self.button_y = config.BUTTON_Y
        
        # Crear rectángulos para detección de clics
        self.inicio_button_rect = pg.Rect(config.INICIO_BUTTON_X, self.button_y, 
                                         self.button_width, self.button_height)
        self.detener_button_rect = pg.Rect(config.DETENER_BUTTON_X, self.button_y, 
                                          self.button_width, self.button_height)
        self.reinicio_button_rect = pg.Rect(config.REINICIO_BUTTON_X, self.button_y, 
                                           self.button_width, self.button_height)
    
    def _setup_fonts(self):
        """Configurar fuentes para diferentes elementos"""
        self.font_normal = pg.font.Font(None, 24)  # Vuelta al tamaño normal
        self.font_large = pg.font.Font(None, 48)
        self.font_small = pg.font.Font(None, 20)
    
    def _setup_colors(self):
        """Configurar paleta de colores para la UI"""
        self.colors = {
            'inicio': (0, 200, 0),
            'detener': (200, 0, 0),
            'reinicio': (0, 0, 200),
            'text': (255, 255, 255),
            'text_secondary': (200, 200, 200),
            'charging': (0, 255, 0),
            'needs_charging': (255, 255, 0),
            'collecting': (255, 165, 0),
            'interrupted': (255, 100, 255),
            'low_battery': (255, 0, 0),
            'exploring': (0, 255, 255),
            'panel_bg': (0, 0, 0, 128)  # Fondo semitransparente
        }
    
    def _setup_info_panel(self):
        """Configurar panel de información en el lado derecho"""
        self.info_panel_x = config.SCREEN_WIDTH - 250  # Lado derecho con margen
        self.info_panel_y = 80  # Debajo de los botones
        self.info_line_height = 22  # Un poco más espacioso
    
    def draw(self, display, bot=None):
        """Dibujar toda la interfaz de usuario"""
        self._draw_buttons(display)
        
        if bot:
            self._draw_info_panel(display, bot)
    
    def _draw_buttons(self, display):
        """Dibujar botones de control"""
        button_configs = [
            (self.inicio_button_rect, "Inicio", self.colors['inicio']),
            (self.detener_button_rect, "Detener", self.colors['detener']),
            (self.reinicio_button_rect, "Reinicio", self.colors['reinicio'])
        ]
        
        for rect, text, color in button_configs:
            # Sombra
            shadow_rect = pg.Rect(rect.x + 2, rect.y + 2, rect.width, rect.height)
            pg.draw.rect(display, (0, 0, 0, 64), shadow_rect, 0, 5)
            
            # Botón principal
            pg.draw.rect(display, color, rect, 0, 5)
            
            # Texto centrado
            text_surface = self.font_normal.render(text, True, self.colors['text'])
            text_rect = text_surface.get_rect(center=rect.center)
            display.blit(text_surface, text_rect)
    
    def _draw_info_panel(self, display, bot):
        """Dibujar panel de información en el lado derecho"""
        info_lines = self._get_info_lines(bot)
        
        # Panel más grande en el lado derecho
        panel_width = 230  # Más ancho
        panel_height = len(info_lines) * self.info_line_height + 20  # Más padding
        
        # Fondo del panel más visible pero elegante
        panel_surface = pg.Surface((panel_width, panel_height))
        panel_surface.set_alpha(120)  # Un poco menos transparente
        panel_surface.fill((0, 0, 0))
        display.blit(panel_surface, (self.info_panel_x - 10, self.info_panel_y - 10))
        
        # Dibujar líneas de información con mejor espaciado
        for i, (text, color) in enumerate(info_lines):
            y_pos = self.info_panel_y + i * self.info_line_height
            text_surface = self.font_normal.render(text, True, color)  # Fuente normal
            display.blit(text_surface, (self.info_panel_x, y_pos))
    
    def _get_info_lines(self, bot):
        """Obtener líneas de información del robot de forma compacta"""
        info_lines = []
        
        # Información básica más compacta
        info_lines.append((f"Batería: {bot.battery:.1f}%", self._get_battery_color(bot.battery)))
        info_lines.append((f"Recogidos: {bot.collected_count}/{config.NUM_GOALS}", self.colors['text']))
        
        # Estado actual
        status_text, status_color = self._get_robot_status(bot)
        info_lines.append((status_text, status_color))
        
        # Progreso de recolección si está activo
        if bot.is_collecting:
            progress = (bot.collection_timer / config.COLLECTION_TIME) * 100
            info_lines.append((f"Progreso: {progress:.0f}%", self.colors['collecting']))
        
        return info_lines
    
    def _get_battery_color(self, battery_level):
        """Obtener color según el nivel de batería"""
        if battery_level > 50:
            return self.colors['charging']
        elif battery_level > 20:
            return self.colors['needs_charging']
        else:
            return self.colors['low_battery']
    
    def _get_robot_status(self, bot):
        """Obtener texto y color del estado del robot"""
        if bot.is_charging:
            return "Estado: Cargando", self.colors['charging']
        elif bot.needs_charging:
            return "Estado: Buscando carga", self.colors['needs_charging']
        elif bot.interrupted_collection:
            return "Estado: Regresando", self.colors['interrupted']
        elif bot.is_collecting:
            return "Estado: Recogiendo", self.colors['collecting']
        elif bot.battery <= 0:
            return "Estado: Sin batería", self.colors['low_battery']
        elif bot.search_mode and bot.search_algorithm.current_target:
            return "Estado: Buscando objetivo", self.colors['exploring']
        else:
            return "Estado: Explorando", self.colors['text']


