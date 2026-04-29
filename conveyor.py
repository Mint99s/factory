# -*- coding: utf-8 -*-
import pygame
import config
from game_core import GridEntity, get_game
from asset_loader import AssetLoader

DIRECTIONS = {
    'right': (1, 0),
    'down': (0, 1),
    'left': (-1, 0),
    'up': (0, -1)
}

OPPOSITE_DIRECTION = {
    'right': 'left',
    'left': 'right',
    'up': 'down',
    'down': 'up'
}

class Conveyor(GridEntity):
    def __init__(self, grid_x, grid_y, direction='right'):
        super().__init__(grid_x, grid_y)
        self.direction = direction
        self.is_conveyor = True
        self.speed = config.CONVEYOR_SPEED
        self.items_on_belt = []
        
        loader = AssetLoader()
        self.image = loader.get_conveyor(direction)
        if not self.image:
            self.image = self.create_fallback_image()
    
    def create_fallback_image(self):
        surface = pygame.Surface((config.TILE_SIZE, config.TILE_SIZE), pygame.SRCALPHA)
        draw = pygame.draw
        
        base_color = (100, 100, 120)
        highlight_color = (150, 150, 170)
        belt_color = (80, 80, 100)
        
        draw.rect(surface, base_color, (4, 16, config.TILE_SIZE-8, config.TILE_SIZE-32))
        draw.rect(surface, belt_color, (6, 18, config.TILE_SIZE-12, config.TILE_SIZE-36))
        
        draw.rect(surface, highlight_color, (2, 12, config.TILE_SIZE-4, 8))
        draw.rect(surface, highlight_color, (2, config.TILE_SIZE-20, config.TILE_SIZE-4, 8))
        
        arrow_color = (200, 200, 220)
        if self.direction == 'right':
            draw.polygon(surface, arrow_color, [(config.TILE_SIZE-20, 32), (config.TILE_SIZE-10, 32), (config.TILE_SIZE-15, 24)])
            draw.rect(surface, arrow_color, (10, 30, config.TILE_SIZE-30, 4))
        elif self.direction == 'left':
            draw.polygon(surface, arrow_color, [(20, 32), (10, 32), (15, 24)])
            draw.rect(surface, arrow_color, (20, 30, config.TILE_SIZE-30, 4))
        elif self.direction == 'down':
            draw.polygon(surface, arrow_color, [(32, config.TILE_SIZE-20), (32, config.TILE_SIZE-10), (40, config.TILE_SIZE-15)])
            draw.rect(surface, arrow_color, (30, 10, 4, config.TILE_SIZE-30))
        elif self.direction == 'up':
            draw.polygon(surface, arrow_color, [(32, 20), (32, 10), (40, 15)])
            draw.rect(surface, arrow_color, (30, 20, 4, config.TILE_SIZE-30))
        
        return surface
    
    def get_next_position(self):
        dx, dy = DIRECTIONS[self.direction]
        return self.grid_x + dx, self.grid_y + dy
    
    def can_accept_item_from_direction(self, from_direction):
        if len(self.items_on_belt) >= 2:
            return False
        return True
    
    def can_accept_item(self, item):
        if len(self.items_on_belt) >= 2:
            return False
        return True
    
    def add_item(self, item, from_direction=None):
        if len(self.items_on_belt) < 2:
            progress = 0.0
            if from_direction and from_direction == OPPOSITE_DIRECTION.get(self.direction):
                progress = 0.0
            elif from_direction:
                progress = 0.5
            
            self.items_on_belt.append({
                'item': item,
                'progress': progress
            })
            return True
        return False
    
    def update(self, dt):
        game = get_game()
        
        to_remove = []
        for item_data in self.items_on_belt:
            item = item_data['item']
            item_data['progress'] += self.speed * dt
            
            if item_data['progress'] >= 1.0:
                next_grid_x, next_grid_y = self.get_next_position()
                next_entity = game.get_grid_entity(next_grid_x, next_grid_y)
                
                if next_entity:
                    if hasattr(next_entity, 'is_machine') and next_entity.is_machine:
                        if next_entity.can_accept_input_from_direction(item, OPPOSITE_DIRECTION.get(self.direction, 'right')):
                            next_entity.accept_input(item)
                            to_remove.append(item_data)
                    elif hasattr(next_entity, 'is_conveyor') and next_entity.is_conveyor:
                        if next_entity.can_accept_item_from_direction(OPPOSITE_DIRECTION.get(self.direction, 'right')):
                            if next_entity.add_item(item, OPPOSITE_DIRECTION.get(self.direction, 'right')):
                                to_remove.append(item_data)
                
                if item_data not in to_remove:
                    item_data['progress'] = 1.0
        
        for item_data in to_remove:
            if item_data in self.items_on_belt:
                self.items_on_belt.remove(item_data)
    
    def render(self, surface):
        super().render(surface)
        
        for item_data in self.items_on_belt:
            item = item_data['item']
            progress = item_data['progress']
            
            dx, dy = DIRECTIONS[self.direction]
            offset_x = dx * progress * config.TILE_SIZE
            offset_y = dy * progress * config.TILE_SIZE
            
            item_pos_x = self.x + offset_x + config.TILE_SIZE // 2 - 16
            item_pos_y = self.y + offset_y + config.TILE_SIZE // 2 - 16
            
            if item.image:
                surface.blit(item.image, (item_pos_x, item_pos_y))
            else:
                pygame.draw.rect(surface, item.color, (item_pos_x, item_pos_y, 32, 32))
    
    def rotate(self):
        directions_list = list(DIRECTIONS.keys())
        current_idx = directions_list.index(self.direction)
        next_idx = (current_idx + 1) % len(directions_list)
        self.direction = directions_list[next_idx]
        
        loader = AssetLoader()
        self.image = loader.get_conveyor(self.direction)
        if not self.image:
            self.image = self.create_fallback_image()
