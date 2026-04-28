# -*- coding: utf-8 -*-
"""游戏对象类"""

import pygame
import random
import os
from config import *


# 全局素材缓存
_asset_cache = {}


def load_asset(path, scale_size=None):
    """加载素材并缓存"""
    global _asset_cache
    
    if path in _asset_cache:
        return _asset_cache[path]
    
    try:
        if os.path.exists(path):
            image = pygame.image.load(path).convert_alpha()
            if scale_size:
                image = pygame.transform.scale(image, scale_size)
            _asset_cache[path] = image
            return image
    except Exception as e:
        print(f"警告: 无法加载素材 {path}: {e}")
    
    _asset_cache[path] = None
    return None


# 预加载顾客素材
_customer_images = []
for path in ASSET_PATHS['customers']:
    img = load_asset(path)
    if img:
        _customer_images.append(img)

# 预加载家具素材
_table_image = load_asset(ASSET_PATHS['furniture']['table'])
_stove_idle_image = load_asset(ASSET_PATHS['furniture']['stove_idle'])
_stove_cooking_image = load_asset(ASSET_PATHS['furniture']['stove_cooking'])

# 预加载食物素材
_dish_image = load_asset(ASSET_PATHS['food']['dish'])
_rice_image = load_asset(ASSET_PATHS['food']['rice'])


class Customer:
    """顾客类"""
    
    def __init__(self, game):
        self.game = game
        self.id = random.randint(1000, 9999)
        self.state = CUSTOMER_STATE_ENTERING
        self.table = None
        self.order = None
        self.patience = 100
        self.satisfaction = 70
        self.wait_timer = 0
        self.eating_timer = 0
        
        # 随机生成顾客属性
        self.gender = random.choice(['male', 'female'])
        self.age = random.choice(['young', 'middle', 'old'])
        self.personality = random.choice(['patient', 'normal', 'impatient'])
        
        # 外观属性
        self.color = self._get_random_color()
        self.size = (40, 60)
        
        # 加载顾客图片
        self.image = None
        if _customer_images:
            self.image = random.choice(_customer_images)
            # 调整图片大小
            if self.image:
                self.image = pygame.transform.scale(self.image, (50, 80))
        
        # 位置和动画
        self.x = -50
        self.y = SCREEN_HEIGHT // 2
        self.target_x = SCREEN_WIDTH // 2
        self.target_y = SCREEN_HEIGHT // 2
        self.speed = 2
        
    def _get_random_color(self):
        """获取随机颜色"""
        colors = [
            (255, 182, 193),  # 粉色
            (173, 216, 230),  # 浅蓝
            (144, 238, 144),  # 浅绿
            (255, 218, 185),  # 桃色
            (221, 160, 221),  # 淡紫
        ]
        return random.choice(colors)
    
    def update(self, dt):
        """更新顾客状态"""
        # 移动动画
        if self.x != self.target_x or self.y != self.target_y:
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            distance = (dx**2 + dy**2)**0.5
            if distance > self.speed:
                self.x += (dx / distance) * self.speed
                self.y += (dy / distance) * self.speed
            else:
                self.x = self.target_x
                self.y = self.target_y
        
        # 更新等待计时器
        if self.state in [CUSTOMER_STATE_WAITING_FOR_TABLE, 
                          CUSTOMER_STATE_WAITING_TO_ORDER,
                          CUSTOMER_STATE_WAITING_FOR_FOOD]:
            self.wait_timer += dt
            patience_decrease = dt * 0.5
            if self.personality == 'impatient':
                patience_decrease *= 1.5
            elif self.personality == 'patient':
                patience_decrease *= 0.5
            self.patience -= patience_decrease
            
            # 检查是否超时
            if self.wait_timer > CUSTOMER_WAIT_TIMES['for_table'] and self.state == CUSTOMER_STATE_WAITING_FOR_TABLE:
                self._become_angry()
                self.game.satisfaction -= SATISFACTION_SETTINGS['wait_table_penalty']
            elif self.wait_timer > CUSTOMER_WAIT_TIMES['to_order'] and self.state == CUSTOMER_STATE_WAITING_TO_ORDER:
                self._become_angry()
                self.game.satisfaction -= SATISFACTION_SETTINGS['wait_order_penalty']
            elif self.wait_timer > CUSTOMER_WAIT_TIMES['for_food'] and self.state == CUSTOMER_STATE_WAITING_FOR_FOOD:
                self._become_angry()
                self.game.satisfaction -= SATISFACTION_SETTINGS['wait_food_penalty']
        
        # 更新用餐计时器
        if self.state == CUSTOMER_STATE_EATING:
            self.eating_timer += dt
            if self.eating_timer > CUSTOMER_WAIT_TIMES['eating']:
                self.state = CUSTOMER_STATE_PAYING
                # 通知服务员来收款
                for waiter in self.game.waiters:
                    if waiter.state == WAITER_STATE_IDLE:
                        waiter.assign_task(self, WAITER_STATE_COLLECTING_PAYMENT)
                        break
    
    def _become_angry(self):
        """顾客生气"""
        self.state = CUSTOMER_STATE_ANGRY
        self.satisfaction = max(0, self.satisfaction - 20)
        self.target_x = -50
        self.target_y = SCREEN_HEIGHT // 2
    
    def assign_table(self, table):
        """分配桌子"""
        self.table = table
        self.state = CUSTOMER_STATE_WAITING_TO_ORDER
        self.target_x = table.x
        self.target_y = table.y - 30
        self.wait_timer = 0
        self.patience = 100
    
    def place_order(self, menu_item):
        """点餐"""
        from game_logic import Order
        self.order = Order(self, menu_item)
        self.state = CUSTOMER_STATE_WAITING_FOR_FOOD
        self.wait_timer = 0
        return self.order
    
    def receive_food(self):
        """收到食物"""
        self.state = CUSTOMER_STATE_EATING
        self.eating_timer = 0
        # 奖励满意度
        if self.patience > 70:
            self.satisfaction = min(100, self.satisfaction + SATISFACTION_SETTINGS['good_service_bonus'])
            self.game.satisfaction = min(100, self.game.satisfaction + 2)
    
    def pay(self):
        """支付"""
        if self.order:
            base_price = self.order.menu_item['price']
            # 根据满意度计算小费
            tip_percentage = (self.satisfaction / 100) * SATISFACTION_SETTINGS['tip_bonus']
            tip = base_price * tip_percentage
            total = base_price + tip
            
            self.game.gold += total
            self.game.daily_revenue += total
            
            # 更新满意度
            if self.satisfaction > 50:
                self.game.satisfaction = min(100, self.game.satisfaction + 1)
            else:
                self.game.satisfaction = max(0, self.game.satisfaction - 1)
            
            self.state = CUSTOMER_STATE_LEAVING
            self.target_x = -50
            self.target_y = SCREEN_HEIGHT // 2
    
    def draw(self, screen):
        """绘制顾客"""
        # 优先使用PNG素材
        if self.image:
            # 绘制PNG图片
            img_rect = self.image.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(self.image, img_rect)
        else:
            # 备用：使用原有的绘制方法
            # 绘制身体
            pygame.draw.ellipse(screen, self.color, 
                               (self.x - self.size[0]//2, self.y - self.size[1]//2, 
                                self.size[0], self.size[1]))
            
            # 绘制头部
            head_color = (255, 228, 196)  # 肤色
            pygame.draw.circle(screen, head_color, (int(self.x), int(self.y - self.size[1]//2 + 10)), 15)
        
        # 绘制状态指示（无论是否使用PNG素材都需要显示）
        if self.state == CUSTOMER_STATE_ANGRY:
            # 生气表情
            if not self.image:
                pygame.draw.circle(screen, RED, (int(self.x), int(self.y - self.size[1]//2 + 10)), 15, 2)
            # 绘制愤怒符号
            font = pygame.font.Font(None, 20)
            text = font.render("!", True, RED)
            screen.blit(text, (self.x + 15, self.y - 40))
        elif self.state == CUSTOMER_STATE_WAITING_FOR_TABLE:
            # 等待桌子
            font = pygame.font.Font(None, 18)
            text = font.render("等待座位", True, BLUE)
            screen.blit(text, (self.x - 25, self.y - 50))
        elif self.state == CUSTOMER_STATE_WAITING_TO_ORDER:
            # 等待点餐
            font = pygame.font.Font(None, 18)
            text = font.render("需要点餐", True, ORANGE)
            screen.blit(text, (self.x - 25, self.y - 50))
        elif self.state == CUSTOMER_STATE_WAITING_FOR_FOOD:
            # 等待食物
            font = pygame.font.Font(None, 18)
            text = font.render("等待食物", True, YELLOW)
            screen.blit(text, (self.x - 25, self.y - 50))
        elif self.state == CUSTOMER_STATE_EATING:
            # 用餐中
            font = pygame.font.Font(None, 18)
            text = font.render("用餐中", True, GREEN)
            screen.blit(text, (self.x - 20, self.y - 50))
        
        # 绘制耐心条（无论是否使用PNG素材都需要显示）
        if self.state not in [CUSTOMER_STATE_LEAVING, CUSTOMER_STATE_ANGRY, CUSTOMER_STATE_ENTERING]:
            bar_width = 40
            bar_height = 5
            bar_x = self.x - bar_width // 2
            bar_y = self.y + 40
            
            # 背景
            pygame.draw.rect(screen, LIGHT_GRAY, (bar_x, bar_y, bar_width, bar_height))
            
            # 填充
            patience_color = GREEN if self.patience > 60 else YELLOW if self.patience > 30 else RED
            fill_width = int(bar_width * (self.patience / 100))
            pygame.draw.rect(screen, patience_color, (bar_x, bar_y, fill_width, bar_height))


class Table:
    """餐桌类"""
    
    def __init__(self, x, y, table_id):
        self.id = table_id
        self.x = x
        self.y = y
        self.width = 100
        self.height = 80
        self.customers = []
        self.is_available = True
        self.orders = []
        
    def add_customer(self, customer):
        """添加顾客到桌子"""
        if len(self.customers) < TABLE_SETTINGS['capacity']:
            self.customers.append(customer)
            if len(self.customers) >= TABLE_SETTINGS['capacity']:
                self.is_available = False
            return True
        return False
    
    def remove_customer(self, customer):
        """从桌子移除顾客"""
        if customer in self.customers:
            self.customers.remove(customer)
            self.is_available = True
    
    def draw(self, screen):
        """绘制桌子"""
        # 优先使用PNG素材
        if _table_image:
            # 调整图片大小
            scaled_table = pygame.transform.scale(_table_image, (self.width + 20, self.height + 50))
            img_rect = scaled_table.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(scaled_table, img_rect)
        else:
            # 备用：使用原有的绘制方法
            # 绘制桌面
            pygame.draw.rect(screen, BROWN, 
                            (self.x - self.width//2, self.y - self.height//2, 
                             self.width, self.height), border_radius=10)
            
            # 绘制桌面边缘
            pygame.draw.rect(screen, LIGHT_BROWN, 
                            (self.x - self.width//2 + 5, self.y - self.height//2 + 5, 
                             self.width - 10, self.height - 10), border_radius=8)
            
            # 绘制桌腿
            leg_width = 10
            leg_height = 30
            pygame.draw.rect(screen, DARK_GRAY, 
                            (self.x - self.width//2 + 10, self.y + self.height//2, 
                             leg_width, leg_height))
            pygame.draw.rect(screen, DARK_GRAY, 
                            (self.x + self.width//2 - 20, self.y + self.height//2, 
                             leg_width, leg_height))
        
        # 绘制可用状态指示（无论是否使用PNG素材都需要显示）
        if self.is_available:
            font = pygame.font.Font(None, 20)
            text = font.render("空闲", True, GREEN)
            screen.blit(text, (self.x - 15, self.y - 10))
        else:
            # 显示座位上的顾客数量
            font = pygame.font.Font(None, 20)
            text = font.render(f"{len(self.customers)}/{TABLE_SETTINGS['capacity']}", True, BLUE)
            screen.blit(text, (self.x - 15, self.y - 10))


class Chef:
    """厨师类"""
    
    def __init__(self, chef_id, level=1):
        self.id = chef_id
        self.level = level
        self.state = CHEF_STATE_IDLE
        self.current_order = None
        self.cook_timer = 0
        
    def update(self, dt):
        """更新厨师状态"""
        if self.state == CHEF_STATE_COOKING and self.current_order:
            self.cook_timer += dt
            
            # 计算烹饪速度加成
            cook_speed_bonus = STAFF_TYPES['chef']['cook_speed_bonus'][self.level - 1]
            effective_cook_time = self.current_order.menu_item['cook_time'] * (1 - cook_speed_bonus)
            
            if self.cook_timer >= effective_cook_time:
                # 菜品完成
                self.current_order.state = ORDER_STATE_READY
                self.current_order = None
                self.state = CHEF_STATE_IDLE
                self.cook_timer = 0
    
    def start_cooking(self, order):
        """开始烹饪"""
        if self.state == CHEF_STATE_IDLE:
            self.current_order = order
            self.state = CHEF_STATE_COOKING
            order.state = ORDER_STATE_COOKING
            self.cook_timer = 0
            return True
        return False
    
    def level_up(self):
        """升级"""
        if self.level < STAFF_TYPES['chef']['max_level']:
            self.level += 1
            return True
        return False
    
    def draw(self, screen, x, y):
        """绘制厨师"""
        # 优先使用PNG素材绘制炉灶
        stove_image = _stove_cooking_image if self.state == CHEF_STATE_COOKING else _stove_idle_image
        if stove_image:
            # 调整图片大小
            scaled_stove = pygame.transform.scale(stove_image, (100, 80))
            img_rect = scaled_stove.get_rect(center=(int(x), int(y)))
            screen.blit(scaled_stove, img_rect)
        else:
            # 备用：使用原有的绘制方法
            # 厨师身体
            pygame.draw.ellipse(screen, WHITE, (x - 20, y - 30, 40, 60))
            
            # 厨师帽
            pygame.draw.polygon(screen, WHITE, [(x - 25, y - 40), (x, y - 70), (x + 25, y - 40)])
            
            # 头部
            pygame.draw.circle(screen, (255, 228, 196), (x, y - 30), 15)
        
        # 状态指示（无论是否使用PNG素材都需要显示）
        if self.state == CHEF_STATE_COOKING:
            font = pygame.font.Font(None, 20)
            text = font.render("烹饪中", True, ORANGE)
            screen.blit(text, (x - 25, y + 40))
            
            # 绘制烹饪进度条
            if self.current_order:
                bar_width = 50
                bar_height = 6
                bar_x = x - bar_width // 2
                bar_y = y + 55
                
                pygame.draw.rect(screen, LIGHT_GRAY, (bar_x, bar_y, bar_width, bar_height))
                
                cook_speed_bonus = STAFF_TYPES['chef']['cook_speed_bonus'][self.level - 1]
                effective_cook_time = self.current_order.menu_item['cook_time'] * (1 - cook_speed_bonus)
                progress = min(1, self.cook_timer / effective_cook_time)
                
                fill_width = int(bar_width * progress)
                pygame.draw.rect(screen, ORANGE, (bar_x, bar_y, fill_width, bar_height))
        else:
            font = pygame.font.Font(None, 20)
            text = font.render("空闲", True, GREEN)
            screen.blit(text, (x - 15, y + 40))
        
        # 显示等级
        font = pygame.font.Font(None, 18)
        level_text = font.render(f"Lv.{self.level}", True, BLUE)
        screen.blit(level_text, (x - 15, y - 80))


class Waiter:
    """服务员类"""
    
    def __init__(self, waiter_id, level=1):
        self.id = waiter_id
        self.level = level
        self.state = WAITER_STATE_IDLE
        self.current_task = None
        self.task_type = None
        self.x = KITCHEN_SETTINGS['position'][0] - 100
        self.y = KITCHEN_SETTINGS['position'][1]
        self.speed = 3
        
    def update(self, dt):
        """更新服务员状态"""
        if self.state == WAITER_STATE_SERVING:
            # 移动到目标位置
            if self.current_task:
                # 确定目标位置
                if self.task_type == WAITER_STATE_SERVING and isinstance(self.current_task, Order):
                    # 送食物到顾客
                    target_x = self.current_task.customer.x
                    target_y = self.current_task.customer.y
                elif self.task_type == WAITER_STATE_TAKING_ORDER and isinstance(self.current_task, Customer):
                    # 为顾客点餐
                    target_x = self.current_task.x
                    target_y = self.current_task.y
                elif self.task_type == WAITER_STATE_COLLECTING_PAYMENT and isinstance(self.current_task, Customer):
                    # 收取费用
                    target_x = self.current_task.x
                    target_y = self.current_task.y
                else:
                    target_x = self.x
                    target_y = self.y
                
                # 移动
                dx = target_x - self.x
                dy = target_y - self.y
                distance = (dx**2 + dy**2)**0.5
                
                if distance > self.speed:
                    self.x += (dx / distance) * self.speed
                    self.y += (dy / distance) * self.speed
                else:
                    # 到达目标位置，执行任务
                    self.x = target_x
                    self.y = target_y
                    self._complete_task()
    
    def _complete_task(self):
        """完成任务"""
        if self.task_type == WAITER_STATE_SERVING and isinstance(self.current_task, Order):
            # 送食物
            self.current_task.customer.receive_food()
            self.current_task.state = ORDER_STATE_DELIVERED
            self.state = WAITER_STATE_IDLE
            self.current_task = None
            
        elif self.task_type == WAITER_STATE_TAKING_ORDER and isinstance(self.current_task, Customer):
            # 为顾客点餐
            if self.current_task.state == CUSTOMER_STATE_WAITING_TO_ORDER:
                # 随机选择菜单（根据解锁等级和受欢迎程度）
                available_menu = [item for item in MENU_ITEMS if item['unlock_level'] <= self.current_task.game.menu_level]
                if available_menu:
                    # 根据受欢迎程度加权随机选择
                    total_popularity = sum(item['popularity'] for item in available_menu)
                    rand_value = random.randint(1, total_popularity)
                    
                    current = 0
                    selected_item = None
                    for item in available_menu:
                        current += item['popularity']
                        if current >= rand_value:
                            selected_item = item
                            break
                    
                    if selected_item:
                        order = self.current_task.place_order(selected_item)
                        # 将订单添加到厨房队列
                        self.current_task.game.kitchen_queue.append(order)
                
                self.state = WAITER_STATE_IDLE
                self.current_task = None
                
        elif self.task_type == WAITER_STATE_COLLECTING_PAYMENT and isinstance(self.current_task, Customer):
            # 收取费用
            if self.current_task.state == CUSTOMER_STATE_PAYING:
                self.current_task.pay()
                # 从桌子移除顾客
                if self.current_task.table:
                    self.current_task.table.remove_customer(self.current_task)
                
                self.state = WAITER_STATE_IDLE
                self.current_task = None
    
    def assign_task(self, task, task_type):
        """分配任务"""
        if self.state == WAITER_STATE_IDLE:
            self.current_task = task
            self.task_type = task_type
            self.state = WAITER_STATE_SERVING
            return True
        return False
    
    def level_up(self):
        """升级"""
        if self.level < STAFF_TYPES['waiter']['max_level']:
            self.level += 1
            # 升级后速度提升
            self.speed = 3 + self.level * 0.5
            return True
        return False
    
    def draw(self, screen):
        """绘制服务员"""
        # 服务员身体
        pygame.draw.ellipse(screen, LIGHT_GRAY, (self.x - 15, self.y - 25, 30, 50))
        
        # 头部
        pygame.draw.circle(screen, (255, 228, 196), (self.x, self.y - 25), 12)
        
        # 托盘
        if self.task_type == WAITER_STATE_SERVING:
            pygame.draw.ellipse(screen, BROWN, (self.x - 20, self.y - 40, 40, 10))
        
        # 状态指示
        if self.state == WAITER_STATE_SERVING:
            font = pygame.font.Font(None, 18)
            if self.task_type == WAITER_STATE_TAKING_ORDER:
                text = font.render("点餐中", True, ORANGE)
            elif self.task_type == WAITER_STATE_SERVING:
                text = font.render("送餐中", True, GREEN)
            elif self.task_type == WAITER_STATE_COLLECTING_PAYMENT:
                text = font.render("收款中", True, BLUE)
            else:
                text = font.render("服务中", True, YELLOW)
            screen.blit(text, (self.x - 25, self.y + 30))
        else:
            font = pygame.font.Font(None, 18)
            text = font.render("空闲", True, GREEN)
            screen.blit(text, (self.x - 15, self.y + 30))
        
        # 显示等级
        font = pygame.font.Font(None, 16)
        level_text = font.render(f"Lv.{self.level}", True, BLUE)
        screen.blit(level_text, (self.x - 12, self.y - 45))
