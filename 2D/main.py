import pygame as pg
import sys
from bot import Bot
from environment import Environment
from ui import UI
from escaping_objects import EscapingObjectManager
import config


class RobotSimulator:
    """Clase principal que encapsula toda la lógica del simulador con persecución"""
    
    def __init__(self):
        # Inicializar pygame
        pg.init()
        
        # Configurar pantalla
        self.display = pg.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pg.display.set_caption("Simulador de Robot Autónomo - IA 2025 - Persecución y Escape")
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
        
        # TODOS los objetos son fugitivos ahora - reemplazar objetos estáticos
        # Pasar referencia del ambiente para detección de obstáculos
        self.escaping_objects = EscapingObjectManager(num_objects=10, environment=self.environment)
        self.escaping_objects.start_threading()
        
    def handle_events(self):
        """Procesar eventos de entrada de forma optimizada"""
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.running = False
            elif event.type == pg.MOUSEBUTTONDOWN:
                self._handle_mouse_click(event.pos)
            elif event.type == pg.KEYDOWN:
                self._handle_keyboard_input(event.key)
    
    def _handle_mouse_click(self, pos):
        """Manejar clics del mouse usando detección directa"""
        if self.ui.inicio_button_rect.collidepoint(pos):
            self.bot_active = True
        elif self.ui.detener_button_rect.collidepoint(pos):
            self.bot_active = False
        elif self.ui.reinicio_button_rect.collidepoint(pos):
            self._reset_simulation()
    
    def _handle_keyboard_input(self, key):
        """Manejar entrada del teclado para controles rápidos"""
        key_actions = {
            pg.K_SPACE: lambda: setattr(self, 'bot_active', not self.bot_active),
            pg.K_r: self._reset_simulation,
            pg.K_ESCAPE: lambda: setattr(self, 'running', False)
        }
        
        action = key_actions.get(key)
        if action:
            action()
    
    def _reset_simulation(self):
        """Reiniciar toda la simulación al estado inicial"""
        self.bot_active = False
        self.bot.reset()
        self.environment.reset()
        
        # Reiniciar objetos fugitivos con referencia al ambiente
        self.escaping_objects.environment = self.environment
        self.escaping_objects.reset()
        self.escaping_objects.start_threading()
    
    def update(self):
        """Actualizar el estado del simulador"""
        # Actualizar posición del robot para objetos fugitivos
        self.escaping_objects.update_robot_position(self.bot.x, self.bot.y)
        
        if self.bot_active:
            # Pasar objetos fugitivos al environment para que el robot los vea como objetivos
            self.environment.goals = self._convert_escaping_objects_to_goals()
            
            # Robot funciona normal, pasando objetos fugitivos para persecución
            self.bot.update(self.environment, self.escaping_objects)
            
            # Verificar si el robot "captura" objetos fugitivos al estar cerca
            captured = self.escaping_objects.check_collections(
                self.bot.x, self.bot.y, config.COLLECTION_DISTANCE
            )
            
            # Agregar objetos capturados al contador del robot
            if captured:
                self.bot.collected_count += len(captured)
        
        # Actualizar objetos fugitivos (si no están usando threading)
        if not self.escaping_objects.running:
            self.escaping_objects.update_single_threaded(self.bot.x, self.bot.y)
    
    def render(self):
        """Renderizar todos los elementos en pantalla"""
        # Limpiar pantalla con color de fondo
        self.display.fill(config.BACKGROUND_COLOR)
        
        # Dibujar componentes en orden correcto (Z-order)
        self.environment.draw(self.display)          # Fondo - nivel 1
        self.escaping_objects.draw_all(self.display) # Objetos fugitivos - nivel 2
        self.bot.draw(self.display)                  # Robot y camino - nivel 3 (sin cambios)
        self.ui.draw(self.display, self.bot)         # UI original - nivel 4
        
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
        # Detener hilos de objetos fugitivos
        self.escaping_objects.stop_threading()
        
        pg.quit()
        sys.exit()
    
    def _convert_escaping_objects_to_goals(self):
        """Convertir objetos fugitivos al formato que espera el algoritmo de búsqueda"""
        goals = []
        for obj in self.escaping_objects.objects:
            goal = {
                'x': obj.x,
                'y': obj.y,
                'radio': obj.radius,
                'color': obj.color
            }
            goals.append(goal)
        return goals


def main():
    try:
        simulator = RobotSimulator()
        simulator.run()
    except KeyboardInterrupt:
        print("Simulación interrumpida por el usuario")
    except Exception as e:
        print(f"Error en el simulador: {e}")
        import traceback
        traceback.print_exc()
    finally:
        pg.quit()


if __name__ == "__main__":
    main()
