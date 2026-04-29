# -*- coding: utf-8 -*-
import pygame
import config
from game_core import Entity
from asset_loader import AssetLoader

class Part(Entity):
    def __init__(self, part_type, x=0, y=0):
        super().__init__(x, y, 32, 32)
        self.part_type = part_type
        
        part_info = config.PART_TYPES.get(part_type, {})
        self.name = part_info.get('name', part_type)
        self.value = part_info.get('value', 0)
        self.color = part_info.get('color', (128, 128, 128))
        
        loader = AssetLoader()
        self.image = loader.get_part(part_type)
        if not self.image:
            self.image = self.create_fallback_image()
    
    def create_fallback_image(self):
        surface = pygame.Surface((32, 32), pygame.SRCALPHA)
        draw = pygame.draw
        
        highlight_color = tuple(min(255, c + 40) for c in self.color)
        shadow_color = tuple(max(0, c - 20) for c in self.color)
        
        draw.rect(surface, self.color, (4, 4, 24, 24))
        draw.rect(surface, highlight_color, (6, 6, 20, 20))
        draw.rect(surface, shadow_color, (8, 8, 16, 16))
        
        return surface
    
    def update(self, dt):
        pass
    
    def render(self, surface):
        if self.image:
            surface.blit(self.image, (self.x, self.y))
        else:
            pygame.draw.rect(surface, self.color, (self.x, self.y, 32, 32))
    
    def __str__(self):
        return f'Part({self.part_type}, value={self.value})'

class Inventory:
    def __init__(self):
        self.items = {}
        self.max_slots = 100
    
    def add_item(self, part_type, quantity=1):
        if part_type not in self.items:
            self.items[part_type] = 0
        self.items[part_type] += quantity
        return True
    
    def remove_item(self, part_type, quantity=1):
        if part_type not in self.items:
            return False
        if self.items[part_type] < quantity:
            return False
        self.items[part_type] -= quantity
        if self.items[part_type] == 0:
            del self.items[part_type]
        return True
    
    def get_quantity(self, part_type):
        return self.items.get(part_type, 0)
    
    def has_items(self, requirements):
        for part_type, quantity in requirements.items():
            if self.get_quantity(part_type) < quantity:
                return False
        return True
    
    def consume_items(self, requirements):
        if not self.has_items(requirements):
            return False
        for part_type, quantity in requirements.items():
            self.remove_item(part_type, quantity)
        return True
    
    def get_total_value(self):
        total = 0
        for part_type, quantity in self.items.items():
            part_info = config.PART_TYPES.get(part_type, {})
            value = part_info.get('value', 0)
            total += value * quantity
        return total
    
    def clear(self):
        self.items = {}
    
    def __str__(self):
        return f'Inventory({len(self.items)} types)'

class OutputBuffer:
    def __init__(self, max_capacity=5):
        self.items = []
        self.max_capacity = max_capacity
    
    def add(self, part):
        if len(self.items) < self.max_capacity:
            self.items.append(part)
            return True
        return False
    
    def remove(self):
        if self.items:
            return self.items.pop(0)
        return None
    
    def is_full(self):
        return len(self.items) >= self.max_capacity
    
    def is_empty(self):
        return len(self.items) == 0
    
    def count(self):
        return len(self.items)
    
    def clear(self):
        self.items = []

class InputBuffer:
    def __init__(self):
        self.items = {}
        self.required_types = []
    
    def set_requirements(self, requirements):
        self.required_types = list(requirements.keys())
    
    def add(self, part_type):
        if part_type not in self.items:
            self.items[part_type] = 0
        self.items[part_type] += 1
    
    def has_all(self, requirements):
        for part_type, quantity in requirements.items():
            if self.items.get(part_type, 0) < quantity:
                return False
        return True
    
    def consume(self, requirements):
        if not self.has_all(requirements):
            return False
        for part_type, quantity in requirements.items():
            self.items[part_type] -= quantity
            if self.items[part_type] == 0:
                del self.items[part_type]
        return True
    
    def get_count(self, part_type):
        return self.items.get(part_type, 0)
    
    def clear(self):
        self.items = {}
