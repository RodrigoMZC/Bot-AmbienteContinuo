"""
=================================================================
MUNDO DISCRETO
Generación y manejo del mundo discreto con diferentes terrenos
=================================================================
"""

import random
import numpy as np
from discrete_config import CFG, TerrainType

# =====================
# MUNDO DISCRETO
# =====================

class DiscreteWorld:
    def __init__(self):
        self.grid = np.zeros((CFG.GRID_HEIGHT, CFG.GRID_WIDTH), dtype=int)
        self.agent_pos = (0, 0)
        self.goal_pos = (0, 0)
        self.generate_world()
        
    def generate_world(self):
        """Generar mundo aleatorio con diferentes terrenos"""
        # Generar terrenos base
        for y in range(CFG.GRID_HEIGHT):
            for x in range(CFG.GRID_WIDTH):
                rand = random.random()
                cumulative = 0
                
                for terrain_type, prob in CFG.TERRAIN_PROBS.items():
                    cumulative += prob
                    if rand <= cumulative:
                        self.grid[y, x] = terrain_type.value
                        break
        
        # Colocar agente en posición aleatoria libre
        self.place_agent()
        
        # Colocar objetivo en posición aleatoria libre (lejos del agente)
        self.place_goal()
    
    def place_agent(self):
        """Colocar agente en posición libre"""
        while True:
            x = random.randint(0, CFG.GRID_WIDTH - 1)
            y = random.randint(0, CFG.GRID_HEIGHT - 1)
            if self.is_free_space(x, y):
                self.agent_pos = (x, y)
                break
    
    def place_goal(self):
        """Colocar objetivo lejos del agente"""
        max_attempts = 100
        best_pos = None
        best_distance = 0
        
        for _ in range(max_attempts):
            x = random.randint(0, CFG.GRID_WIDTH - 1)
            y = random.randint(0, CFG.GRID_HEIGHT - 1)
            
            if self.is_free_space(x, y):
                distance = abs(x - self.agent_pos[0]) + abs(y - self.agent_pos[1])
                if distance > best_distance:
                    best_distance = distance
                    best_pos = (x, y)
        
        if best_pos:
            self.goal_pos = best_pos
        else:
            # Fallback: cualquier posición libre
            while True:
                x = random.randint(0, CFG.GRID_WIDTH - 1)
                y = random.randint(0, CFG.GRID_HEIGHT - 1)
                if self.is_free_space(x, y):
                    self.goal_pos = (x, y)
                    break
    
    def is_free_space(self, x: int, y: int) -> bool:
        """Verificar si una posición está libre (no es obstáculo)"""
        if not (0 <= x < CFG.GRID_WIDTH and 0 <= y < CFG.GRID_HEIGHT):
            return False
        terrain = TerrainType(self.grid[y, x])
        return terrain != TerrainType.OBSTACULO
    
    def get_terrain_at(self, x: int, y: int) -> TerrainType:
        """Obtener tipo de terreno en posición"""
        if not (0 <= x < CFG.GRID_WIDTH and 0 <= y < CFG.GRID_HEIGHT):
            return TerrainType.OBSTACULO
        return TerrainType(self.grid[y, x])
    
    def reset_world(self):
        """Regenerar mundo"""
        self.generate_world()