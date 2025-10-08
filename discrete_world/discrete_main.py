"""
=================================================================
SIMULADOR PRINCIPAL - MUNDO DISCRETO
Punto de entrada principal del simulador con agente inteligente
=================================================================
"""

import pygame as pg
import sys
from discrete_config import CFG, TerrainType
from discrete_world import DiscreteWorld
from discrete_agent import IntelligentAgent
from discrete_ui import GameUI
from discrete_pathfinding import AStarPathfinder

# =====================
# SIMULADOR PRINCIPAL
# =====================

class DiscreteSimulator:
    def __init__(self):
        pg.init()
        self.screen = pg.display.set_mode((CFG.SCREEN_WIDTH, CFG.SCREEN_HEIGHT))
        pg.display.set_caption("Mundo Discreto - Agente Inteligente con A*")
        self.clock = pg.time.Clock()
        
        self.world = DiscreteWorld()
        self.agent = IntelligentAgent(self.world)
        self.ui = GameUI()
        
        # Pathfinder para calcular camino óptimo
        self.optimal_pathfinder = AStarPathfinder()
        
        self.running = True
        self.status = "INICIADO"
    
    def calculate_optimal_path(self):
        """Calcular el camino más corto desde el agente hasta el objetivo"""
        return self.optimal_pathfinder.find_path(
            self.world.grid, 
            self.agent.position, 
            self.world.goal_pos
        )
    
    def draw_world(self):
        """Dibujar mundo discreto"""
        for y in range(CFG.GRID_HEIGHT):
            for x in range(CFG.GRID_WIDTH):
                rect = pg.Rect(x * CFG.CELL_SIZE, y * CFG.CELL_SIZE, 
                             CFG.CELL_SIZE, CFG.CELL_SIZE)
                
                # Obtener el terreno real del mundo (siempre visible para el usuario)
                real_terrain = TerrainType(self.world.grid[y, x])
                base_color = CFG.COLORS[real_terrain]
                
                # Determinar si el agente conoce esta celda
                agent_knows = self.agent.known_map[y, x] != -1
                
                if agent_knows:
                    # Área conocida por el agente - color normal
                    color = base_color
                    border_color = (0, 0, 0)
                    border_width = 1
                else:
                    # Área desconocida por el agente - color más oscuro/tenue
                    color = tuple(int(c * 0.5) for c in base_color)  # 50% del brillo
                    border_color = (60, 60, 60)  # Borde más tenue
                    border_width = 1
                
                pg.draw.rect(self.screen, color, rect)
                pg.draw.rect(self.screen, border_color, rect, border_width)
        
        # Dibujar objetivo (SIEMPRE visible para el usuario)
        goal_x, goal_y = self.world.goal_pos
        goal_rect = pg.Rect(goal_x * CFG.CELL_SIZE + 5, goal_y * CFG.CELL_SIZE + 5,
                           CFG.CELL_SIZE - 10, CFG.CELL_SIZE - 10)
        
        # Siempre mostrar el objetivo con colores brillantes para el usuario
        pg.draw.rect(self.screen, CFG.COLORS[TerrainType.OBJETIVO], goal_rect, border_radius=8)
        
        # Cambiar el borde según si el agente lo conoce
        if self.agent.goal_found and self.agent.goal_position:
            # Objetivo conocido por el agente - borde blanco brillante
            pg.draw.rect(self.screen, (255, 255, 255), goal_rect, 3, border_radius=8)
        else:
            # Objetivo desconocido por el agente - borde dorado para el usuario
            pg.draw.rect(self.screen, (255, 215, 0), goal_rect, 2, border_radius=8)
        
        # Dibujar agente
        agent_x, agent_y = self.agent.position
        agent_rect = pg.Rect(agent_x * CFG.CELL_SIZE + 3, agent_y * CFG.CELL_SIZE + 3,
                            CFG.CELL_SIZE - 6, CFG.CELL_SIZE - 6)
        pg.draw.rect(self.screen, CFG.COLORS[TerrainType.AGENTE], agent_rect, border_radius=10)
        
        # Dibujar rango de visión del agente (círculo semi-transparente)
        agent_center = (agent_x * CFG.CELL_SIZE + CFG.CELL_SIZE // 2,
                       agent_y * CFG.CELL_SIZE + CFG.CELL_SIZE // 2)
        vision_radius = CFG.VISION_RANGE * CFG.CELL_SIZE
        
        # Crear superficie semi-transparente para el rango de visión
        vision_surface = pg.Surface((vision_radius * 2, vision_radius * 2), pg.SRCALPHA)
        pg.draw.circle(vision_surface, (0, 255, 255, 30), (vision_radius, vision_radius), vision_radius)
        pg.draw.circle(vision_surface, (0, 255, 255, 80), (vision_radius, vision_radius), vision_radius, 2)
        
        # Posicionar la superficie en el agente
        vision_rect = vision_surface.get_rect(center=agent_center)
        self.screen.blit(vision_surface, vision_rect)
        
        # Dibujar espectro de búsqueda (área explorada por A*)
        if hasattr(self.agent, 'pathfinder') and self.agent.pathfinder.explored_nodes:
            for (ex, ey) in self.agent.pathfinder.explored_nodes:
                # Solo mostrar nodos explorados dentro del mapa
                if 0 <= ex < CFG.GRID_WIDTH and 0 <= ey < CFG.GRID_HEIGHT:
                    center = (ex * CFG.CELL_SIZE + CFG.CELL_SIZE // 2,
                             ey * CFG.CELL_SIZE + CFG.CELL_SIZE // 2)
                    
                    # Crear overlay semi-transparente para área explorada
                    explore_rect = pg.Rect(ex * CFG.CELL_SIZE, ey * CFG.CELL_SIZE, 
                                         CFG.CELL_SIZE, CFG.CELL_SIZE)
                    explore_surface = pg.Surface((CFG.CELL_SIZE, CFG.CELL_SIZE), pg.SRCALPHA)
                    explore_surface.fill((144, 238, 144, 80))  # Verde claro semi-transparente
                    self.screen.blit(explore_surface, explore_rect)
        
        # Dibujar camino óptimo encontrado por A* (desde posición inicial hasta objetivo)
        if self.agent.optimal_path and self.agent.goal_found:
            # Crear lista de puntos para la línea completa del camino óptimo
            path_points = []
            
            # Usar el camino óptimo calculado por A*
            for px, py in self.agent.optimal_path:
                center = (px * CFG.CELL_SIZE + CFG.CELL_SIZE // 2,
                         py * CFG.CELL_SIZE + CFG.CELL_SIZE // 2)
                path_points.append(center)
            
            # Dibujar línea del camino óptimo desde el inicio
            if len(path_points) > 1:
                pg.draw.lines(self.screen, (255, 215, 0), False, path_points, 4)  # Línea dorada gruesa
    
    def handle_events(self):
        """Manejar eventos"""
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.running = False
            elif event.type == pg.MOUSEBUTTONDOWN:
                clicked_button = self.ui.handle_click(event.pos)
                if clicked_button == 'reset':
                    self.reset_simulation()
                elif clicked_button == 'step':
                    self.status = self.agent.move_step()
                elif clicked_button == 'auto':
                    pass  # Ya manejado en UI
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_SPACE:
                    self.status = self.agent.move_step()
                elif event.key == pg.K_r:
                    self.reset_simulation()
    
    def reset_simulation(self):
        """Reiniciar simulación"""
        self.world.reset_world()
        self.agent.reset(self.world)
        self.status = "REINICIADO"
        self.ui.auto_mode = False
    
    def update(self):
        """Actualizar simulación"""
        if self.ui.auto_mode and self.status != "OBJETIVO_ALCANZADO":
            self.status = self.agent.move_step()
    
    def run(self):
        """Bucle principal"""
        while self.running:
            self.handle_events()
            self.update()
            
            # Dibujar
            self.screen.fill((60, 60, 60))
            self.draw_world()
            self.ui.draw(self.screen, self.world, self.agent, self.status)
            
            pg.display.flip()
            self.clock.tick(CFG.FPS)
        
        pg.quit()
        sys.exit()

# =====================
# PUNTO DE ENTRADA
# =====================

if __name__ == "__main__":
    simulator = DiscreteSimulator()
    simulator.run()