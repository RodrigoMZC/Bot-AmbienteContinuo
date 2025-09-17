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
        self.font_normal = pg.font.Font(None, 24)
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
        """Configurar panel de información"""
        self.info_panel_x = 650
        self.info_panel_y = 30
        self.info_line_height = 25
    
    def draw(self, display, bot=None):
        """Dibujar toda la interfaz de usuario"""
        self._draw_buttons(display)
        
        if bot:
            self._draw_info_panel(display, bot)
            self._draw_status_display(display, bot)
    
    def _draw_buttons(self, display):
        """Dibujar botones de control con efectos visuales"""
        buttons = [
            (self.inicio_button_rect, "Inicio", self.colors['inicio']),
            (self.detener_button_rect, "Detener", self.colors['detener']),
            (self.reinicio_button_rect, "Reinicio", self.colors['reinicio'])
        ]
        
        for rect, text, color in buttons:
            # Sombra del botón
            shadow_rect = pg.Rect(rect.x + 2, rect.y + 2, rect.width, rect.height)
            pg.draw.rect(display, (0, 0, 0, 64), shadow_rect, 0, 5)
            
            # Botón principal
            pg.draw.rect(display, color, rect, 0, 5)
            
            # Texto del botón
            text_surface = self.font_normal.render(text, True, self.colors['text'])
            text_rect = text_surface.get_rect(center=rect.center)
            display.blit(text_surface, text_rect)
    
    def _draw_info_panel(self, display, bot):
        """Dibujar panel de información del robot"""
        info_lines = self._get_info_lines(bot)
        
        # Calcular tamaño del panel
        panel_width = 240
        panel_height = len(info_lines) * self.info_line_height + 20
        
        # Fondo del panel con transparencia
        panel_surface = pg.Surface((panel_width, panel_height))
        panel_surface.set_alpha(128)
        panel_surface.fill((0, 0, 0))
        display.blit(panel_surface, (self.info_panel_x - 10, self.info_panel_y - 10))
        
        # Dibujar líneas de información
        for i, (text, color) in enumerate(info_lines):
            y_pos = self.info_panel_y + i * self.info_line_height
            text_surface = self.font_normal.render(text, True, color)
            display.blit(text_surface, (self.info_panel_x, y_pos))
    
    def _get_info_lines(self, bot):
        """Obtener líneas de información del robot"""
        info_lines = []
        
        # Información básica
        info_lines.append((f"Batería: {bot.battery:.1f}%", self._get_battery_color(bot.battery)))
        info_lines.append((f"Recogidos: {bot.collected_count}/{config.NUM_GOALS}", self.colors['text']))
        
        # Progreso de recolección
        if bot.is_collecting:
            progress = (bot.collection_timer / config.COLLECTION_TIME) * 100
            info_lines.append((f"Progreso: {progress:.0f}%", self.colors['collecting']))
        
        # Información del algoritmo
        if bot.search_mode:
            stats = bot.search_algorithm.get_stats()
            info_lines.append((f"Objetos conocidos: {stats['known_objects']}", self.colors['text_secondary']))
            info_lines.append((f"Tiene objetivo: {'Sí' if stats['has_target'] else 'No'}", self.colors['text_secondary']))
        
        return info_lines
    
    def _get_battery_color(self, battery_level):
        """Obtener color según el nivel de batería"""
        if battery_level > 50:
            return self.colors['charging']
        elif battery_level > 20:
            return self.colors['needs_charging']
        else:
            return self.colors['low_battery']
    
    def _draw_status_display(self, display, bot):
        """Dibujar estado actual del robot"""
        status_text, status_color = self._get_robot_status(bot)
        
        # Fondo para el estado
        status_surface = self.font_normal.render(status_text, True, status_color)
        status_rect = status_surface.get_rect()
        status_rect.x = self.info_panel_x
        status_rect.y = self.info_panel_y + 150
        
        # Fondo semitransparente
        bg_rect = pg.Rect(status_rect.x - 5, status_rect.y - 5, status_rect.width + 10, status_rect.height + 10)
        pg.draw.rect(display, (0, 0, 0, 128), bg_rect, 0, 3)
        
        display.blit(status_surface, status_rect)
    
    def _get_robot_status(self, bot):
        """Obtener texto y color del estado del robot"""
        if bot.is_charging:
            return "Estado: Cargando", self.colors['charging']
        elif bot.needs_charging:
            return "Estado: Buscando carga", self.colors['needs_charging']
        elif bot.interrupted_collection:
            return "Estado: Regresando a recoger", self.colors['interrupted']
        elif bot.is_collecting:
            progress = (bot.collection_timer / config.COLLECTION_TIME) * 100
            return f"Estado: Recogiendo ({progress:.0f}%)", self.colors['collecting']
        elif bot.battery <= 0:
            return "Estado: Sin batería", self.colors['low_battery']
        elif bot.search_mode and bot.search_algorithm.current_target:
            return "Estado: Buscando objetivo", self.colors['exploring']
        else:
            return "Estado: Explorando", self.colors['text']
    
    def handle_click(self, pos):
        """Manejar clics en botones"""
        if self.inicio_button_rect.collidepoint(pos):
            return 'inicio'
        elif self.detener_button_rect.collidepoint(pos):
            return 'detener'
        elif self.reinicio_button_rect.collidepoint(pos):
            return 'reinicio'
        return None
    
    def get_button_info(self):
        """Obtener información de todos los botones"""
        return {
            'inicio': {'rect': self.inicio_button_rect, 'color': self.colors['inicio']},
            'detener': {'rect': self.detener_button_rect, 'color': self.colors['detener']},
            'reinicio': {'rect': self.reinicio_button_rect, 'color': self.colors['reinicio']}
        }
