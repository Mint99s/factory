# -*- coding: utf-8 -*-
import pygame
import random
import config
from game_core import Entity, get_game
from parts import Inventory
from asset_loader import AssetLoader
from font_utils import get_font

class OrderState:
    ACTIVE = 'active'
    COMPLETED = 'completed'
    FAILED = 'failed'

class Order:
    def __init__(self, order_id, name, requirements, reward, time_limit, difficulty='easy'):
        self.order_id = order_id
        self.name = name
        self.requirements = requirements
        self.reward = reward
        self.time_limit = time_limit
        self.remaining_time = time_limit
        self.difficulty = difficulty
        self.state = OrderState.ACTIVE
        
        self.progress = {}
        for part_type in self.requirements:
            self.progress[part_type] = 0
        
        self.inventory = Inventory()
    
    def update(self, dt):
        if self.state != OrderState.ACTIVE:
            return
        
        self.remaining_time -= dt
        
        if self.remaining_time <= 0:
            self.state = OrderState.FAILED
    
    def deliver_part(self, part_type):
        if self.state != OrderState.ACTIVE:
            return False
        
        if part_type not in self.requirements:
            return False
        
        required = self.requirements[part_type]
        current = self.progress.get(part_type, 0)
        
        if current < required:
            self.progress[part_type] = current + 1
            self.inventory.add_item(part_type)
            
            if self.check_complete():
                self.complete()
                return True
        
        return False
    
    def check_complete(self):
        for part_type, required in self.requirements.items():
            if self.progress.get(part_type, 0) < required:
                return False
        return True
    
    def complete(self):
        if self.state != OrderState.ACTIVE:
            return
        
        self.state = OrderState.COMPLETED
        
        game = get_game()
        game.earn_money(self.reward)
        game.update_stats(order_completed=True)
    
    def get_progress(self):
        total_required = sum(self.requirements.values())
        total_complete = sum(self.progress.values())
        return {
            'total': total_required,
            'complete': total_complete,
            'percentage': total_complete / total_required if total_required > 0 else 0,
            'parts': self.progress.copy()
        }
    
    def get_info(self):
        return {
            'id': self.order_id,
            'name': self.name,
            'requirements': self.requirements,
            'progress': self.progress,
            'reward': self.reward,
            'remaining_time': self.remaining_time,
            'state': self.state,
            'difficulty': self.difficulty,
        }

class OrderManager:
    def __init__(self):
        self.orders = []
        self.order_history = []
        self.next_order_id = 1
        self.order_spawn_timer = 0.0
        self.order_spawn_interval = 30.0
        self.max_active_orders = 3
    
    def update(self, dt):
        for order in self.orders[:]:
            order.update(dt)
            
            if order.state == OrderState.FAILED:
                self.orders.remove(order)
                self.order_history.append(order)
        
        self.order_spawn_timer += dt
        
        if self.order_spawn_timer >= self.order_spawn_interval:
            self.order_spawn_timer = 0.0
            
            if len(self.orders) < self.max_active_orders:
                self.spawn_random_order()
    
    def spawn_random_order(self):
        available_orders = config.ORDER_TYPES
        if not available_orders:
            return None
        
        order_template = random.choice(available_orders)
        
        order = Order(
            order_id=f'order_{self.next_order_id}',
            name=order_template['name'],
            requirements=order_template['requirements'],
            reward=order_template['reward'],
            time_limit=order_template['time_limit'],
            difficulty=order_template['difficulty']
        )
        
        self.next_order_id += 1
        self.orders.append(order)
        
        game = get_game()
        game.orders.append(order)
        
        return order
    
    def spawn_specific_order(self, order_type_id):
        for order_template in config.ORDER_TYPES:
            if order_template['id'] == order_type_id:
                order = Order(
                    order_id=f'order_{self.next_order_id}',
                    name=order_template['name'],
                    requirements=order_template['requirements'],
                    reward=order_template['reward'],
                    time_limit=order_template['time_limit'],
                    difficulty=order_template['difficulty']
                )
                
                self.next_order_id += 1
                self.orders.append(order)
                
                game = get_game()
                game.orders.append(order)
                
                return order
        
        return None
    
    def deliver_to_order(self, part_type):
        for order in self.orders:
            if order.state == OrderState.ACTIVE:
                if part_type in order.requirements:
                    if order.progress.get(part_type, 0) < order.requirements[part_type]:
                        return order.deliver_part(part_type)
        
        return False
    
    def get_active_orders(self):
        return [o for o in self.orders if o.state == OrderState.ACTIVE]
    
    def get_completed_orders(self):
        return [o for o in self.order_history if o.state == OrderState.COMPLETED]
    
    def get_total_rewards(self):
        total = 0
        for order in self.order_history:
            if order.state == OrderState.COMPLETED:
                total += order.reward
        return total
    
    def cancel_order(self, order_id):
        for order in self.orders[:]:
            if order.order_id == order_id:
                self.orders.remove(order)
                return True
        return False
    
    def clear_all(self):
        self.orders = []
        self.order_history = []

order_manager = OrderManager()

def get_order_manager():
    return order_manager

class OrderPanel:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        
        self.visible = True
        
        loader = AssetLoader()
        self.panel_image = loader.get_panel()
    
    def render(self, surface):
        if not self.visible:
            return
        
        order_manager = get_order_manager()
        active_orders = order_manager.get_active_orders()
        
        panel_color = (60, 60, 80)
        border_color = (80, 80, 100)
        
        pygame.draw.rect(surface, border_color, self.rect)
        pygame.draw.rect(surface, panel_color, (self.x+2, self.y+2, self.width-4, self.height-4))
        
        title_font = get_font(24)
        try:
            title_text = title_font.render('当前订单', True, (255, 255, 255))
        except:
            title_text = title_font.render('Current Orders', True, (255, 255, 255))
        surface.blit(title_text, (self.x + 10, self.y + 10))
        
        y_offset = 40
        order_font = get_font(16)
        
        for order in active_orders[:3]:
            if y_offset + 80 > self.height:
                break
            
            order_rect = pygame.Rect(self.x + 8, self.y + y_offset, self.width - 16, 70)
            
            difficulty_colors = {
                'easy': (100, 200, 100),
                'medium': (200, 200, 100),
                'hard': (200, 100, 100)
            }
            bg_color = difficulty_colors.get(order.difficulty, (100, 100, 100))
            
            pygame.draw.rect(surface, bg_color, order_rect)
            pygame.draw.rect(surface, (50, 50, 70), (order_rect.x+2, order_rect.y+2, order_rect.width-4, order_rect.height-4))
            
            try:
                name_text = order_font.render(order.name, True, (255, 255, 255))
            except:
                name_text = order_font.render(str(order.name), True, (255, 255, 255))
            surface.blit(name_text, (order_rect.x + 5, order_rect.y + 5))
            
            try:
                reward_text = order_font.render(f'奖励: ${order.reward}', True, (255, 200, 0))
            except:
                reward_text = order_font.render(f'Reward: ${order.reward}', True, (255, 200, 0))
            surface.blit(reward_text, (order_rect.x + 5, order_rect.y + 22))
            
            try:
                time_text = order_font.render(f'剩余: {int(order.remaining_time)}s', True, (255, 255, 255))
            except:
                time_text = order_font.render(f'Remaining: {int(order.remaining_time)}s', True, (255, 255, 255))
            surface.blit(time_text, (order_rect.x + 100, order_rect.y + 22))
            
            progress = order.get_progress()
            progress_bar_rect = pygame.Rect(order_rect.x + 5, order_rect.y + 40, order_rect.width - 10, 10)
            pygame.draw.rect(surface, (50, 50, 70), progress_bar_rect)
            
            progress_width = int((order_rect.width - 14) * progress['percentage'])
            pygame.draw.rect(surface, (100, 200, 100), (progress_bar_rect.x + 2, progress_bar_rect.y + 2, progress_width, 6))
            
            complete = progress['complete']
            total = progress['total']
            progress_text = order_font.render(f'{complete}/{total}', True, (255, 255, 255))
            surface.blit(progress_text, (order_rect.x + 5, order_rect.y + 55))
            
            y_offset += 75
        
        if not active_orders:
            no_orders_font = get_font(18)
            try:
                no_orders_text = no_orders_font.render('暂无订单', True, (150, 150, 150))
            except:
                no_orders_text = no_orders_font.render('No Orders', True, (150, 150, 150))
            surface.blit(no_orders_text, (self.x + self.width//2 - 40, self.y + self.height//2))
    
    def toggle(self):
        self.visible = not self.visible
