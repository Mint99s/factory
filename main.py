# -*- coding: utf-8 -*-
import pygame
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from game_core import Game, GameState, get_game
from asset_loader import AssetLoader, load_all_assets
from conveyor import Conveyor
from machines import Machine, create_machine
from parts import Part
from workers import Worker, get_worker_manager
from orders import OrderManager, get_order_manager, OrderPanel
from statistics import Statistics, get_statistics, SettlementPanel, StatsPanel
from ui import Toolbar, PlacementPreview, ToolMode
from font_utils import get_font

class FactoryGame:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption('机械工厂流水线模拟')
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        load_all_assets()
        
        self.game = get_game()
        self.asset_loader = AssetLoader()
        
        self.toolbar = Toolbar()
        self.placement_preview = PlacementPreview()
        
        self.stats_panel = StatsPanel(config.SCREEN_WIDTH - 220, 10, 210, 200)
        self.order_panel = OrderPanel(config.SCREEN_WIDTH - 220, 220, 210, 350)
        self.settlement_panel = SettlementPanel()
        
        self.selected_entity = None
        self.mouse_pos = (0, 0)
        self.mouse_clicked = False
        self.game_speed = 1.0
        
        self.conveyor_direction = 'right'
        
        self.init_game()
    
    def init_game(self):
        self.game.money = config.STARTING_MONEY
        self.game.day = 1
        self.game.day_time = 0.0
        self.game.state = GameState.PLAYING
        
        self.create_initial_factory()
        
        worker_manager = get_worker_manager()
        worker_manager.add_worker(400, 300)
        worker_manager.add_worker(500, 400)
        
        order_manager = get_order_manager()
        order_manager.spawn_random_order()
    
    def create_initial_factory(self):
        miner1 = create_machine(3, 3, 'miner')
        self.game.add_grid_entity(miner1)
        
        miner2 = create_machine(5, 3, 'miner')
        self.game.add_grid_entity(miner2)
        
        for x in range(4, 10):
            conveyor = Conveyor(x, 3, 'right')
            self.game.add_grid_entity(conveyor)
        
        smelter = create_machine(10, 3, 'smelter')
        self.game.add_grid_entity(smelter)
        
        for x in range(11, 15):
            conveyor = Conveyor(x, 3, 'right')
            self.game.add_grid_entity(conveyor)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
                grid_x = self.mouse_pos[0] // config.TILE_SIZE
                grid_y = self.mouse_pos[1] // config.TILE_SIZE
                self.placement_preview.set_position(grid_x, grid_y)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.mouse_clicked = True
                    self.handle_mouse_click(self.mouse_pos)
                elif event.button == 3:
                    self.conveyor_direction = self.rotate_direction(self.conveyor_direction)
                    self.placement_preview.conveyor_direction = self.conveyor_direction
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.mouse_clicked = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.game.state == GameState.PLAYING:
                        self.game.state = GameState.PAUSED
                    elif self.game.state == GameState.PAUSED:
                        self.game.state = GameState.PLAYING
                
                elif event.key == pygame.K_r:
                    if self.selected_entity and hasattr(self.selected_entity, 'is_machine'):
                        if self.selected_entity.is_broken:
                            pass
                
                elif event.key == pygame.K_u:
                    if self.selected_entity and hasattr(self.selected_entity, 'is_machine'):
                        if self.selected_entity.upgrade():
                            print(f'机器升级到 Lv.{self.selected_entity.level}')
                
                elif event.key == pygame.K_SPACE:
                    if self.game.state == GameState.PLAYING:
                        self.game.state = GameState.PAUSED
                    elif self.game.state == GameState.PAUSED:
                        self.game.state = GameState.PLAYING
                
                elif event.key == pygame.K_1:
                    self.toolbar.selected_tool = ToolMode.SELECT
                    self.placement_preview.set_tool(ToolMode.SELECT)
                
                elif event.key == pygame.K_2:
                    self.toolbar.selected_tool = ToolMode.PLACE_CONVEYOR
                    self.placement_preview.set_tool(ToolMode.PLACE_CONVEYOR, conveyor_direction=self.conveyor_direction)
                
                elif event.key == pygame.K_DELETE:
                    self.toolbar.selected_tool = ToolMode.DELETE
                    self.placement_preview.set_tool(ToolMode.DELETE)
    
    def rotate_direction(self, direction):
        directions = ['right', 'down', 'left', 'up']
        idx = directions.index(direction)
        return directions[(idx + 1) % 4]
    
    def handle_mouse_click(self, pos):
        if self.game.state == GameState.SETTLEMENT:
            action = self.settlement_panel.handle_click(pos)
            if action == 'continue':
                self.finish_settlement()
            return
        
        grid_x = pos[0] // config.TILE_SIZE
        grid_y = pos[1] // config.TILE_SIZE
        
        if self.toolbar.selected_tool == ToolMode.SELECT:
            entity = self.game.get_grid_entity(grid_x, grid_y)
            if entity:
                self.selected_entity = entity
                if hasattr(entity, 'get_info'):
                    print(entity.get_info())
        
        elif self.toolbar.selected_tool == ToolMode.PLACE_CONVEYOR:
            existing = self.game.get_grid_entity(grid_x, grid_y)
            if not existing:
                conveyor = Conveyor(grid_x, grid_y, self.conveyor_direction)
                self.game.add_grid_entity(conveyor)
        
        elif self.toolbar.selected_tool == ToolMode.PLACE_MACHINE:
            existing = self.game.get_grid_entity(grid_x, grid_y)
            if not existing and self.toolbar.selected_machine_type:
                machine_info = config.MACHINE_TYPES.get(self.toolbar.selected_machine_type, {})
                price = machine_info.get('base_price', 100)
                
                if self.game.spend_money(price):
                    machine = create_machine(grid_x, grid_y, self.toolbar.selected_machine_type)
                    self.game.add_grid_entity(machine)
                    self.game.update_stats(machine_built=True)
        
        elif self.toolbar.selected_tool == ToolMode.DELETE:
            entity = self.game.get_grid_entity(grid_x, grid_y)
            if entity:
                self.game.remove_grid_entity(grid_x, grid_y)
                if entity == self.selected_entity:
                    self.selected_entity = None
        
        toolbar_action = self.toolbar.handle_click(pos)
        if toolbar_action:
            self.handle_toolbar_action(toolbar_action)
    
    def handle_toolbar_action(self, action):
        if action['action'] == 'select_tool':
            self.toolbar.selected_tool = action['tool']
            if action['tool'] == ToolMode.PLACE_CONVEYOR:
                self.placement_preview.set_tool(ToolMode.PLACE_CONVEYOR, conveyor_direction=self.conveyor_direction)
            elif action['tool'] == ToolMode.PLACE_MACHINE:
                self.toolbar.selected_machine_type = action.get('machine_type')
                self.placement_preview.set_tool(ToolMode.PLACE_MACHINE, machine_type=self.toolbar.selected_machine_type)
            else:
                self.placement_preview.set_tool(action['tool'])
        
        elif action['action'] == 'toggle_pause':
            if self.game.state == GameState.PLAYING:
                self.game.state = GameState.PAUSED
            elif self.game.state == GameState.PAUSED:
                self.game.state = GameState.PLAYING
        
        elif action['action'] == 'toggle_speed':
            if self.game_speed == 1.0:
                self.game_speed = 2.0
            elif self.game_speed == 2.0:
                self.game_speed = 3.0
            else:
                self.game_speed = 1.0
    
    def update(self, dt):
        actual_dt = dt * self.game_speed
        
        if self.game.state == GameState.PLAYING:
            self.game.update(actual_dt)
            
            order_manager = get_order_manager()
            order_manager.update(actual_dt)
            
            if self.game.day_time >= config.DAY_DURATION:
                self.start_settlement()
        
        self.toolbar.update(self.mouse_pos)
    
    def start_settlement(self):
        self.game.state = GameState.SETTLEMENT
        
        stats = get_statistics()
        stats.update_from_game()
        stats.finalize_day(self.game.day)
        
        self.settlement_panel.show()
    
    def finish_settlement(self):
        self.game.finish_settlement()
        self.settlement_panel.hide()
        
        order_manager = get_order_manager()
        order_manager.spawn_random_order()
    
    def render(self):
        self.screen.fill(config.BACKGROUND_COLOR)
        
        self.draw_grid()
        
        for entity in self.game.entities:
            if entity.active:
                entity.render(self.screen)
        
        self.placement_preview.render(self.screen)
        
        if self.selected_entity:
            pygame.draw.rect(self.screen, (255, 200, 0), 
                           (self.selected_entity.x, self.selected_entity.y, 
                            config.TILE_SIZE, config.TILE_SIZE), 2)
        
        self.stats_panel.render(self.screen)
        self.order_panel.render(self.screen)
        
        self.toolbar.render(self.screen)
        
        if self.game.state == GameState.PAUSED:
            self.render_pause_overlay()
        
        self.settlement_panel.render(self.screen)
        
        pygame.display.flip()
    
    def draw_grid(self):
        for x in range(0, config.SCREEN_WIDTH, config.TILE_SIZE):
            pygame.draw.line(self.screen, config.GRID_COLOR, (x, 0), (x, config.SCREEN_HEIGHT - 60), 1)
        for y in range(0, config.SCREEN_HEIGHT - 60, config.TILE_SIZE):
            pygame.draw.line(self.screen, config.GRID_COLOR, (0, y), (config.SCREEN_WIDTH, y), 1)
    
    def render_pause_overlay(self):
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 128), (0, 0, config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        
        font = get_font(72)
        try:
            text = font.render('游戏暂停', True, (255, 255, 255))
        except:
            text = font.render('Game Paused', True, (255, 255, 255))
        text_rect = text.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(text, text_rect)
        
        font2 = get_font(28)
        try:
            text2 = font2.render('按空格键继续', True, (200, 200, 200))
        except:
            text2 = font2.render('Press Space to Continue', True, (200, 200, 200))
        text_rect2 = text2.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(text2, text_rect2)
    
    def run(self):
        while self.running:
            dt = self.clock.tick(config.FPS) / 1000.0
            
            self.handle_events()
            self.update(dt)
            self.render()
        
        pygame.quit()
        sys.exit()

def main():
    game = FactoryGame()
    game.run()

if __name__ == '__main__':
    main()
