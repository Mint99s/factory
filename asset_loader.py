# -*- coding: utf-8 -*-
import pygame
import os
import sys

class AssetLoader:
    _instance = None
    _assets = {}
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if AssetLoader._initialized:
            return
        AssetLoader._initialized = True
    
    def load_assets(self, assets_dir):
        AssetLoader._assets = {}
        
        for filename in os.listdir(assets_dir):
            if filename.endswith('.png'):
                filepath = os.path.join(assets_dir, filename)
                try:
                    image = pygame.image.load(filepath).convert_alpha()
                    AssetLoader._assets[filename[:-4]] = image
                except Exception as e:
                    print(f'加载素材失败 {filename}: {e}')
    
    def get_asset(self, asset_name):
        return AssetLoader._assets.get(asset_name, None)
    
    def get_conveyor(self, direction):
        return self.get_asset(f'conveyor_{direction}')
    
    def get_machine(self, machine_type, broken=False):
        suffix = '_broken' if broken else ''
        return self.get_asset(f'machine_{machine_type}{suffix}')
    
    def get_part(self, part_type):
        return self.get_asset(f'part_{part_type}')
    
    def get_worker(self, repairing=False):
        suffix = '_repair' if repairing else ''
        return self.get_asset(f'worker{suffix}')
    
    def get_background(self):
        return self.get_asset('factory_background')
    
    def get_button(self, size, state='normal'):
        return self.get_asset(f'button_{size}_{state}')
    
    def get_panel(self):
        return self.get_asset('panel')
    
    def get_progress_bar(self, color='green'):
        return self.get_asset(f'progress_bar_{color}')
    
    def get_icon(self, icon_name):
        return self.get_asset(f'icon_{icon_name}')

def load_all_assets():
    loader = AssetLoader()
    assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
    loader.load_assets(assets_dir)
    return loader
