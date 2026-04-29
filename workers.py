# -*- coding: utf-8 -*-
import pygame
import math
import random
import config
from game_core import Entity, get_game
from asset_loader import AssetLoader

class WorkerState:
    IDLE = 'idle'
    MOVING = 'moving'
    REPAIRING = 'repairing'
    OPERATING = 'operating'

class Worker(Entity):
    def __init__(self, x, y, worker_id=0):
        super().__init__(x, y, config.TILE_SIZE, config.TILE_SIZE)
        self.worker_id = worker_id
        self.state = WorkerState.IDLE
        
        self.speed = config.WORKER_BASE_SPEED * 60
        
        self.target_machine = None
        self.target_x = x
        self.target_y = y
        
        self.repair_time = 0.0
        self.total_repairs = 0
        
        loader = AssetLoader()
        self.image = loader.get_worker()
        self.repair_image = loader.get_worker(repairing=True)
        if not self.image:
            self.image = self.create_fallback_image(False)
        if not self.repair_image:
            self.repair_image = self.create_fallback_image(True)
    
    def create_fallback_image(self, repairing=False):
        surface = pygame.Surface((config.TILE_SIZE, config.TILE_SIZE), pygame.SRCALPHA)
        draw = pygame.draw
        
        skin_color = (255, 220, 180)
        shirt_color = (50, 100, 200)
        hat_color = (255, 200, 0)
        pants_color = (100, 100, 120)
        
        draw.ellipse(surface, skin_color, (20, 8, 24, 24))
        draw.rect(surface, shirt_color, (18, 28, 28, 24))
        draw.rect(surface, hat_color, (12, 0, 40, 12))
        draw.rect(surface, (255, 220, 0), (16, 4, 32, 4))
        
        draw.ellipse(surface, (0, 0, 0), (28, 18, 4, 4))
        draw.ellipse(surface, (0, 0, 0), (36, 18, 4, 4))
        
        draw.rect(surface, skin_color, (10, 32, 8, 12))
        draw.rect(surface, skin_color, (46, 32, 8, 12))
        
        draw.rect(surface, pants_color, (20, 50, 8, 14))
        draw.rect(surface, pants_color, (36, 50, 8, 14))
        
        if repairing:
            draw.rect(surface, (150, 100, 50), (50, 20, 6, 20))
            draw.rect(surface, (100, 100, 100), (48, 18, 10, 6))
        
        return surface
    
    def find_broken_machine(self):
        game = get_game()
        
        broken_machines = []
        for machine in game.machines:
            if machine.is_broken and not machine.being_repaired:
                broken_machines.append(machine)
        
        if not broken_machines:
            return None
        
        closest = None
        min_distance = float('inf')
        
        for machine in broken_machines:
            dx = machine.x - self.x
            dy = machine.y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance < min_distance:
                min_distance = distance
                closest = machine
        
        return closest
    
    def move_to(self, target_x, target_y):
        self.target_x = target_x
        self.target_y = target_y
        self.state = WorkerState.MOVING
    
    def update(self, dt):
        if self.state == WorkerState.IDLE:
            broken_machine = self.find_broken_machine()
            if broken_machine:
                self.target_machine = broken_machine
                self.move_to(broken_machine.x, broken_machine.y)
        
        elif self.state == WorkerState.MOVING:
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance < 5.0:
                self.set_position(self.target_x, self.target_y)
                
                if self.target_machine and self.target_machine.is_broken:
                    self.state = WorkerState.REPAIRING
                    self.target_machine.start_repair()
                else:
                    self.state = WorkerState.IDLE
                    self.target_machine = None
            else:
                move_distance = self.speed * dt
                if distance > 0:
                    move_x = (dx / distance) * move_distance
                    move_y = (dy / distance) * move_distance
                    self.set_position(self.x + move_x, self.y + move_y)
        
        elif self.state == WorkerState.REPAIRING:
            if not self.target_machine or not self.target_machine.is_broken:
                self.state = WorkerState.IDLE
                if self.target_machine:
                    self.target_machine.stop_repair()
                self.target_machine = None
                return
            
            repair_speed = 1.0 / config.WORKER_REPAIR_TIME
            if self.target_machine.repair(dt, repair_speed):
                self.total_repairs += 1
                game = get_game()
                game.update_stats(breakdown_repaired=True)
                
                self.state = WorkerState.IDLE
                self.target_machine = None
    
    def render(self, surface):
        if self.state == WorkerState.REPAIRING:
            surface.blit(self.repair_image, (self.x, self.y))
        else:
            surface.blit(self.image, (self.x, self.y))
        
        if self.state == WorkerState.REPAIRING and self.target_machine:
            progress = self.target_machine.repair_progress
            bar_rect = pygame.Rect(
                self.x + 8,
                self.y - 12,
                config.TILE_SIZE - 16,
                8
            )
            pygame.draw.rect(surface, (50, 50, 70), bar_rect)
            
            progress_width = int((config.TILE_SIZE - 20) * progress)
            progress_rect = pygame.Rect(
                self.x + 10,
                self.y - 10,
                progress_width,
                4
            )
            pygame.draw.rect(surface, (255, 200, 50), progress_rect)
    
    def get_info(self):
        return {
            'id': self.worker_id,
            'state': self.state,
            'total_repairs': self.total_repairs,
            'target_machine': self.target_machine.machine_type if self.target_machine else None,
        }

class WorkerManager:
    def __init__(self):
        self.workers = []
        self.next_worker_id = 1
    
    def add_worker(self, x, y):
        worker = Worker(x, y, self.next_worker_id)
        self.workers.append(worker)
        self.next_worker_id += 1
        
        game = get_game()
        game.add_worker(worker)
        
        return worker
    
    def get_all_workers(self):
        return self.workers
    
    def get_worker_count(self):
        return len(self.workers)
    
    def get_total_repairs(self):
        return sum(w.total_repairs for w in self.workers)

worker_manager = WorkerManager()

def get_worker_manager():
    return worker_manager
