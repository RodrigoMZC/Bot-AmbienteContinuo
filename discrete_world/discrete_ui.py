"""
=================================================================
INTERFAZ GRÁFICA DE USUARIO
Manejo de botones, visualización y eventos de UI
=================================================================
"""

import pygame as pg
from discrete_config import CFG, TerrainType
from discrete_world import DiscreteWorld
from discrete_agent import IntelligentAgent

# =====================
# INTERFAZ GRÁFICA
# =====================

class GameUI:
    def __init__(self):
        self.font = pg.font.Font(None, 24)
        self.font_small = pg.font.Font(None, 20)
        self.buttons = {
            'reset': pg.Rect(CFG.GRID_WIDTH * CFG.CELL_SIZE + 20, 50, 120, 40),
            'step': pg.Rect(CFG.GRID_WIDTH * CFG.CELL_SIZE + 20, 100, 120, 40),
            'auto': pg.Rect(CFG.GRID_WIDTH * CFG.CELL_SIZE + 20, 150, 120, 40)
        }
        self.auto_mode = False
    
    def draw(self, screen, world: DiscreteWorld, agent: IntelligentAgent, status: str):
        """Dibujar interfaz"""
        ui_x = CFG.GRID_WIDTH * CFG.CELL_SIZE + 20
        
        # Botones
        button_colors = {'reset': (200, 0, 0), 'step': (0, 150, 0), 'auto': (0, 0, 200)}
        button_labels = {'reset': 'Reset', 'step': 'Step', 'auto': 'Auto'}
        
        if self.auto_mode:
            button_colors['auto'] = (0, 100, 200)
            button_labels['auto'] = 'Stop'
        
        for name, rect in self.buttons.items():
            pg.draw.rect(screen, button_colors[name], rect, border_radius=5)
            pg.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=5)
            text = self.font.render(button_labels[name], True, (255, 255, 255))
            text_rect = text.get_rect(center=rect.center)
            screen.blit(text, text_rect)
        
        # Información del agente
        info_y = 220
        cost_info = f"Costo del camino: {agent.path_cost:.1f}" if hasattr(agent, 'path_cost') and agent.goal_found else ""
        info_texts = [
            f"Agente: ({agent.position[0]}, {agent.position[1]})",
            f"Objetivo: ({world.goal_pos[0]}, {world.goal_pos[1]})",
            f"Movimientos: {agent.moves_count}",
            f"Objetivo encontrado: {'Sí' if agent.goal_found else 'No'}",
            f"Estado: {status}",
            cost_info,
            "",
            "Visualización:",
            "■ Área conocida (brillante)",
            "■ Área desconocida (tenue)",
            "○ Rango de visión del agente",
            "▦ Área de búsqueda (verde)",
            "━ Camino final (dorado)",
            "",
            "Terrenos:",
            "■ Vacío (costo: 1.0)",
            "■ Hierba (costo: 1.5)", 
            "■ Agua (costo: 3.0)",
            "■ Montaña (costo: 5.0)",
            "■ Obstáculo (∞)",
            "■ Objetivo (visible)",
            "■ Agente"
        ]
        
        colors = [
            (255, 255, 255), (255, 223, 0), (255, 255, 255), (255, 255, 255), (255, 255, 255), 
            (255, 215, 0) if cost_info else (255, 255, 255), (255, 255, 255),
            (255, 255, 255),
            (200, 200, 200), (100, 100, 100), (0, 255, 255), (144, 238, 144), (255, 215, 0), (255, 255, 255),
            (255, 255, 255),
            CFG.COLORS[TerrainType.VACIO],
            CFG.COLORS[TerrainType.HIERBA],
            CFG.COLORS[TerrainType.AGUA],
            CFG.COLORS[TerrainType.MONTAÑA],
            CFG.COLORS[TerrainType.OBSTACULO],
            CFG.COLORS[TerrainType.OBJETIVO],
            CFG.COLORS[TerrainType.AGENTE]
        ]
        
        for i, (text, color) in enumerate(zip(info_texts, colors)):
            if text:
                surf = self.font_small.render(text, True, color)
                screen.blit(surf, (ui_x, info_y + i * 22))
    
    def handle_click(self, pos):
        """Manejar clics en botones"""
        for name, rect in self.buttons.items():
            if rect.collidepoint(pos):
                if name == 'auto':
                    self.auto_mode = not self.auto_mode
                return name
        return None