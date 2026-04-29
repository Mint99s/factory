# -*- coding: utf-8 -*-
import pygame
import os

_font_cache = {}
_default_font = None

def get_system_fonts():
    possible_fonts = [
        'msyh.ttc',
        'simhei.ttf',
        'simsun.ttc',
        'simkai.ttf',
        'mingliu.ttc',
        'meiryo.ttc',
        'msgothic.ttc',
        'msmincho.ttc',
    ]
    return possible_fonts

def find_chinese_font(size):
    font_names = get_system_fonts()
    
    for font_name in font_names:
        try:
            font = pygame.font.Font(font_name, size)
            return font
        except:
            continue
    
    try:
        windows_fonts_path = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts')
        for font_name in font_names:
            font_path = os.path.join(windows_fonts_path, font_name)
            if os.path.exists(font_path):
                try:
                    font = pygame.font.Font(font_path, size)
                    return font
                except:
                    continue
    except:
        pass
    
    return pygame.font.SysFont('microsoftjhengheimicrosoftjhengheiui', size)

def get_font(size):
    global _font_cache
    
    if size not in _font_cache:
        try:
            font = find_chinese_font(size)
            _font_cache[size] = font
        except Exception as e:
            print(f'字体加载失败: {e}')
            _font_cache[size] = pygame.font.Font(None, size)
    
    return _font_cache[size]

def render_text(text, size, color, antialias=True):
    font = get_font(size)
    try:
        return font.render(text, antialias, color)
    except:
        return font.render(str(text), antialias, color)

def get_default_font():
    global _default_font
    if _default_font is None:
        _default_font = get_font(18)
    return _default_font
