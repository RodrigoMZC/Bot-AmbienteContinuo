"""
Simulador de Robot Autónomo Optimizado
"""

import pygame as pg
import sys
from bot import Bot
from environment import Environment
from ui import UI
import config


class RobotSimulator:
    """Clase principal que encapsula toda la lógica del simulador"""
    
    def __init__(self):
        """Inicializar el simulador"""
        # Inicializar pygame
        pg.init()
        
        # Configurar pantalla
        self.display = pg.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pg.display.set_caption("Simulador de Robot Autónomo - IA 2025")
        self.clock = pg.time.Clock()
        
        # Inicializar componentes del sistema
        self._initialize_components()
        
        # Variables de control del estado
        self.running = True
        self.bot_active = False
        
    def _initialize_components(self):
        """Inicializar todos los componentes del simulador"""
        self.environment = Environment()
        self.bot = Bot(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2)
        self.ui = UI()
        
    def handle_events(self):
        """Procesar todos los eventos de entrada"""
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.running = False
            elif event.type == pg.MOUSEBUTTONDOWN:
                self._handle_mouse_click(event.pos)
            elif event.type == pg.KEYDOWN:
                self._handle_keyboard_input(event.key)
    
    def _handle_mouse_click(self, pos):
        """Manejar clics del mouse en la interfaz"""
        if self.ui.inicio_button_rect.collidepoint(pos):
            self.bot_active = True
        elif self.ui.detener_button_rect.collidepoint(pos):
            self.bot_active = False
        elif self.ui.reinicio_button_rect.collidepoint(pos):
            self._reset_simulation()
    
    def _handle_keyboard_input(self, key):
        """Manejar entrada del teclado para controles rápidos"""
        if key == pg.K_SPACE:  # Espacio para iniciar/pausar
            self.bot_active = not self.bot_active
        elif key == pg.K_r:  # R para reiniciar
            self._reset_simulation()
        elif key == pg.K_ESCAPE:  # Escape para salir
            self.running = False
    
    def _reset_simulation(self):
        """Reiniciar toda la simulación al estado inicial"""
        self.bot_active = False
        self.bot.reset()
        self.environment.reset()
    
    def update(self):
        """Actualizar el estado del simulador"""
        if self.bot_active:
            self.bot.update(self.environment)
    
    def render(self):
        """Renderizar todos los elementos en pantalla"""
        # Limpiar pantalla con color de fondo
        self.display.fill(config.BACKGROUND_COLOR)
        
        # Dibujar componentes en orden correcto
        self.environment.draw(self.display)
        self.ui.draw(self.display, self.bot)
        self.bot.draw(self.display)
        
        # Actualizar pantalla
        pg.display.flip()
    
    def run(self):
        """Ejecutar el bucle principal del simulador"""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(config.FPS)
        
        self._cleanup()
    
    def _cleanup(self):
        """Limpiar recursos antes de cerrar"""
        pg.quit()
        sys.exit()


def main():
    """Función principal de entrada"""
    try:
        simulator = RobotSimulator()
        simulator.run()
    except KeyboardInterrupt:
        print("\n⚠️  Simulación interrumpida por el usuario")
    except Exception as e:
        print(f"❌ Error en el simulador: {e}")
        import traceback
        traceback.print_exc()
    finally:
        pg.quit()


if __name__ == "__main__":
    main()
