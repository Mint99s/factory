# -*- coding: utf-8 -*-
import pygame
import config

class Entity:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        self.active = True
    
    def update(self, dt):
        pass
    
    def render(self, surface):
        pass
    
    def get_rect(self):
        return self.rect
    
    def set_position(self, x, y):
        self.x = x
        self.y = y
        self.rect.x = x
        self.rect.y = y
    
    def colliderect(self, other):
        return self.rect.colliderect(other.rect)
    
    def collidepoint(self, pos):
        return self.rect.collidepoint(pos)

class GridEntity(Entity):
    def __init__(self, grid_x, grid_y, grid_size=config.TILE_SIZE):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.grid_size = grid_size
        
        x = grid_x * grid_size
        y = grid_y * grid_size
        super().__init__(x, y, grid_size, grid_size)
        
        self.image = None
    
    def set_image(self, image):
        self.image = image
    
    def render(self, surface):
        if self.image:
            surface.blit(self.image, (self.x, self.y))
    
    def set_grid_position(self, grid_x, grid_y):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.set_position(grid_x * self.grid_size, grid_y * self.grid_size)

class GameState:
    PLAYING = 'playing'
    PAUSED = 'paused'
    SETTLEMENT = 'settlement'
    MENU = 'menu'

class Game:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized') and self._initialized:
            return
        
        pygame.init()
        pygame.font.init()
        
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption('机械工厂流水线模拟')
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU
        
        self.money = config.STARTING_MONEY
        self.day = 1
        self.day_time = 0.0
        
        self.entities = []
        self.grid_entities = {}
        
        self.parts = []
        self.machines = []
        self.conveyors = []
        self.workers = []
        
        self.orders = []
        self.completed_orders = 0
        
        self.stats = {
            'parts_produced': {},
            'money_earned': 0,
            'money_spent': 0,
            'machines_built': 0,
            'orders_completed': 0,
            'breakdowns_repaired': 0,
        }
        
        self._initialized = True
    
    def add_entity(self, entity):
        self.entities.append(entity)
    
    def remove_entity(self, entity):
        if entity in self.entities:
            self.entities.remove(entity)
    
    def add_grid_entity(self, entity):
        key = (entity.grid_x, entity.grid_y)
        self.grid_entities[key] = entity
        self.add_entity(entity)
        
        if hasattr(entity, 'is_machine') and entity.is_machine:
            self.machines.append(entity)
        elif hasattr(entity, 'is_conveyor') and entity.is_conveyor:
            self.conveyors.append(entity)
    
    def remove_grid_entity(self, grid_x, grid_y):
        key = (grid_x, grid_y)
        if key in self.grid_entities:
            entity = self.grid_entities[key]
            del self.grid_entities[key]
            self.remove_entity(entity)
            
            if hasattr(entity, 'is_machine') and entity.is_machine:
                self.machines.remove(entity)
            elif hasattr(entity, 'is_conveyor') and entity.is_conveyor:
                self.conveyors.remove(entity)
    
    def get_grid_entity(self, grid_x, grid_y):
        return self.grid_entities.get((grid_x, grid_y), None)
    
    def add_worker(self, worker):
        self.workers.append(worker)
        self.add_entity(worker)
    
    def add_part(self, part):
        self.parts.append(part)
        self.add_entity(part)
    
    def remove_part(self, part):
        if part in self.parts:
            self.parts.remove(part)
        self.remove_entity(part)
    
    def add_order(self, order):
        self.orders.append(order)
    
    def update_stats(self, part_type=None, money_earned=0, money_spent=0, 
                     machine_built=False, order_completed=False, breakdown_repaired=False):
        if part_type:
            if part_type not in self.stats['parts_produced']:
                self.stats['parts_produced'][part_type] = 0
            self.stats['parts_produced'][part_type] += 1
        
        self.stats['money_earned'] += money_earned
        self.stats['money_spent'] += money_spent
        
        if machine_built:
            self.stats['machines_built'] += 1
        if order_completed:
            self.stats['orders_completed'] += 1
        if breakdown_repaired:
            self.stats['breakdowns_repaired'] += 1
    
    def spend_money(self, amount):
        if self.money >= amount:
            self.money -= amount
            self.update_stats(money_spent=amount)
            return True
        return False
    
    def earn_money(self, amount):
        self.money += amount
        self.update_stats(money_earned=amount)
    
    def process_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        self.state = GameState.PAUSED
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
                elif event.key == pygame.K_SPACE:
                    if self.state == GameState.PLAYING:
                        self.state = GameState.PAUSED
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
    
    def update(self, dt):
        if self.state != GameState.PLAYING:
            return
        
        self.day_time += dt
        if self.day_time >= config.DAY_DURATION:
            self.start_settlement()
        
        for entity in self.entities[:]:
            if entity.active:
                entity.update(dt)
    
    def render(self):
        self.screen.fill(config.BACKGROUND_COLOR)
        
        for entity in self.entities:
            if entity.active:
                entity.render(self.screen)
        
        pygame.display.flip()
    
    def start_settlement(self):
        self.state = GameState.SETTLEMENT
    
    def finish_settlement(self):
        self.day += 1
        self.day_time = 0.0
        self.state = GameState.PLAYING
        
        self.stats = {
            'parts_produced': {},
            'money_earned': 0,
            'money_spent': 0,
            'machines_built': 0,
            'orders_completed': 0,
            'breakdowns_repaired': 0,
        }
    
    def run(self):
        while self.running:
            dt = self.clock.tick(config.FPS) / 1000.0
            
            self.process_events()
            self.update(dt)
            self.render()
        
        pygame.quit()
        sys.exit()

def get_game():
    return Game()
