# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')

def ensure_dir():
    if not os.path.exists(ASSETS_DIR):
        os.makedirs(ASSETS_DIR)

def get_font(size):
    try:
        return ImageFont.truetype("msyh.ttc", size)
    except:
        try:
            return ImageFont.truetype("simhei.ttf", size)
        except:
            return ImageFont.load_default()

def create_conveyor_assets():
    tile_size = config.TILE_SIZE
    
    directions = ['right', 'down', 'left', 'up']
    for direction in directions:
        img = Image.new('RGBA', (tile_size, tile_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        base_color = (100, 100, 120)
        highlight_color = (150, 150, 170)
        belt_color = (80, 80, 100)
        
        draw.rectangle([(4, 16), (tile_size-4, tile_size-16)], fill=base_color)
        draw.rectangle([(6, 18), (tile_size-6, tile_size-18)], fill=belt_color)
        
        draw.rectangle([(2, 12), (tile_size-2, 20)], fill=highlight_color)
        draw.rectangle([(2, tile_size-20), (tile_size-2, tile_size-12)], fill=highlight_color)
        
        arrow_color = (200, 200, 220)
        if direction == 'right':
            draw.polygon([(tile_size-20, 32), (tile_size-10, 32), (tile_size-15, 24)], fill=arrow_color)
            draw.rectangle([(10, 30), (tile_size-20, 34)], fill=arrow_color)
        elif direction == 'left':
            draw.polygon([(20, 32), (10, 32), (15, 24)], fill=arrow_color)
            draw.rectangle([(20, 30), (tile_size-10, 34)], fill=arrow_color)
        elif direction == 'down':
            draw.polygon([(32, tile_size-20), (32, tile_size-10), (40, tile_size-15)], fill=arrow_color)
            draw.rectangle([(30, 10), (34, tile_size-20)], fill=arrow_color)
        elif direction == 'up':
            draw.polygon([(32, 20), (32, 10), (40, 15)], fill=arrow_color)
            draw.rectangle([(30, 20), (34, tile_size-10)], fill=arrow_color)
        
        img.save(os.path.join(ASSETS_DIR, f'conveyor_{direction}.png'))
    
    img = Image.new('RGBA', (tile_size, tile_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    base_color = (100, 100, 120)
    draw.rectangle([(4, 16), (tile_size-4, tile_size-16)], fill=base_color)
    draw.rectangle([(16, 4), (tile_size-16, tile_size-4)], fill=base_color)
    draw.rectangle([(20, 20), (tile_size-20, tile_size-20)], fill=(150, 150, 170))
    img.save(os.path.join(ASSETS_DIR, 'conveyor_corner.png'))

def create_machine_assets():
    tile_size = config.TILE_SIZE
    
    for machine_id, machine_info in config.MACHINE_TYPES.items():
        base_color = machine_info['color']
        
        img = Image.new('RGBA', (tile_size, tile_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        highlight_color = tuple(min(255, c + 30) for c in base_color)
        shadow_color = tuple(max(0, c - 30) for c in base_color)
        
        draw.rectangle([(4, 8), (tile_size-4, tile_size-8)], fill=base_color)
        draw.rectangle([(6, 10), (tile_size-6, tile_size-10)], fill=highlight_color)
        draw.rectangle([(8, 12), (tile_size-8, tile_size-12)], fill=shadow_color)
        
        draw.rectangle([(10, 14), (tile_size-10, tile_size-14)], fill=base_color)
        
        indicator_color = (100, 255, 100)
        draw.ellipse([(tile_size-18, 12), (tile_size-12, 18)], fill=indicator_color)
        
        font = get_font(10)
        draw.text((8, 8), machine_info['name'][:2], fill=(255, 255, 255), font=font)
        
        img.save(os.path.join(ASSETS_DIR, f'machine_{machine_id}.png'))
        
        broken_img = img.copy()
        broken_draw = ImageDraw.Draw(broken_img)
        broken_draw.line([(10, 10), (tile_size-10, tile_size-10)], fill=(255, 0, 0), width=3)
        broken_draw.line([(tile_size-10, 10), (10, tile_size-10)], fill=(255, 0, 0), width=3)
        broken_img.save(os.path.join(ASSETS_DIR, f'machine_{machine_id}_broken.png'))

def create_part_assets():
    part_size = 32
    
    for part_id, part_info in config.PART_TYPES.items():
        color = part_info['color']
        
        img = Image.new('RGBA', (part_size, part_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        highlight_color = tuple(min(255, c + 40) for c in color)
        shadow_color = tuple(max(0, c - 20) for c in color)
        
        if part_id == 'iron_ore':
            draw.polygon([(8, 24), (4, 12), (16, 4), (28, 8), (28, 20), (20, 28)], fill=color)
            draw.polygon([(10, 22), (8, 14), (16, 8), (24, 10)], fill=highlight_color)
        elif part_id == 'coal':
            draw.ellipse([(6, 8), (26, 24)], fill=color)
            draw.ellipse([(8, 10), (20, 18)], fill=highlight_color)
        elif part_id == 'iron_ingot':
            draw.rectangle([(4, 10), (28, 22)], fill=color)
            draw.rectangle([(6, 12), (24, 18)], fill=highlight_color)
            draw.rectangle([(8, 14), (20, 16)], fill=shadow_color)
        elif part_id == 'steel_ingot':
            draw.rectangle([(4, 8), (28, 24)], fill=color)
            draw.rectangle([(6, 10), (24, 20)], fill=highlight_color)
            draw.rectangle([(8, 12), (20, 18)], fill=shadow_color)
            draw.line([(10, 14), (22, 14)], fill=(200, 200, 220), width=2)
        elif part_id == 'gear':
            draw.ellipse([(6, 6), (26, 26)], fill=color)
            draw.ellipse([(10, 10), (22, 22)], fill=shadow_color)
            draw.ellipse([(14, 14), (18, 18)], fill=color)
            for i in range(8):
                import math
                angle = i * math.pi / 4
                x = 16 + int(12 * math.cos(angle))
                y = 16 + int(12 * math.sin(angle))
                draw.rectangle([(x-2, y-2), (x+2, y+2)], fill=highlight_color)
        elif part_id == 'screw':
            draw.ellipse([(8, 8), (24, 24)], fill=color)
            draw.ellipse([(10, 10), (22, 22)], fill=shadow_color)
            draw.rectangle([(14, 4), (18, 12)], fill=color)
            draw.rectangle([(12, 14), (20, 18)], fill=highlight_color)
        elif part_id == 'circuit_board':
            draw.rectangle([(4, 6), (28, 26)], fill=color)
            draw.rectangle([(6, 8), (26, 24)], fill=highlight_color)
            for i in range(3):
                draw.rectangle([(10, 12+i*4), (22, 13+i*4)], fill=(50, 200, 50))
            draw.rectangle([(8, 10), (12, 14)], fill=(255, 100, 100))
            draw.rectangle([(20, 10), (24, 14)], fill=(100, 100, 255))
        elif part_id == 'engine':
            draw.rectangle([(4, 8), (28, 24)], fill=color)
            draw.rectangle([(8, 4), (16, 12)], fill=highlight_color)
            draw.rectangle([(18, 4), (24, 12)], fill=highlight_color)
            draw.ellipse([(10, 14), (22, 22)], fill=shadow_color)
            draw.ellipse([(12, 16), (20, 20)], fill=(200, 100, 50))
        elif part_id == 'robot_arm':
            draw.rectangle([(4, 8), (12, 28)], fill=color)
            draw.rectangle([(8, 6), (24, 12)], fill=color)
            draw.rectangle([(20, 4), (28, 10)], fill=highlight_color)
            draw.polygon([(24, 4), (20, 10), (28, 10)], fill=shadow_color)
            draw.ellipse([(10, 10), (14, 14)], fill=(255, 50, 50))
        else:
            draw.rectangle([(4, 4), (28, 28)], fill=color)
            draw.rectangle([(8, 8), (24, 24)], fill=highlight_color)
        
        img.save(os.path.join(ASSETS_DIR, f'part_{part_id}.png'))

def create_worker_assets():
    tile_size = config.TILE_SIZE
    
    img = Image.new('RGBA', (tile_size, tile_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.ellipse([(20, 8), (44, 32)], fill=(255, 220, 180))
    
    draw.rectangle([(18, 28), (46, 52)], fill=(50, 100, 200))
    
    draw.rectangle([(12, 0), (52, 12)], fill=(255, 200, 0))
    draw.rectangle([(16, 4), (48, 8)], fill=(255, 220, 0))
    
    draw.ellipse([(28, 18), (32, 22)], fill=(0, 0, 0))
    draw.ellipse([(36, 18), (40, 22)], fill=(0, 0, 0))
    
    draw.rectangle([(10, 32), (18, 44)], fill=(255, 220, 180))
    draw.rectangle([(46, 32), (54, 44)], fill=(255, 220, 180))
    
    draw.rectangle([(20, 50), (28, 64)], fill=(100, 100, 120))
    draw.rectangle([(36, 50), (44, 64)], fill=(100, 100, 120))
    
    img.save(os.path.join(ASSETS_DIR, 'worker.png'))
    
    repair_img = img.copy()
    repair_draw = ImageDraw.Draw(repair_img)
    repair_draw.rectangle([(50, 20), (56, 40)], fill=(150, 100, 50))
    repair_draw.rectangle([(48, 18), (58, 24)], fill=(100, 100, 100))
    repair_img.save(os.path.join(ASSETS_DIR, 'worker_repair.png'))

def create_background_assets():
    width = config.SCREEN_WIDTH
    height = config.SCREEN_HEIGHT
    
    img = Image.new('RGBA', (width, height), config.BACKGROUND_COLOR)
    draw = ImageDraw.Draw(img)
    
    for x in range(0, width, config.TILE_SIZE):
        draw.line([(x, 0), (x, height)], fill=config.GRID_COLOR, width=1)
    for y in range(0, height, config.TILE_SIZE):
        draw.line([(0, y), (width, y)], fill=config.GRID_COLOR, width=1)
    
    for i in range(20):
        import random
        x = random.randint(0, width)
        y = random.randint(0, height)
        size = random.randint(2, 6)
        draw.rectangle([(x, y), (x+size, y+size)], fill=(60, 60, 70))
    
    img.save(os.path.join(ASSETS_DIR, 'factory_background.png'))

def create_ui_assets():
    button_colors = {
        'normal': {
            'bg': (70, 70, 90),
            'highlight': (90, 90, 110),
            'text': (255, 255, 255)
        },
        'hover': {
            'bg': (90, 90, 120),
            'highlight': (110, 110, 140),
            'text': (255, 255, 255)
        },
        'disabled': {
            'bg': (50, 50, 60),
            'highlight': (60, 60, 70),
            'text': (128, 128, 128)
        }
    }
    
    button_sizes = [100, 150, 200]
    
    for size in button_sizes:
        for state, colors in button_colors.items():
            img = Image.new('RGBA', (size, 40), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            draw.rectangle([(0, 0), (size-1, 39)], fill=colors['highlight'])
            draw.rectangle([(1, 1), (size-2, 38)], fill=colors['bg'])
            draw.rectangle([(2, 2), (size-3, 37)], fill=colors['highlight'])
            
            img.save(os.path.join(ASSETS_DIR, f'button_{size}_{state}.png'))
    
    panel_size = (300, 400)
    img = Image.new('RGBA', panel_size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (panel_size[0]-1, panel_size[1]-1)], fill=(80, 80, 100))
    draw.rectangle([(2, 2), (panel_size[0]-3, panel_size[1]-3)], fill=(60, 60, 80))
    draw.rectangle([(4, 4), (panel_size[0]-5, 35)], fill=(100, 100, 130))
    
    img.save(os.path.join(ASSETS_DIR, 'panel.png'))
    
    img = Image.new('RGBA', (200, 40), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (199, 39)], fill=(100, 100, 120))
    draw.rectangle([(2, 2), (197, 37)], fill=(50, 50, 70))
    
    draw.rectangle([(4, 4), (195, 35)], fill=(200, 50, 50))
    
    img.save(os.path.join(ASSETS_DIR, 'progress_bar_red.png'))
    
    img = Image.new('RGBA', (200, 40), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (199, 39)], fill=(100, 100, 120))
    draw.rectangle([(2, 2), (197, 37)], fill=(50, 50, 70))
    
    draw.rectangle([(4, 4), (195, 35)], fill=(50, 200, 50))
    
    img.save(os.path.join(ASSETS_DIR, 'progress_bar_green.png'))
    
    img = Image.new('RGBA', (200, 40), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (199, 39)], fill=(100, 100, 120))
    draw.rectangle([(2, 2), (197, 37)], fill=(50, 50, 70))
    
    draw.rectangle([(4, 4), (195, 35)], fill=(200, 200, 50))
    
    img.save(os.path.join(ASSETS_DIR, 'progress_bar_yellow.png'))

def create_icon_assets():
    icon_size = 32
    
    icons = {
        'money': (255, 200, 0),
        'settings': (150, 150, 150),
        'stats': (100, 100, 200),
        'orders': (200, 100, 100),
        'upgrade': (100, 200, 100),
        'repair': (200, 150, 50),
        'pause': (100, 100, 150),
        'play': (50, 150, 50),
        'speed': (200, 100, 200),
    }
    
    for icon_name, color in icons.items():
        img = Image.new('RGBA', (icon_size, icon_size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        highlight = tuple(min(255, c + 30) for c in color)
        shadow = tuple(max(0, c - 20) for c in color)
        
        if icon_name == 'money':
            draw.ellipse([(4, 4), (28, 28)], fill=color)
            draw.ellipse([(6, 6), (26, 26)], fill=highlight)
            draw.text((10, 6), '$', fill=shadow, font=get_font(18))
        elif icon_name == 'settings':
            draw.ellipse([(6, 6), (26, 26)], fill=color)
            draw.ellipse([(12, 12), (20, 20)], fill=shadow)
            for i in range(8):
                import math
                angle = i * math.pi / 4
                x = 16 + int(10 * math.cos(angle))
                y = 16 + int(10 * math.sin(angle))
                draw.rectangle([(x-2, y-2), (x+2, y+2)], fill=highlight)
        elif icon_name == 'stats':
            draw.rectangle([(4, 20), (10, 28)], fill=color)
            draw.rectangle([(12, 16), (18, 28)], fill=highlight)
            draw.rectangle([(20, 12), (26, 28)], fill=shadow)
            draw.rectangle([(28, 8), (28, 28)], fill=color)
        elif icon_name == 'orders':
            draw.rectangle([(4, 4), (28, 28)], fill=color)
            draw.rectangle([(6, 6), (26, 26)], fill=highlight)
            draw.line([(8, 16), (24, 16)], fill=shadow, width=2)
            draw.line([(8, 22), (24, 22)], fill=shadow, width=2)
        elif icon_name == 'upgrade':
            draw.rectangle([(4, 16), (28, 28)], fill=color)
            draw.polygon([(16, 4), (4, 16), (28, 16)], fill=highlight)
        elif icon_name == 'repair':
            draw.rectangle([(12, 8), (20, 24)], fill=color)
            draw.ellipse([(8, 20), (24, 28)], fill=highlight)
            draw.rectangle([(20, 16), (28, 20)], fill=shadow)
        elif icon_name == 'pause':
            draw.rectangle([(8, 8), (14, 24)], fill=color)
            draw.rectangle([(18, 8), (24, 24)], fill=color)
        elif icon_name == 'play':
            draw.polygon([(8, 8), (8, 24), (24, 16)], fill=color)
        elif icon_name == 'speed':
            draw.polygon([(4, 8), (4, 24), (16, 16)], fill=color)
            draw.polygon([(16, 8), (16, 24), (28, 16)], fill=highlight)
        else:
            draw.rectangle([(4, 4), (28, 28)], fill=color)
        
        img.save(os.path.join(ASSETS_DIR, f'icon_{icon_name}.png'))

def generate_all_assets():
    ensure_dir()
    
    print('生成传送带素材...')
    create_conveyor_assets()
    
    print('生成机器素材...')
    create_machine_assets()
    
    print('生成零件素材...')
    create_part_assets()
    
    print('生成工人素材...')
    create_worker_assets()
    
    print('生成背景素材...')
    create_background_assets()
    
    print('生成UI素材...')
    create_ui_assets()
    
    print('生成图标素材...')
    create_icon_assets()
    
    print(f'所有素材已生成到: {ASSETS_DIR}')

if __name__ == '__main__':
    generate_all_assets()
