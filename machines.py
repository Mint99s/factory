# -*- coding: utf-8 -*-
import pygame
import random
import config
from game_core import GridEntity, get_game
from asset_loader import AssetLoader
from parts import Part, InputBuffer, OutputBuffer
from conveyor import DIRECTIONS, OPPOSITE_DIRECTION

class Machine(GridEntity):
    def __init__(self, grid_x, grid_y, machine_type):
        super().__init__(grid_x, grid_y)
        self.machine_type = machine_type
        self.is_machine = True
        
        machine_info = config.MACHINE_TYPES.get(machine_type, {})
        self.name = machine_info.get('name', 'Unknown')
        self.base_price = machine_info.get('base_price', 100)
        self.base_speed = machine_info.get('base_speed', 1.0)
        self.produces = machine_info.get('produces', [])
        self.input_requirements = machine_info.get('input', [[]])
        self.output_types = machine_info.get('output', [])
        self.color = machine_info.get('color', (100, 100, 120))
        self.max_level = machine_info.get('max_level', 5)
        self.upgrade_cost_multiplier = machine_info.get('upgrade_cost_multiplier', 1.5)
        self.base_fail_chance = machine_info.get('fail_chance', 0.001)
        
        self.level = 1
        self.is_broken = False
        self.repair_progress = 0.0
        self.being_repaired = False
        
        self.speed = self.base_speed
        self.fail_chance = self.base_fail_chance
        
        self.input_buffer = InputBuffer()
        self.output_buffer = OutputBuffer(max_capacity=5)
        self.processing = False
        self.processing_progress = 0.0
        self.current_input_idx = 0
        
        self.has_input = bool(self.input_requirements and self.input_requirements[0])
        
        if self.has_input:
            req_list = self.input_requirements[0]
            req_dict = {part_type: req_list.count(part_type) for part_type in req_list}
            self.input_buffer.set_requirements(req_dict)
        
        loader = AssetLoader()
        self.image = loader.get_machine(machine_type)
        self.broken_image = loader.get_machine(machine_type, broken=True)
        if not self.image:
            self.image = self.create_fallback_image(False)
        if not self.broken_image:
            self.broken_image = self.create_fallback_image(True)
    
    def create_fallback_image(self, broken=False):
        surface = pygame.Surface((config.TILE_SIZE, config.TILE_SIZE), pygame.SRCALPHA)
        draw = pygame.draw
        
        highlight_color = tuple(min(255, c + 30) for c in self.color)
        shadow_color = tuple(max(0, c - 30) for c in self.color)
        
        draw.rect(surface, self.color, (4, 8, config.TILE_SIZE-8, config.TILE_SIZE-16))
        draw.rect(surface, highlight_color, (6, 10, config.TILE_SIZE-12, config.TILE_SIZE-20))
        draw.rect(surface, shadow_color, (8, 12, config.TILE_SIZE-16, config.TILE_SIZE-24))
        
        draw.rect(surface, self.color, (10, 14, config.TILE_SIZE-20, config.TILE_SIZE-28))
        
        indicator_color = (100, 255, 100) if not broken else (255, 100, 100)
        draw.ellipse(surface, indicator_color, (config.TILE_SIZE-18, 12, 6, 6))
        
        if broken:
            draw.line(surface, (255, 0, 0), (10, 10), (config.TILE_SIZE-10, config.TILE_SIZE-10), 3)
            draw.line(surface, (255, 0, 0), (config.TILE_SIZE-10, 10), (10, config.TILE_SIZE-10), 3)
        
        return surface
    
    def upgrade(self):
        if self.level >= self.max_level:
            return False
        
        upgrade_cost = self.get_upgrade_cost()
        game = get_game()
        
        if game.spend_money(upgrade_cost):
            self.level += 1
            self.speed = self.base_speed * (1 + (self.level - 1) * 0.3)
            self.fail_chance = self.base_fail_chance * (1 - (self.level - 1) * 0.1)
            return True
        
        return False
    
    def get_upgrade_cost(self):
        return int(self.base_price * (self.upgrade_cost_multiplier ** self.level))
    
    def get_adjacent_entities(self):
        game = get_game()
        adjacent = {}
        for direction, (dx, dy) in DIRECTIONS.items():
            adjacent_grid_x = self.grid_x + dx
            adjacent_grid_y = self.grid_y + dy
            entity = game.get_grid_entity(adjacent_grid_x, adjacent_grid_y)
            if entity:
                adjacent[direction] = entity
        return adjacent
    
    def can_accept_input_from_direction(self, part, from_direction):
        if self.is_broken:
            return False
        
        for req_list in self.input_requirements:
            if part.part_type in req_list:
                return True
        
        return False
    
    def can_accept_input(self, part):
        if self.is_broken:
            return False
        
        for req_list in self.input_requirements:
            for part_type in req_list:
                if part.part_type == part_type:
                    return True
        
        return False
    
    def accept_input(self, part):
        if not self.can_accept_input(part):
            return False
        
        self.input_buffer.add(part.part_type)
        return True
    
    def try_pull_inputs(self):
        if not self.has_input:
            return
        
        adjacent = self.get_adjacent_entities()
        
        for direction, entity in adjacent.items():
            if hasattr(entity, 'is_conveyor') and entity.is_conveyor:
                for item_data in entity.items_on_belt[:]:
                    item = item_data['item']
                    if self.can_accept_input(item):
                        if self.accept_input(item):
                            if item_data in entity.items_on_belt:
                                entity.items_on_belt.remove(item_data)
                            break
    
    def try_push_outputs(self):
        if self.output_buffer.is_empty():
            return
        
        adjacent = self.get_adjacent_entities()
        
        while not self.output_buffer.is_empty():
            part = self.output_buffer.items[0]
            pushed = False
            
            for direction, entity in adjacent.items():
                if hasattr(entity, 'is_conveyor') and entity.is_conveyor:
                    if entity.can_accept_item_from_direction(OPPOSITE_DIRECTION.get(direction, 'right')):
                        if entity.add_item(part, OPPOSITE_DIRECTION.get(direction, 'right')):
                            self.output_buffer.remove()
                            pushed = True
                            break
                elif hasattr(entity, 'is_machine') and entity.is_machine:
                    if entity.can_accept_input_from_direction(part, OPPOSITE_DIRECTION.get(direction, 'right')):
                        if entity.accept_input(part):
                            self.output_buffer.remove()
                            pushed = True
                            break
            
            if not pushed:
                break
    
    def check_breakdown(self):
        if self.is_broken:
            return
        
        if random.random() < self.fail_chance:
            self.is_broken = True
            self.processing = False
    
    def repair(self, dt, repair_speed):
        if not self.is_broken:
            return True
        
        self.being_repaired = True
        self.repair_progress += repair_speed * dt
        
        if self.repair_progress >= 1.0:
            self.is_broken = False
            self.being_repaired = False
            self.repair_progress = 0.0
            return True
        
        return False
    
    def start_repair(self):
        self.being_repaired = True
    
    def stop_repair(self):
        self.being_repaired = False
    
    def update(self, dt):
        if self.is_broken:
            return
        
        self.check_breakdown()
        
        if self.machine_type == 'miner':
            self.update_miner(dt)
        else:
            self.update_processor(dt)
        
        self.try_push_outputs()
    
    def update_miner(self, dt):
        if self.output_buffer.is_full():
            return
        
        if not self.processing:
            self.processing = True
            self.processing_progress = 0.0
        
        self.processing_progress += self.speed * dt
        
        if self.processing_progress >= 1.0:
            self.processing_progress = 0.0
            self.processing = False
            
            if self.produces:
                part_type = random.choice(self.produces)
                part = Part(part_type)
                self.output_buffer.add(part)
                
                game = get_game()
                game.update_stats(part_type=part_type)
    
    def update_processor(self, dt):
        if not self.processing:
            if self.output_buffer.is_full():
                return
            
            self.try_pull_inputs()
            
            for i, req_list in enumerate(self.input_requirements):
                requirements = {}
                for part_type in req_list:
                    requirements[part_type] = requirements.get(part_type, 0) + 1
                
                if self.input_buffer.has_all(requirements):
                    self.input_buffer.consume(requirements)
                    self.current_input_idx = i
                    self.processing = True
                    self.processing_progress = 0.0
                    break
        else:
            self.processing_progress += self.speed * dt
            
            if self.processing_progress >= 1.0:
                self.processing_progress = 0.0
                self.processing = False
                
                for part_type in self.output_types:
                    part = Part(part_type)
                    self.output_buffer.add(part)
                    
                    game = get_game()
                    game.update_stats(part_type=part_type)
    
    def render(self, surface):
        if self.is_broken:
            surface.blit(self.broken_image, (self.x, self.y))
        else:
            surface.blit(self.image, (self.x, self.y))
        
        if self.processing and not self.is_broken:
            progress_rect = pygame.Rect(
                self.x + 8,
                self.y + config.TILE_SIZE - 16,
                config.TILE_SIZE - 16,
                8
            )
            pygame.draw.rect(surface, (50, 50, 70), progress_rect)
            
            progress_width = int((config.TILE_SIZE - 20) * self.processing_progress)
            progress_fill = pygame.Rect(
                self.x + 10,
                self.y + config.TILE_SIZE - 14,
                progress_width,
                4
            )
            pygame.draw.rect(surface, (100, 255, 100), progress_fill)
        
        if self.being_repaired:
            repair_rect = pygame.Rect(
                self.x + 8,
                self.y + 4,
                config.TILE_SIZE - 16,
                8
            )
            pygame.draw.rect(surface, (50, 50, 70), repair_rect)
            
            repair_width = int((config.TILE_SIZE - 20) * self.repair_progress)
            repair_fill = pygame.Rect(
                self.x + 10,
                self.y + 6,
                repair_width,
                4
            )
            pygame.draw.rect(surface, (255, 200, 50), repair_fill)
        
        level_font = pygame.font.SysFont(None, 14)
        level_text = level_font.render(f'Lv.{self.level}', True, (255, 255, 255))
        surface.blit(level_text, (self.x + config.TILE_SIZE - 32, self.y + 4))
    
    def get_info(self):
        return {
            'type': self.machine_type,
            'name': self.name,
            'level': self.level,
            'max_level': self.max_level,
            'upgrade_cost': self.get_upgrade_cost(),
            'is_broken': self.is_broken,
            'processing': self.processing,
            'processing_progress': self.processing_progress,
            'input_buffer': dict(self.input_buffer.items),
            'output_count': self.output_buffer.count(),
        }

def create_machine(grid_x, grid_y, machine_type):
    return Machine(grid_x, grid_y, machine_type)
