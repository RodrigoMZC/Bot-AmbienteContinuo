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
    
    def draw(self, screen, world: DiscreteWorld, agent: IntelligentAgent, status: str):
        """Dibujar interfaz"""
        ui_x = CFG.GRID_WIDTH * CFG.CELL_SIZE + 20
        
        # Información del agente
        info_y = 50
        cost_info = f"Costo del camino: {agent.path_cost:.1f}" if hasattr(agent, 'path_cost') and agent.goal_found else ""
        info_texts = [
            f"Agente: ({agent.position[0]}, {agent.position[1]})",
            f"Objetivo: ({world.goal_pos[0]}, {world.goal_pos[1]})",
            f"Movimientos: {agent.moves_count}",
            f"Objetivo encontrado: {'Sí' if agent.goal_found else 'No'}",
            f"Estado: {status}",
            cost_info,
            "",
            "Controles:",
            "R - Reiniciar simulación",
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
            (100, 255, 100), (255, 255, 255),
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