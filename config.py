# -*- coding: utf-8 -*-
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
TILE_SIZE = 64

BACKGROUND_COLOR = (50, 50, 60)
GRID_COLOR = (70, 70, 80)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)

PART_TYPES = {
    'iron_ore': {'name': '铁矿石', 'value': 5, 'color': (139, 69, 19)},
    'coal': {'name': '煤炭', 'value': 3, 'color': (50, 50, 50)},
    'iron_ingot': {'name': '铁锭', 'value': 15, 'color': (192, 192, 192)},
    'steel_ingot': {'name': '钢锭', 'value': 30, 'color': (160, 160, 180)},
    'gear': {'name': '齿轮', 'value': 25, 'color': (150, 150, 150)},
    'screw': {'name': '螺丝', 'value': 10, 'color': (180, 180, 160)},
    'circuit_board': {'name': '电路板', 'value': 50, 'color': (0, 100, 0)},
    'engine': {'name': '发动机', 'value': 150, 'color': (100, 100, 120)},
    'robot_arm': {'name': '机械臂', 'value': 200, 'color': (80, 80, 100)},
}

MACHINE_TYPES = {
    'miner': {
        'name': '采矿机',
        'base_price': 100,
        'base_speed': 1.0,
        'produces': ['iron_ore', 'coal'],
        'color': (100, 100, 120),
        'max_level': 5,
        'upgrade_cost_multiplier': 1.5,
        'fail_chance': 0.001,
    },
    'smelter': {
        'name': '熔炉',
        'base_price': 200,
        'base_speed': 1.0,
        'input': [['iron_ore', 'coal']],
        'output': ['iron_ingot'],
        'color': (200, 100, 50),
        'max_level': 5,
        'upgrade_cost_multiplier': 1.5,
        'fail_chance': 0.002,
    },
    'steel_mill': {
        'name': '炼钢炉',
        'base_price': 500,
        'base_speed': 1.0,
        'input': [['iron_ingot', 'coal']],
        'output': ['steel_ingot'],
        'color': (180, 80, 30),
        'max_level': 5,
        'upgrade_cost_multiplier': 1.6,
        'fail_chance': 0.003,
    },
    'machine_press': {
        'name': '冲压机',
        'base_price': 300,
        'base_speed': 1.0,
        'input': [['steel_ingot']],
        'output': ['gear'],
        'color': (120, 120, 150),
        'max_level': 5,
        'upgrade_cost_multiplier': 1.5,
        'fail_chance': 0.002,
    },
    'lathe': {
        'name': '车床',
        'base_price': 250,
        'base_speed': 1.0,
        'input': [['steel_ingot']],
        'output': ['screw'],
        'color': (130, 130, 160),
        'max_level': 5,
        'upgrade_cost_multiplier': 1.5,
        'fail_chance': 0.002,
    },
    'assembly': {
        'name': '组装机',
        'base_price': 400,
        'base_speed': 0.8,
        'input': [['gear', 'screw', 'steel_ingot']],
        'output': ['engine'],
        'color': (100, 100, 140),
        'max_level': 5,
        'upgrade_cost_multiplier': 1.7,
        'fail_chance': 0.004,
    },
    'advanced_assembly': {
        'name': '高级组装机',
        'base_price': 800,
        'base_speed': 0.6,
        'input': [['engine', 'circuit_board', 'steel_ingot']],
        'output': ['robot_arm'],
        'color': (80, 80, 120),
        'max_level': 5,
        'upgrade_cost_multiplier': 1.8,
        'fail_chance': 0.005,
    },
    'circuit_fabricator': {
        'name': '电路板制造机',
        'base_price': 600,
        'base_speed': 0.9,
        'input': [['steel_ingot', 'coal']],
        'output': ['circuit_board'],
        'color': (50, 120, 80),
        'max_level': 5,
        'upgrade_cost_multiplier': 1.6,
        'fail_chance': 0.003,
    },
}

CONVEYOR_SPEED = 2.0

WORKER_BASE_SPEED = 1.0
WORKER_REPAIR_TIME = 30.0

DAY_DURATION = 120.0
STARTING_MONEY = 1000

ORDER_TYPES = [
    {
        'id': 'small_iron',
        'name': '小批量铁锭订单',
        'requirements': {'iron_ingot': 5},
        'reward': 100,
        'time_limit': 60,
        'difficulty': 'easy',
    },
    {
        'id': 'medium_gear',
        'name': '齿轮订单',
        'requirements': {'gear': 10},
        'reward': 350,
        'time_limit': 120,
        'difficulty': 'medium',
    },
    {
        'id': 'engine_order',
        'name': '发动机订单',
        'requirements': {'engine': 3},
        'reward': 600,
        'time_limit': 180,
        'difficulty': 'hard',
    },
    {
        'id': 'robot_arm_order',
        'name': '机械臂订单',
        'requirements': {'robot_arm': 2},
        'reward': 500,
        'time_limit': 240,
        'difficulty': 'hard',
    },
    {
        'id': 'circuit_board_order',
        'name': '电路板订单',
        'requirements': {'circuit_board': 8},
        'reward': 500,
        'time_limit': 150,
        'difficulty': 'medium',
    },
]
