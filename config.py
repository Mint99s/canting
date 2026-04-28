# -*- coding: utf-8 -*-
"""游戏配置文件"""

import pygame

# 屏幕设置
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
BROWN = (139, 69, 19)
LIGHT_BROWN = (222, 184, 135)
ORANGE = (255, 165, 0)
PINK = (255, 192, 203)

# 游戏状态
STATE_MENU = 0
STATE_PLAYING = 1
STATE_PAUSED = 2
STATE_DAILY_SETTLEMENT = 3
STATE_GAME_OVER = 4
STATE_VICTORY = 5

# 顾客状态
CUSTOMER_STATE_ENTERING = 0
CUSTOMER_STATE_WAITING_FOR_TABLE = 1
CUSTOMER_STATE_WAITING_TO_ORDER = 2
CUSTOMER_STATE_ORDERING = 3
CUSTOMER_STATE_WAITING_FOR_FOOD = 4
CUSTOMER_STATE_EATING = 5
CUSTOMER_STATE_PAYING = 6
CUSTOMER_STATE_LEAVING = 7
CUSTOMER_STATE_ANGRY = 8

# 订单状态
ORDER_STATE_WAITING = 0
ORDER_STATE_COOKING = 1
ORDER_STATE_READY = 2
ORDER_STATE_DELIVERED = 3
ORDER_STATE_EATEN = 4
ORDER_STATE_PAID = 5

# 厨师状态
CHEF_STATE_IDLE = 0
CHEF_STATE_COOKING = 1

# 服务员状态
WAITER_STATE_IDLE = 0
WAITER_STATE_SERVING = 1
WAITER_STATE_TAKING_ORDER = 2
WAITER_STATE_COLLECTING_PAYMENT = 3

# 菜单定义
MENU_ITEMS = [
    {"id": 1, "name": "番茄炒蛋", "price": 15, "cook_time": 5, "unlock_level": 1, "popularity": 10},
    {"id": 2, "name": "红烧肉", "price": 25, "cook_time": 8, "unlock_level": 1, "popularity": 8},
    {"id": 3, "name": "宫保鸡丁", "price": 22, "cook_time": 6, "unlock_level": 2, "popularity": 9},
    {"id": 4, "name": "清蒸鱼", "price": 35, "cook_time": 12, "unlock_level": 3, "popularity": 7},
    {"id": 5, "name": "麻婆豆腐", "price": 18, "cook_time": 5, "unlock_level": 2, "popularity": 9},
    {"id": 6, "name": "糖醋里脊", "price": 28, "cook_time": 7, "unlock_level": 3, "popularity": 8},
    {"id": 7, "name": "北京烤鸭", "price": 68, "cook_time": 20, "unlock_level": 5, "popularity": 6},
    {"id": 8, "name": "水煮鱼", "price": 45, "cook_time": 15, "unlock_level": 4, "popularity": 7},
]

# 员工类型
STAFF_TYPES = {
    "chef": {"name": "厨师", "base_wage": 100, "max_level": 5, "level_up_cost": [200, 500, 1000, 2000], "cook_speed_bonus": [0, 0.1, 0.2, 0.3, 0.5]},
    "waiter": {"name": "服务员", "base_wage": 80, "max_level": 5, "level_up_cost": [150, 400, 800, 1500], "service_speed_bonus": [0, 0.1, 0.2, 0.3, 0.5]}
}

# 游戏难度设置
DIFFICULTY_SETTINGS = {
    "customer_spawn_rate": 0.02,  # 每帧生成顾客的概率
    "max_customers": 15,
    "initial_gold": 500,
    "daily_expenses": 200,  # 每日固定支出
    "max_days": 30,  # 游戏总天数
    "fail_gold": -1000,  # 金币低于此值游戏失败
    "target_gold": 10000,  # 目标金币
}

# 顾客等待时间设置
CUSTOMER_WAIT_TIMES = {
    "for_table": 30,  # 等待桌子的时间（秒）
    "to_order": 20,  # 等待点餐的时间（秒）
    "for_food": 60,  # 等待食物的时间（秒）
    "eating": 30,  # 用餐时间（秒）
}

# 满意度设置
SATISFACTION_SETTINGS = {
    "max": 100,
    "initial": 70,
    "wait_table_penalty": 10,  # 等待桌子超时的满意度惩罚
    "wait_order_penalty": 8,  # 等待点餐超时的满意度惩罚
    "wait_food_penalty": 15,  # 等待食物超时的满意度惩罚
    "good_service_bonus": 5,  # 良好服务的满意度奖励
    "tip_bonus": 0.1,  # 满意度影响小费的比例
}

# 餐桌设置
TABLE_SETTINGS = {
    "positions": [
        (200, 300), (400, 300), (600, 300), (800, 300),
        (200, 500), (400, 500), (600, 500), (800, 500),
    ],
    "capacity": 2,  # 每张桌子可坐人数
}

# 厨房设置
KITCHEN_SETTINGS = {
    "position": (1000, 400),
    "stove_count": 2,  # 初始炉灶数量
}

# 字体设置
FONT_SMALL = 20
FONT_MEDIUM = 30
FONT_LARGE = 50

# 按钮设置
BUTTON_WIDTH = 150
BUTTON_HEIGHT = 50
BUTTON_RADIUS = 10

# 动画设置
ANIMATION_SPEED = 0.1

# 音效文件路径（如果有）
SOUND_EFFECTS = {
    "customer_enter": "assets/sounds/customer_enter.wav",
    "order_taken": "assets/sounds/order_taken.wav",
    "food_ready": "assets/sounds/food_ready.wav",
    "cash_register": "assets/sounds/cash_register.wav",
    "angry_customer": "assets/sounds/angry_customer.wav",
}

# 素材路径配置
ASSET_PATHS = {
    # 顾客素材
    "customers": [
        "assets/customers/customer_1_male_young.png",
        "assets/customers/customer_2_male_young.png",
        "assets/customers/customer_3_male_middle.png",
        "assets/customers/customer_4_male_middle.png",
        "assets/customers/customer_5_male_old.png",
        "assets/customers/customer_6_male_old.png",
        "assets/customers/customer_7_female_young.png",
        "assets/customers/customer_8_female_young.png",
        "assets/customers/customer_9_female_middle.png",
        "assets/customers/customer_10_female_middle.png",
        "assets/customers/customer_11_female_old.png",
        "assets/customers/customer_12_female_old.png",
    ],
    
    # 家具素材
    "furniture": {
        "table": "assets/furniture/table.png",
        "stove_idle": "assets/furniture/stove_idle.png",
        "stove_cooking": "assets/furniture/stove_cooking.png",
    },
    
    # 食物素材
    "food": {
        "dish": "assets/food/dish.png",
        "rice": "assets/food/rice.png",
    },
    
    # UI素材
    "ui": {
        "background": "assets/ui/background.png",
        "button_start": "assets/ui/button_start.png",
        "button_quit": "assets/ui/button_quit.png",
        "button_pause": "assets/ui/button_pause.png",
        "button_continue": "assets/ui/button_continue.png",
        "button_upgrade": "assets/ui/button_upgrade.png",
        "button_unlock": "assets/ui/button_unlock.png",
        "button_next_day": "assets/ui/button_next_day.png",
        "button_end_day": "assets/ui/button_end_day.png",
    }
}
