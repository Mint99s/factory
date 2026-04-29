# -*- coding: utf-8 -*-
import pygame
import config
from game_core import GridEntity, get_game
from asset_loader import AssetLoader
from machines import create_machine
from conveyor import Conveyor
from workers import get_worker_manager
from font_utils import get_font, render_text

class ButtonState:
    NORMAL = 'normal'
    HOVER = 'hover'
    DISABLED = 'disabled'

class ToolMode:
    SELECT = 'select'
    PLACE_CONVEYOR = 'place_conveyor'
    PLACE_MACHINE = 'place_machine'
    DELETE = 'delete'

class Button:
    def __init__(self, x, y, width, height, text='', action=None, data=None):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        
        self.text = text
        self.action = action
        self.data = data
        
        self.state = ButtonState.NORMAL
        self.visible = True
        self.enabled = True
        
        self.color_normal = (70, 70, 90)
        self.color_hover = (90, 90, 120)
        self.color_disabled = (50, 50, 60)
        self.text_color = (255, 255, 255)
    
    def update(self, mouse_pos):
        if not self.enabled:
            self.state = ButtonState.DISABLED
            return
        
        if self.rect.collidepoint(mouse_pos):
            self.state = ButtonState.HOVER
        else:
            self.state = ButtonState.NORMAL
    
    def is_clicked(self, mouse_pos, mouse_clicked):
        if not self.visible or not self.enabled:
            return False
        
        if mouse_clicked and self.rect.collidepoint(mouse_pos):
            return True
        return False
    
    def render(self, surface):
        if not self.visible:
            return
        
        if self.state == ButtonState.HOVER:
            color = self.color_hover
        elif self.state == ButtonState.DISABLED:
            color = self.color_disabled
        else:
            color = self.color_normal
        
        pygame.draw.rect(surface, (100, 100, 120), self.rect)
        pygame.draw.rect(surface, color, (self.x+2, self.y+2, self.width-4, self.height-4))
        
        if self.text:
            font = get_font(18)
            try:
                text_surface = font.render(self.text, True, self.text_color)
            except:
                text_surface = font.render(str(self.text), True, self.text_color)
            text_x = self.x + (self.width - text_surface.get_width()) // 2
            text_y = self.y + (self.height - text_surface.get_height()) // 2
            surface.blit(text_surface, (text_x, text_y))

class IconButton(Button):
    def __init__(self, x, y, size, icon_name, action=None, data=None):
        super().__init__(x, y, size, size, '', action, data)
        
        loader = AssetLoader()
        self.icon = loader.get_icon(icon_name)
        
        self.icon_name = icon_name
    
    def render(self, surface):
        if not self.visible:
            return
        
        if self.state == ButtonState.HOVER:
            color = self.color_hover
        elif self.state == ButtonState.DISABLED:
            color = self.color_disabled
        else:
            color = self.color_normal
        
        pygame.draw.rect(surface, (100, 100, 120), self.rect)
        pygame.draw.rect(surface, color, (self.x+2, self.y+2, self.width-4, self.height-4))
        
        if self.icon:
            icon_x = self.x + (self.width - self.icon.get_width()) // 2
            icon_y = self.y + (self.height - self.icon.get_height()) // 2
            surface.blit(self.icon, (icon_x, icon_y))

class Toolbar:
    def __init__(self):
        self.y = config.SCREEN_HEIGHT - 60
        self.height = 60
        self.width = config.SCREEN_WIDTH
        
        self.buttons = []
        self.icon_buttons = []
        
        self.selected_tool = ToolMode.SELECT
        self.selected_machine_type = None
        
        self.create_buttons()
    
    def create_buttons(self):
        button_y = self.y + 10
        button_height = 40
        
        self.icon_buttons.append(IconButton(20, button_y, 40, 'select', 'tool_select'))
        self.icon_buttons.append(IconButton(70, button_y, 40, 'play', 'tool_conveyor', 'conveyor'))
        
        x_offset = 130
        machine_types = list(config.MACHINE_TYPES.keys())
        for i, machine_type in enumerate(machine_types[:6]):
            btn_x = x_offset + i * 90
            machine_info = config.MACHINE_TYPES[machine_type]
            self.buttons.append(Button(btn_x, button_y, 85, button_height, 
                                       machine_info['name'], 'tool_machine', machine_type))
        
        icon_x = 700
        self.icon_buttons.append(IconButton(icon_x, button_y, 40, 'upgrade', 'tool_upgrade'))
        self.icon_buttons.append(IconButton(icon_x + 50, button_y, 40, 'repair', 'tool_repair'))
        self.icon_buttons.append(IconButton(icon_x + 100, button_y, 40, 'money', 'tool_money'))
        
        pause_btn = IconButton(config.SCREEN_WIDTH - 120, button_y, 40, 'pause', 'pause')
        self.icon_buttons.append(pause_btn)
        
        speed_btn = IconButton(config.SCREEN_WIDTH - 70, button_y, 40, 'speed', 'speed')
        self.icon_buttons.append(speed_btn)
    
    def update(self, mouse_pos):
        for btn in self.buttons:
            btn.update(mouse_pos)
        for btn in self.icon_buttons:
            btn.update(mouse_pos)
    
    def handle_click(self, mouse_pos):
        for btn in self.buttons:
            if btn.is_clicked(mouse_pos, True):
                return self.handle_button_action(btn)
        
        for btn in self.icon_buttons:
            if btn.is_clicked(mouse_pos, True):
                return self.handle_button_action(btn)
        
        return None
    
    def handle_button_action(self, btn):
        if btn.action == 'tool_select':
            self.selected_tool = ToolMode.SELECT
            return {'action': 'select_tool', 'tool': ToolMode.SELECT}
        
        elif btn.action == 'tool_conveyor':
            self.selected_tool = ToolMode.PLACE_CONVEYOR
            return {'action': 'select_tool', 'tool': ToolMode.PLACE_CONVEYOR}
        
        elif btn.action == 'tool_machine':
            self.selected_tool = ToolMode.PLACE_MACHINE
            self.selected_machine_type = btn.data
            return {'action': 'select_tool', 'tool': ToolMode.PLACE_MACHINE, 'machine_type': btn.data}
        
        elif btn.action == 'pause':
            return {'action': 'toggle_pause'}
        
        elif btn.action == 'speed':
            return {'action': 'toggle_speed'}
        
        return None
    
    def render(self, surface):
        toolbar_rect = pygame.Rect(0, self.y, self.width, self.height)
        pygame.draw.rect(surface, (60, 60, 80), toolbar_rect)
        pygame.draw.rect(surface, (80, 80, 100), (0, self.y, self.width, 2))
        
        for btn in self.buttons:
            btn.render(surface)
        for btn in self.icon_buttons:
            btn.render(surface)
        
        tool_indicator_y = self.y + 5
        tool_names = {
            ToolMode.SELECT: '选择',
            ToolMode.PLACE_CONVEYOR: '放置传送带',
            ToolMode.PLACE_MACHINE: f'放置:{config.MACHINE_TYPES.get(self.selected_machine_type, {}).get("name", "")}',
            ToolMode.DELETE: '删除',
        }
        tool_text = tool_names.get(self.selected_tool, '')
        
        if tool_text:
            font = get_font(14)
            try:
                text_surface = font.render(f'当前工具: {tool_text}', True, (200, 200, 200))
            except:
                text_surface = font.render(f'Current: {tool_text}', True, (200, 200, 200))
            surface.blit(text_surface, (config.SCREEN_WIDTH - 250, tool_indicator_y))

class PlacementPreview:
    def __init__(self):
        self.visible = False
        self.grid_x = 0
        self.grid_y = 0
        self.tool = None
        self.machine_type = None
        self.conveyor_direction = 'right'
        self.valid_position = True
    
    def set_position(self, grid_x, grid_y):
        self.grid_x = grid_x
        self.grid_y = grid_y
    
    def set_tool(self, tool, machine_type=None, conveyor_direction='right'):
        self.tool = tool
        self.machine_type = machine_type
        self.conveyor_direction = conveyor_direction
        
        if tool in [ToolMode.PLACE_CONVEYOR, ToolMode.PLACE_MACHINE]:
            self.visible = True
        else:
            self.visible = False
    
    def check_validity(self):
        game = get_game()
        existing = game.get_grid_entity(self.grid_x, self.grid_y)
        
        if self.tool == ToolMode.PLACE_CONVEYOR or self.tool == ToolMode.PLACE_MACHINE:
            self.valid_position = existing is None
        else:
            self.valid_position = existing is not None
    
    def render(self, surface):
        if not self.visible:
            return
        
        self.check_validity()
        
        x = self.grid_x * config.TILE_SIZE
        y = self.grid_y * config.TILE_SIZE
        
        if self.valid_position:
            color = (100, 255, 100, 100)
        else:
            color = (255, 100, 100, 100)
        
        preview_surface = pygame.Surface((config.TILE_SIZE, config.TILE_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(preview_surface, color, (0, 0, config.TILE_SIZE, config.TILE_SIZE))
        
        if self.tool == ToolMode.PLACE_CONVEYOR:
            loader = AssetLoader()
            conveyor_img = loader.get_conveyor(self.conveyor_direction)
            if conveyor_img:
                preview_surface.blit(conveyor_img, (0, 0))
        
        elif self.tool == ToolMode.PLACE_MACHINE and self.machine_type:
            loader = AssetLoader()
            machine_img = loader.get_machine(self.machine_type)
            if machine_img:
                preview_surface.blit(machine_img, (0, 0))
        
        surface.blit(preview_surface, (x, y))

class BuildPanel:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        self.visible = False
        
        self.buttons = []
        self.create_buttons()
    
    def create_buttons(self):
        btn_y = self.y + 50
        
        conveyor_btn = Button(self.x + 10, btn_y, self.width - 20, 35, '放置传送带', 'place_conveyor')
        self.buttons.append(conveyor_btn)
        
        btn_y += 45
        for machine_type, machine_info in config.MACHINE_TYPES.items():
            price = machine_info['base_price']
            btn_text = f'{machine_info["name"]} (${price})'
            btn = Button(self.x + 10, btn_y, self.width - 20, 35, btn_text, 'place_machine', machine_type)
            self.buttons.append(btn)
            btn_y += 45
    
    def render(self, surface):
        if not self.visible:
            return
        
        pygame.draw.rect(surface, (60, 60, 80), self.rect)
        pygame.draw.rect(surface, (80, 80, 100), (self.x+2, self.y+2, self.width-4, self.height-4))
        
        title_font = get_font(20)
        try:
            title_text = title_font.render('建造菜单', True, (255, 255, 255))
        except:
            title_text = title_font.render('Build Menu', True, (255, 255, 255))
        surface.blit(title_text, (self.x + 10, self.y + 10))
        
        for btn in self.buttons:
            btn.render(surface)
    
    def update(self, mouse_pos):
        for btn in self.buttons:
            btn.update(mouse_pos)
    
    def handle_click(self, mouse_pos):
        for btn in self.buttons:
            if btn.is_clicked(mouse_pos, True):
                return btn.action, btn.data
        return None, None
