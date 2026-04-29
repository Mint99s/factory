# -*- coding: utf-8 -*-
import pygame
import config
from game_core import get_game
from workers import get_worker_manager
from orders import get_order_manager
from asset_loader import AssetLoader
from font_utils import get_font

class Statistics:
    def __init__(self):
        self.daily_stats = []
        self.current_day_stats = {
            'day': 1,
            'parts_produced': {},
            'money_earned': 0,
            'money_spent': 0,
            'machines_built': 0,
            'orders_completed': 0,
            'breakdowns_repaired': 0,
            'starting_money': config.STARTING_MONEY,
            'ending_money': config.STARTING_MONEY,
        }
    
    def update_from_game(self):
        game = get_game()
        stats = game.stats
        
        self.current_day_stats['parts_produced'] = stats['parts_produced'].copy()
        self.current_day_stats['money_earned'] = stats['money_earned']
        self.current_day_stats['money_spent'] = stats['money_spent']
        self.current_day_stats['machines_built'] = stats['machines_built']
        self.current_day_stats['orders_completed'] = stats['orders_completed']
        self.current_day_stats['breakdowns_repaired'] = stats['breakdowns_repaired']
        self.current_day_stats['ending_money'] = game.money
    
    def finalize_day(self, day_number):
        self.current_day_stats['day'] = day_number
        
        profit = self.current_day_stats['money_earned'] - self.current_day_stats['money_spent']
        self.current_day_stats['profit'] = profit
        
        total_parts = sum(self.current_day_stats['parts_produced'].values())
        self.current_day_stats['total_parts'] = total_parts
        
        self.daily_stats.append(self.current_day_stats.copy())
        
        game = get_game()
        self.current_day_stats = {
            'day': day_number + 1,
            'parts_produced': {},
            'money_earned': 0,
            'money_spent': 0,
            'machines_built': 0,
            'orders_completed': 0,
            'breakdowns_repaired': 0,
            'starting_money': game.money,
            'ending_money': game.money,
        }
    
    def get_total_stats(self):
        total = {
            'total_parts_produced': 0,
            'total_money_earned': 0,
            'total_money_spent': 0,
            'total_machines_built': 0,
            'total_orders_completed': 0,
            'total_breakdowns_repaired': 0,
            'days_played': len(self.daily_stats),
        }
        
        for stats in self.daily_stats:
            total['total_parts_produced'] += stats.get('total_parts', 0)
            total['total_money_earned'] += stats['money_earned']
            total['total_money_spent'] += stats['money_spent']
            total['total_machines_built'] += stats['machines_built']
            total['total_orders_completed'] += stats['orders_completed']
            total['total_breakdowns_repaired'] += stats['breakdowns_repaired']
        
        return total
    
    def get_best_day(self):
        if not self.daily_stats:
            return None
        
        best = max(self.daily_stats, key=lambda x: x.get('profit', 0))
        return best
    
    def get_worst_day(self):
        if not self.daily_stats:
            return None
        
        worst = min(self.daily_stats, key=lambda x: x.get('profit', 0))
        return worst

statistics = Statistics()

def get_statistics():
    return statistics

class SettlementPanel:
    def __init__(self):
        self.visible = False
        self.width = 600
        self.height = 500
        
        screen_width = config.SCREEN_WIDTH
        screen_height = config.SCREEN_HEIGHT
        self.x = (screen_width - self.width) // 2
        self.y = (screen_height - self.height) // 2
        
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
        loader = AssetLoader()
        self.panel_image = loader.get_panel()
        
        self.buttons = []
        self.create_buttons()
    
    def create_buttons(self):
        button_y = self.y + self.height - 60
        
        continue_btn = {
            'rect': pygame.Rect(self.x + self.width//2 - 75, button_y, 150, 40),
            'text': '继续游戏',
            'action': 'continue',
        }
        self.buttons.append(continue_btn)
    
    def show(self):
        self.visible = True
        
        stats = get_statistics()
        game = get_game()
        stats.update_from_game()
    
    def hide(self):
        self.visible = False
    
    def handle_click(self, pos):
        if not self.visible:
            return None
        
        for button in self.buttons:
            if button['rect'].collidepoint(pos):
                return button['action']
        
        return None
    
    def render(self, surface):
        if not self.visible:
            return
        
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 180), (0, 0, config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        surface.blit(overlay, (0, 0))
        
        pygame.draw.rect(surface, (80, 80, 100), self.rect)
        pygame.draw.rect(surface, (60, 60, 80), (self.x+3, self.y+3, self.width-6, self.height-6))
        
        game = get_game()
        stats = get_statistics()
        
        title_font = get_font(36)
        try:
            title_text = title_font.render(f'第 {game.day} 天结算', True, (255, 200, 0))
        except:
            title_text = title_font.render(f'Day {game.day} Settlement', True, (255, 200, 0))
        surface.blit(title_text, (self.x + self.width//2 - title_text.get_width()//2, self.y + 20))
        
        y_offset = 80
        header_font = get_font(24)
        stat_font = get_font(20)
        
        try:
            header_text = header_font.render('今日统计', True, (255, 255, 255))
        except:
            header_text = header_font.render('Today Statistics', True, (255, 255, 255))
        surface.blit(header_text, (self.x + 30, y_offset))
        y_offset += 40
        
        current_stats = stats.current_day_stats
        
        stat_items = [
            ('开始资金', current_stats.get('starting_money', 0), '$'),
            ('结束资金', current_stats.get('ending_money', 0), '$'),
            ('收入', current_stats.get('money_earned', 0), '$'),
            ('支出', current_stats.get('money_spent', 0), '$'),
        ]
        
        for label, value, prefix in stat_items:
            try:
                text = stat_font.render(f'{label}: {prefix}{value}', True, (255, 255, 255))
            except:
                text = stat_font.render(f'{label}: {prefix}{value}', True, (255, 255, 255))
            surface.blit(text, (self.x + 40, y_offset))
            y_offset += 30
        
        profit = current_stats.get('profit', current_stats.get('money_earned', 0) - current_stats.get('money_spent', 0))
        profit_color = (100, 255, 100) if profit >= 0 else (255, 100, 100)
        try:
            profit_text = header_font.render(f'利润: ${profit}', True, profit_color)
        except:
            profit_text = header_font.render(f'Profit: ${profit}', True, profit_color)
        surface.blit(profit_text, (self.x + self.width - 200, self.y + 80))
        
        y_offset += 20
        try:
            header2_text = header_font.render('生产统计', True, (255, 255, 255))
        except:
            header2_text = header_font.render('Production', True, (255, 255, 255))
        surface.blit(header2_text, (self.x + 30, y_offset))
        y_offset += 40
        
        parts_produced = current_stats.get('parts_produced', {})
        if parts_produced:
            part_items = list(parts_produced.items())[:5]
            for part_type, count in part_items:
                part_info = config.PART_TYPES.get(part_type, {})
                part_name = part_info.get('name', part_type)
                try:
                    text = stat_font.render(f'{part_name}: {count} 个', True, (255, 255, 255))
                except:
                    text = stat_font.render(f'{part_name}: {count}', True, (255, 255, 255))
                surface.blit(text, (self.x + 40, y_offset))
                y_offset += 25
        else:
            try:
                no_parts_text = stat_font.render('今日无生产', True, (150, 150, 150))
            except:
                no_parts_text = stat_font.render('No Production', True, (150, 150, 150))
            surface.blit(no_parts_text, (self.x + 40, y_offset))
            y_offset += 25
        
        y_offset += 10
        misc_stats = [
            ('完成订单', current_stats.get('orders_completed', 0), '个'),
            ('建造机器', current_stats.get('machines_built', 0), '台'),
            ('维修故障', current_stats.get('breakdowns_repaired', 0), '次'),
        ]
        
        for label, value, suffix in misc_stats:
            try:
                text = stat_font.render(f'{label}: {value} {suffix}', True, (255, 255, 255))
            except:
                text = stat_font.render(f'{label}: {value}', True, (255, 255, 255))
            surface.blit(text, (self.x + 350, y_offset - 60))
            y_offset += 25
        
        for button in self.buttons:
            pygame.draw.rect(surface, (100, 100, 130), button['rect'])
            pygame.draw.rect(surface, (80, 80, 110), (button['rect'].x+2, button['rect'].y+2, button['rect'].width-4, button['rect'].height-4))
            
            btn_font = get_font(20)
            try:
                btn_text = btn_font.render(button['text'], True, (255, 255, 255))
            except:
                btn_text = btn_font.render(str(button['text']), True, (255, 255, 255))
            text_x = button['rect'].x + button['rect'].width//2 - btn_text.get_width()//2
            text_y = button['rect'].y + button['rect'].height//2 - btn_text.get_height()//2
            surface.blit(btn_text, (text_x, text_y))

class StatsPanel:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        self.visible = True
    
    def render(self, surface):
        if not self.visible:
            return
        
        game = get_game()
        stats = get_statistics()
        stats.update_from_game()
        
        panel_color = (60, 60, 80)
        border_color = (80, 80, 100)
        
        pygame.draw.rect(surface, border_color, self.rect)
        pygame.draw.rect(surface, panel_color, (self.x+2, self.y+2, self.width-4, self.height-4))
        
        title_font = get_font(24)
        stat_font = get_font(18)
        
        try:
            day_text = title_font.render(f'第 {game.day} 天', True, (255, 200, 0))
        except:
            day_text = title_font.render(f'Day {game.day}', True, (255, 200, 0))
        surface.blit(day_text, (self.x + 10, self.y + 10))
        
        day_progress = game.day_time / config.DAY_DURATION
        progress_rect = pygame.Rect(self.x + 10, self.y + 40, self.width - 20, 12)
        pygame.draw.rect(surface, (50, 50, 70), progress_rect)
        progress_width = int((self.width - 24) * day_progress)
        pygame.draw.rect(surface, (255, 200, 50), (self.x + 12, self.y + 42, progress_width, 8))
        
        try:
            time_text = stat_font.render(f'剩余: {int(config.DAY_DURATION - game.day_time)}s', True, (200, 200, 200))
        except:
            time_text = stat_font.render(f'Remaining: {int(config.DAY_DURATION - game.day_time)}s', True, (200, 200, 200))
        surface.blit(time_text, (self.x + 10, self.y + 56))
        
        y_offset = 80
        
        money_color = (100, 255, 100) if game.money >= 0 else (255, 100, 100)
        money_text = title_font.render(f'$ {game.money}', True, money_color)
        surface.blit(money_text, (self.x + 10, self.y + y_offset))
        y_offset += 35
        
        current_stats = stats.current_day_stats
        
        stat_items = [
            ('生产', current_stats.get('total_parts', sum(current_stats.get('parts_produced', {}).values()))),
            ('订单', current_stats.get('orders_completed', 0)),
            ('机器', len(game.machines)),
        ]
        
        for label, value in stat_items:
            try:
                text = stat_font.render(f'{label}: {value}', True, (200, 200, 200))
            except:
                text = stat_font.render(f'{label}: {value}', True, (200, 200, 200))
            surface.blit(text, (self.x + 15, self.y + y_offset))
            y_offset += 25
        
        if y_offset + 30 < self.height:
            worker_manager = get_worker_manager()
            worker_count = worker_manager.get_worker_count()
            total_repairs = worker_manager.get_total_repairs()
            
            try:
                worker_text = stat_font.render(f'工人: {worker_count}', True, (200, 200, 200))
            except:
                worker_text = stat_font.render(f'Workers: {worker_count}', True, (200, 200, 200))
            surface.blit(worker_text, (self.x + 15, self.y + y_offset))
            
            if total_repairs > 0:
                y_offset += 25
                try:
                    repair_text = stat_font.render(f'维修: {total_repairs}', True, (255, 200, 100))
                except:
                    repair_text = stat_font.render(f'Repairs: {total_repairs}', True, (255, 200, 100))
                surface.blit(repair_text, (self.x + 15, self.y + y_offset))
    
    def toggle(self):
        self.visible = not self.visible
