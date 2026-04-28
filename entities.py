# -*- coding: utf-8 -*-
"""游戏对象类 - 卡通风格"""

import pygame
import random
import os
from config import *
from utils import (
    get_chinese_font, draw_text, draw_rounded_rect,
    draw_cartoon_character, draw_cartoon_table, 
    draw_cartoon_stove, draw_cartoon_button
)


class Customer:
    """顾客类 - 卡通风格"""
    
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
        
        # 位置和动画
        self.x = -50
        self.y = SCREEN_HEIGHT // 2
        self.target_x = SCREEN_WIDTH // 2
        self.target_y = SCREEN_HEIGHT // 2
        self.speed = 2
        
        # 动画帧计数器
        self.anim_frame = 0
        self.anim_timer = 0
        
    def update(self, dt):
        """更新顾客状态"""
        # 动画帧更新
        self.anim_timer += dt
        if self.anim_timer > 0.1:
            self.anim_frame = (self.anim_frame + 1) % 4
            self.anim_timer = 0
        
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
    
    def get_mood(self):
        """获取心情"""
        if self.state == CUSTOMER_STATE_ANGRY:
            return 'angry'
        elif self.patience > 60:
            return 'happy'
        else:
            return 'neutral'
    
    def draw(self, screen):
        """绘制顾客 - 卡通风格"""
        # 确定心情
        mood = self.get_mood()
        
        # 绘制卡通角色
        draw_cartoon_character(
            screen, int(self.x), int(self.y),
            character_type='customer',
            gender=self.gender,
            mood=mood
        )
        
        # 绘制状态指示
        status_text = ""
        status_color = (0, 0, 0)
        
        if self.state == CUSTOMER_STATE_ANGRY:
            # 生气表情 - 红色感叹号
            font = get_chinese_font(24)
            text = font.render("!", True, (255, 0, 0))
            screen.blit(text, (self.x + 15, self.y - 50))
        elif self.state == CUSTOMER_STATE_WAITING_FOR_TABLE:
            status_text = "等待座位"
            status_color = (65, 105, 225)
        elif self.state == CUSTOMER_STATE_WAITING_TO_ORDER:
            status_text = "需要点餐"
            status_color = (255, 140, 0)
        elif self.state == CUSTOMER_STATE_WAITING_FOR_FOOD:
            status_text = "等待食物"
            status_color = (255, 215, 0)
        elif self.state == CUSTOMER_STATE_EATING:
            status_text = "用餐中"
            status_color = (50, 205, 50)
        
        if status_text:
            draw_text(screen, status_text, self.x, self.y - 55, size=18, color=status_color, center=True)
        
        # 绘制耐心条
        if self.state not in [CUSTOMER_STATE_LEAVING, CUSTOMER_STATE_ANGRY, CUSTOMER_STATE_ENTERING]:
            bar_width = 50
            bar_height = 8
            bar_x = self.x - bar_width // 2
            bar_y = self.y + 45
            
            # 背景（圆角）
            draw_rounded_rect(screen, (200, 200, 200), (bar_x, bar_y, bar_width, bar_height), 4)
            
            # 填充
            patience_color = (50, 205, 50) if self.patience > 60 else (255, 215, 0) if self.patience > 30 else (255, 69, 0)
            fill_width = int(bar_width * (self.patience / 100))
            if fill_width > 0:
                draw_rounded_rect(screen, patience_color, (bar_x, bar_y, fill_width, bar_height), 4)


class Table:
    """餐桌类 - 卡通风格"""
    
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
        """绘制桌子 - 卡通风格"""
        # 绘制卡通餐桌
        draw_cartoon_table(screen, int(self.x), int(self.y), self.is_available)
        
        # 显示座位上的顾客数量
        if not self.is_available:
            text = f"{len(self.customers)}/{TABLE_SETTINGS['capacity']}"
            draw_text(screen, text, self.x, self.y - 15, size=20, color=(65, 105, 225), center=True)


class Chef:
    """厨师类 - 卡通风格"""
    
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
        """绘制厨师 - 卡通风格"""
        # 绘制炉灶
        is_cooking = self.state == CHEF_STATE_COOKING
        draw_cartoon_stove(screen, int(x), int(y), is_cooking)
        
        # 绘制厨师角色（在炉灶旁边）
        chef_x = x - 50
        chef_y = y
        mood = 'happy' if not is_cooking else 'neutral'
        draw_cartoon_character(
            screen, int(chef_x), int(chef_y),
            character_type='chef',
            gender='male',
            mood=mood
        )
        
        # 状态指示
        if self.state == CHEF_STATE_COOKING:
            draw_text(screen, "烹饪中", x, y + 50, size=18, color=(255, 140, 0), center=True)
            
            # 绘制烹饪进度条
            if self.current_order:
                bar_width = 60
                bar_height = 8
                bar_x = x - bar_width // 2
                bar_y = y + 65
                
                draw_rounded_rect(screen, (200, 200, 200), (bar_x, bar_y, bar_width, bar_height), 4)
                
                cook_speed_bonus = STAFF_TYPES['chef']['cook_speed_bonus'][self.level - 1]
                effective_cook_time = self.current_order.menu_item['cook_time'] * (1 - cook_speed_bonus)
                progress = min(1, self.cook_timer / effective_cook_time)
                
                fill_width = int(bar_width * progress)
                if fill_width > 0:
                    draw_rounded_rect(screen, (255, 140, 0), (bar_x, bar_y, fill_width, bar_height), 4)
        else:
            draw_text(screen, "空闲", x, y + 50, size=18, color=(50, 205, 50), center=True)
        
        # 显示等级
        draw_text(screen, f"Lv.{self.level}", x, y - 60, size=16, color=(65, 105, 225), center=True)


class Waiter:
    """服务员类 - 卡通风格"""
    
    def __init__(self, waiter_id, level=1):
        self.id = waiter_id
        self.level = level
        self.state = WAITER_STATE_IDLE
        self.current_task = None
        self.task_type = None
        self.x = KITCHEN_SETTINGS['position'][0] - 100
        self.y = KITCHEN_SETTINGS['position'][1]
        self.speed = 3
        
        # 动画帧计数器
        self.anim_frame = 0
        self.anim_timer = 0
        
    def update(self, dt):
        """更新服务员状态"""
        # 动画帧更新
        self.anim_timer += dt
        if self.anim_timer > 0.1:
            self.anim_frame = (self.anim_frame + 1) % 4
            self.anim_timer = 0
        
        if self.state == WAITER_STATE_SERVING:
            # 移动到目标位置
            if self.current_task:
                # 确定目标位置
                if self.task_type == WAITER_STATE_SERVING:
                    # 送食物到顾客
                    from game_logic import Order
                    if isinstance(self.current_task, Order):
                        target_x = self.current_task.customer.x
                        target_y = self.current_task.customer.y
                    else:
                        target_x = self.x
                        target_y = self.y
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
        from game_logic import Order
        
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
        """绘制服务员 - 卡通风格"""
        # 确定心情
        mood = 'happy' if self.state == WAITER_STATE_IDLE else 'neutral'
        
        # 绘制卡通角色
        draw_cartoon_character(
            screen, int(self.x), int(self.y),
            character_type='waiter',
            gender='female' if self.id % 2 == 0 else 'male',
            mood=mood
        )
        
        # 状态指示
        if self.state == WAITER_STATE_SERVING:
            if self.task_type == WAITER_STATE_TAKING_ORDER:
                status_text = "点餐中"
                status_color = (255, 140, 0)
            elif self.task_type == WAITER_STATE_SERVING:
                status_text = "送餐中"
                status_color = (50, 205, 50)
            elif self.task_type == WAITER_STATE_COLLECTING_PAYMENT:
                status_text = "收款中"
                status_color = (65, 105, 225)
            else:
                status_text = "服务中"
                status_color = (255, 215, 0)
            
            draw_text(screen, status_text, self.x, self.y + 35, size=16, color=status_color, center=True)
        else:
            draw_text(screen, "空闲", self.x, self.y + 35, size=16, color=(50, 205, 50), center=True)
        
        # 显示等级
        draw_text(screen, f"Lv.{self.level}", self.x, self.y - 50, size=14, color=(65, 105, 225), center=True)
