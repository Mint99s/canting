# -*- coding: utf-8 -*-
"""游戏逻辑模块 - 卡通风格"""

import pygame
import random
import sys
import os
from config import *
from entities import Customer, Table, Chef, Waiter
from utils import (
    get_chinese_font, draw_text, draw_rounded_rect,
    draw_cartoon_character, draw_cartoon_table, 
    draw_cartoon_stove, draw_cartoon_button
)


class Order:
    """订单类"""
    
    def __init__(self, customer, menu_item):
        self.customer = customer
        self.menu_item = menu_item
        self.state = ORDER_STATE_WAITING
        self.order_time = pygame.time.get_ticks()
        self.complete_time = None
        
    def get_cooking_time(self):
        """获取烹饪时间"""
        return self.menu_item['cook_time']


class Game:
    """游戏主类 - 卡通风格"""
    
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.state = STATE_MENU
        
        # 游戏数据
        self.gold = DIFFICULTY_SETTINGS['initial_gold']
        self.satisfaction = SATISFACTION_SETTINGS['initial']
        self.day = 1
        self.menu_level = 1
        
        # 每日数据
        self.daily_customers = 0
        self.daily_revenue = 0
        self.daily_served = 0
        
        # 游戏对象
        self.customers = []
        self.tables = []
        self.chefs = []
        self.waiters = []
        self.kitchen_queue = []
        self.ready_orders = []
        
        # 初始化游戏对象
        self._init_game_objects()
        
        # 按钮
        self.buttons = {}
        self._create_buttons()
        
    def _init_game_objects(self):
        """初始化游戏对象"""
        # 创建桌子
        for i, pos in enumerate(TABLE_SETTINGS['positions']):
            table = Table(pos[0], pos[1], i + 1)
            self.tables.append(table)
        
        # 创建厨师
        for i in range(2):
            chef = Chef(i + 1, level=1)
            self.chefs.append(chef)
        
        # 创建服务员
        for i in range(2):
            waiter = Waiter(i + 1, level=1)
            self.waiters.append(waiter)
    
    def _create_buttons(self):
        """创建按钮"""
        # 菜单按钮
        self.buttons['menu_start'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 - 50,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "开始游戏", self._start_game, color=(50, 205, 50)
        )
        
        self.buttons['menu_quit'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 30,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "退出游戏", self._quit_game, color=(255, 99, 71)
        )
        
        # 游戏中按钮
        self.buttons['game_pause'] = Button(
            SCREEN_WIDTH - 170, 10,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "暂停", self._toggle_pause, color=(255, 215, 0)
        )
        
        self.buttons['upgrade_chef'] = Button(
            10, 120,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "升级厨师", self._upgrade_chef, color=(255, 165, 0)
        )
        
        self.buttons['upgrade_waiter'] = Button(
            10, 180,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "升级服务员", self._upgrade_waiter, color=(255, 165, 0)
        )
        
        self.buttons['unlock_menu'] = Button(
            10, 240,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "解锁菜单", self._unlock_menu, color=(255, 192, 203)
        )
        
        # 暂停菜单按钮
        self.buttons['pause_continue'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 - 50,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "继续游戏", self._toggle_pause, color=(50, 205, 50)
        )
        
        self.buttons['pause_quit'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 30,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "返回菜单", self._return_to_menu, color=(255, 99, 71)
        )
        
        # 每日结算按钮
        self.buttons['settlement_next'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 100,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "下一天", self._next_day, color=(50, 205, 50)
        )
        
        # 游戏结束按钮
        self.buttons['gameover_restart'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 30,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "重新开始", self._restart_game, color=(50, 205, 50)
        )
        
        self.buttons['gameover_quit'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 110,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "退出游戏", self._quit_game, color=(255, 99, 71)
        )
        
    def _start_game(self):
        """开始游戏"""
        self.state = STATE_PLAYING
        self._reset_day()
        
    def _quit_game(self):
        """退出游戏"""
        pygame.quit()
        sys.exit()
        
    def _toggle_pause(self):
        """切换暂停状态"""
        if self.state == STATE_PLAYING:
            self.state = STATE_PAUSED
        elif self.state == STATE_PAUSED:
            self.state = STATE_PLAYING
            
    def _return_to_menu(self):
        """返回菜单"""
        self.state = STATE_MENU
        
    def _reset_day(self):
        """重置每日数据"""
        self.daily_customers = 0
        self.daily_revenue = 0
        self.daily_served = 0
        self.customers = []
        self.kitchen_queue = []
        self.ready_orders = []
        
        # 重置桌子
        for table in self.tables:
            table.customers = []
            table.is_available = True
            table.orders = []
        
    def _next_day(self):
        """进入下一天"""
        self.day += 1
        
        # 检查胜利条件
        if self.gold >= DIFFICULTY_SETTINGS['target_gold']:
            self.state = STATE_VICTORY
            return
            
        # 检查失败条件
        if self.gold < DIFFICULTY_SETTINGS['fail_gold'] or self.day > DIFFICULTY_SETTINGS['max_days']:
            self.state = STATE_GAME_OVER
            return
            
        # 扣除每日支出
        self.gold -= DIFFICULTY_SETTINGS['daily_expenses']
        
        # 扣除员工工资
        total_wages = 0
        for chef in self.chefs:
            total_wages += STAFF_TYPES['chef']['base_wage'] * chef.level
        for waiter in self.waiters:
            total_wages += STAFF_TYPES['waiter']['base_wage'] * waiter.level
        self.gold -= total_wages
        
        # 重置每日数据
        self._reset_day()
        self.state = STATE_PLAYING
        
    def _restart_game(self):
        """重新开始游戏"""
        self.__init__(self.screen)
        
    def _upgrade_chef(self):
        """升级厨师"""
        if not self.chefs:
            return
            
        # 找到可以升级的厨师
        for chef in self.chefs:
            if chef.level < STAFF_TYPES['chef']['max_level']:
                cost = STAFF_TYPES['chef']['level_up_cost'][chef.level - 1]
                if self.gold >= cost:
                    self.gold -= cost
                    chef.level_up()
                    return
                    
    def _upgrade_waiter(self):
        """升级服务员"""
        if not self.waiters:
            return
            
        # 找到可以升级的服务员
        for waiter in self.waiters:
            if waiter.level < STAFF_TYPES['waiter']['max_level']:
                cost = STAFF_TYPES['waiter']['level_up_cost'][waiter.level - 1]
                if self.gold >= cost:
                    self.gold -= cost
                    waiter.level_up()
                    return
                    
    def _unlock_menu(self):
        """解锁菜单"""
        # 检查是否有更高等级的菜单可以解锁
        next_level = self.menu_level + 1
        has_next_menu = any(item['unlock_level'] == next_level for item in MENU_ITEMS)
        
        if has_next_menu:
            cost = 500 * next_level  # 解锁成本
            if self.gold >= cost:
                self.gold -= cost
                self.menu_level = next_level
                
    def _spawn_customer(self):
        """生成顾客"""
        if len(self.customers) < DIFFICULTY_SETTINGS['max_customers']:
            if random.random() < DIFFICULTY_SETTINGS['customer_spawn_rate']:
                customer = Customer(self)
                self.customers.append(customer)
                self.daily_customers += 1
                
    def _assign_tables(self):
        """分配桌子给等待的顾客"""
        for customer in self.customers:
            if customer.state == CUSTOMER_STATE_WAITING_FOR_TABLE:
                for table in self.tables:
                    if table.is_available:
                        customer.assign_table(table)
                        table.add_customer(customer)
                        break
                        
    def _handle_waiting_customers(self):
        """处理等待的顾客"""
        for customer in self.customers:
            if customer.state == CUSTOMER_STATE_WAITING_TO_ORDER:
                # 找空闲的服务员来点餐
                for waiter in self.waiters:
                    if waiter.state == WAITER_STATE_IDLE:
                        waiter.assign_task(customer, WAITER_STATE_TAKING_ORDER)
                        break
                        
    def _process_kitchen_queue(self):
        """处理厨房队列"""
        # 将队列中的订单分配给空闲的厨师
        for order in self.kitchen_queue[:]:
            for chef in self.chefs:
                if chef.state == CHEF_STATE_IDLE:
                    chef.start_cooking(order)
                    self.kitchen_queue.remove(order)
                    break
                    
    def _process_ready_orders(self):
        """处理已完成的订单"""
        # 收集已完成的订单
        for chef in self.chefs:
            if chef.current_order and chef.current_order.state == ORDER_STATE_READY:
                if chef.current_order not in self.ready_orders:
                    self.ready_orders.append(chef.current_order)
                    
        # 分配服务员送菜
        for order in self.ready_orders[:]:
            for waiter in self.waiters:
                if waiter.state == WAITER_STATE_IDLE:
                    waiter.assign_task(order, WAITER_STATE_SERVING)
                    self.ready_orders.remove(order)
                    break
                    
    def _remove_departed_customers(self):
        """移除离开的顾客"""
        self.customers = [customer for customer in self.customers 
                         if customer.state not in [CUSTOMER_STATE_LEAVING, CUSTOMER_STATE_ANGRY] 
                         or customer.x > -100]
        
        # 完全移除已离开屏幕的顾客
        self.customers = [customer for customer in self.customers 
                         if not (customer.state in [CUSTOMER_STATE_LEAVING, CUSTOMER_STATE_ANGRY] 
                                and customer.x <= -50)]
        
    def _check_daily_end(self):
        """检查每日是否结束"""
        pass
        
    def update(self, dt):
        """更新游戏状态"""
        if self.state == STATE_PLAYING:
            # 生成顾客
            self._spawn_customer()
            
            # 更新顾客
            for customer in self.customers:
                customer.update(dt)
                
            # 分配桌子
            self._assign_tables()
            
            # 处理等待的顾客
            self._handle_waiting_customers()
            
            # 更新厨师
            for chef in self.chefs:
                chef.update(dt)
                
            # 更新服务员
            for waiter in self.waiters:
                waiter.update(dt)
                
            # 处理厨房队列
            self._process_kitchen_queue()
            
            # 处理已完成的订单
            self._process_ready_orders()
            
            # 移除离开的顾客
            self._remove_departed_customers()
            
            # 限制满意度范围
            self.satisfaction = max(0, min(100, self.satisfaction))
            
    def handle_event(self, event):
        """处理事件"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            # 检查按钮点击
            for button in self.buttons.values():
                if button.is_clicked(event.pos):
                    button.action()
                    
    def draw(self):
        """绘制游戏"""
        # 背景 - 卡通风格
        self._draw_background()
        
        if self.state == STATE_MENU:
            self._draw_menu()
        elif self.state == STATE_PLAYING:
            self._draw_game()
        elif self.state == STATE_PAUSED:
            self._draw_game()
            self._draw_pause_overlay()
        elif self.state == STATE_DAILY_SETTLEMENT:
            self._draw_settlement()
        elif self.state == STATE_GAME_OVER:
            self._draw_game_over()
        elif self.state == STATE_VICTORY:
            self._draw_victory()
            
    def _draw_background(self):
        """绘制卡通风格背景"""
        # 暖色调背景
        self.screen.fill((255, 248, 220))
        
        # 绘制地板
        floor_y = SCREEN_HEIGHT * 2 // 5
        pygame.draw.rect(self.screen, (210, 180, 140), 
                        (0, floor_y, SCREEN_WIDTH, SCREEN_HEIGHT - floor_y))
        
        # 绘制地板纹理（圆形图案）
        for i in range(0, SCREEN_WIDTH, 80):
            for j in range(floor_y, SCREEN_HEIGHT, 80):
                offset_x = (j // 80) % 2 * 40
                pygame.draw.circle(self.screen, (190, 160, 120), 
                                  (i + offset_x, j + 40), 15)
        
        # 绘制墙壁
        wall_height = floor_y
        pygame.draw.rect(self.screen, (255, 250, 240), 
                        (0, 0, SCREEN_WIDTH, wall_height))
        
        # 绘制墙壁装饰线
        pygame.draw.rect(self.screen, (180, 140, 100), 
                        (0, wall_height - 20, SCREEN_WIDTH, 20))
        
        # 绘制窗户
        window_width = 120
        window_height = 90
        window_y = 50
        
        # 左窗户
        window1_x = 100
        self._draw_window(window1_x, window_y, window_width, window_height)
        
        # 右窗户
        window2_x = SCREEN_WIDTH - 100 - window_width
        self._draw_window(window2_x, window_y, window_width, window_height)
        
        # 绘制装饰画
        self._draw_painting(300, 60, 80, 60, (255, 182, 193))
        self._draw_painting(SCREEN_WIDTH - 400, 60, 80, 60, (173, 216, 230))
    
    def _draw_window(self, x, y, width, height):
        """绘制卡通风格窗户"""
        # 窗框
        pygame.draw.rect(self.screen, (139, 90, 43), 
                        (x - 5, y - 5, width + 10, height + 10), 5)
        
        # 窗户玻璃（天空色）
        pygame.draw.rect(self.screen, (135, 206, 250), 
                        (x, y, width, height))
        
        # 窗户分隔线
        pygame.draw.rect(self.screen, (139, 90, 43), 
                        (x + width//2 - 3, y, 6, height))
        pygame.draw.rect(self.screen, (139, 90, 43), 
                        (x, y + height//2 - 3, width, 6))
        
        # 云朵装饰
        self._draw_cloud(x + 20, y + 20, 20)
        self._draw_cloud(x + width - 30, y + 40, 15)
    
    def _draw_cloud(self, x, y, size):
        """绘制卡通云朵"""
        pygame.draw.circle(self.screen, (255, 255, 255), (x, y), size)
        pygame.draw.circle(self.screen, (255, 255, 255), (x + size, y), size * 0.8)
        pygame.draw.circle(self.screen, (255, 255, 255), (x - size//2, y + size//3), size * 0.6)
    
    def _draw_painting(self, x, y, width, height, color):
        """绘制卡通装饰画"""
        # 画框
        pygame.draw.rect(self.screen, (139, 90, 43), 
                        (x - 5, y - 5, width + 10, height + 10), 5)
        
        # 画布
        pygame.draw.rect(self.screen, color, (x, y, width, height))
        
        # 简单的图案（花朵）
        center_x = x + width // 2
        center_y = y + height // 2
        petal_color = (255, 255, 255)
        
        # 花瓣
        for i in range(8):
            import math
            angle = i * math.pi / 4
            px = center_x + int(math.cos(angle) * 15)
            py = center_y + int(math.sin(angle) * 15)
            pygame.draw.circle(self.screen, petal_color, (px, py), 8)
        
        # 花心
        pygame.draw.circle(self.screen, (255, 215, 0), (center_x, center_y), 10)
            
    def _draw_menu(self):
        """绘制菜单界面 - 卡通风格"""
        # 标题
        title_text = "餐厅经营模拟"
        draw_text(self.screen, title_text, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4, 
                  size=50, color=(139, 69, 19), center=True)
        
        # 副标题
        subtitle_text = "Restaurant Management Simulator"
        draw_text(self.screen, subtitle_text, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + 70, 
                  size=28, color=(100, 100, 100), center=True)
        
        # 装饰元素 - 卡通食物
        self._draw_cartoon_food(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 4 + 120, "dish")
        self._draw_cartoon_food(SCREEN_WIDTH // 2 + 100, SCREEN_HEIGHT // 4 + 120, "rice")
        
        # 按钮
        self.buttons['menu_start'].draw(self.screen)
        self.buttons['menu_quit'].draw(self.screen)
        
    def _draw_cartoon_food(self, x, y, food_type):
        """绘制卡通食物装饰"""
        if food_type == "dish":
            # 盘子
            pygame.draw.circle(self.screen, (255, 255, 255), (x, y), 30)
            pygame.draw.circle(self.screen, (200, 200, 200), (x, y), 30, 3)
            
            # 食物
            pygame.draw.ellipse(self.screen, (255, 165, 0), 
                               (x - 20, y - 15, 40, 30))
            pygame.draw.ellipse(self.screen, (255, 69, 0), 
                               (x - 10, y - 8, 8, 8))
            pygame.draw.ellipse(self.screen, (50, 205, 50), 
                               (x + 5, y - 5, 6, 6))
        else:
            # 碗
            pygame.draw.ellipse(self.screen, (255, 255, 255), 
                               (x - 25, y - 10, 50, 30))
            pygame.draw.ellipse(self.screen, (200, 200, 200), 
                               (x - 25, y - 10, 50, 30), 3)
            
            # 米饭
            for i in range(9):
                rx = x - 15 + (i % 3) * 12
                ry = y - 5 + (i // 3) * 8
                pygame.draw.circle(self.screen, (255, 255, 255), (rx, ry), 6)
                pygame.draw.circle(self.screen, (230, 230, 230), (rx, ry), 6, 1)
        
    def _draw_game(self):
        """绘制游戏界面 - 卡通风格"""
        # 绘制厨房区域背景
        kitchen_x, kitchen_y = KITCHEN_SETTINGS['position']
        draw_rounded_rect(self.screen, (180, 180, 180), 
                         (kitchen_x - 120, kitchen_y - 120, 240, 240), 20)
        draw_rounded_rect(self.screen, (150, 150, 150), 
                         (kitchen_x - 115, kitchen_y - 115, 230, 230), 18, 5)
        
        # 厨房标签
        draw_text(self.screen, "厨房", kitchen_x, kitchen_y - 105, 
                  size=22, color=(50, 50, 50), center=True)
        
        # 绘制厨师和炉灶
        for i, chef in enumerate(self.chefs):
            chef_x = kitchen_x - 50 + i * 100
            chef_y = kitchen_y
            chef.draw(self.screen, chef_x, chef_y)
            
        # 绘制桌子
        for table in self.tables:
            table.draw(self.screen)
            
        # 绘制顾客
        for customer in self.customers:
            customer.draw(self.screen)
            
        # 绘制服务员
        for waiter in self.waiters:
            waiter.draw(self.screen)
            
        # 绘制UI信息
        self._draw_ui()
        
        # 绘制按钮
        self.buttons['game_pause'].draw(self.screen)
        self.buttons['upgrade_chef'].draw(self.screen)
        self.buttons['upgrade_waiter'].draw(self.screen)
        self.buttons['unlock_menu'].draw(self.screen)
        
        # 显示升级/解锁费用
        self._draw_upgrade_costs()
        
    def _draw_ui(self):
        """绘制UI信息 - 卡通风格"""
        # UI背景面板
        panel_rect = (5, 5, 180, 110)
        draw_rounded_rect(self.screen, (255, 255, 255), panel_rect, 15)
        draw_rounded_rect(self.screen, (200, 200, 200), panel_rect, 15, 3)
        
        # 金币
        gold_text = f"金币: {int(self.gold)}"
        draw_text(self.screen, gold_text, 15, 15, size=22, color=(255, 165, 0))
        
        # 天数
        day_text = f"第 {self.day} 天"
        draw_text(self.screen, day_text, 15, 45, size=22, color=(65, 105, 225))
        
        # 满意度
        satisfaction_color = (50, 205, 50) if self.satisfaction > 60 else (255, 215, 0) if self.satisfaction > 30 else (255, 69, 0)
        satisfaction_text = f"满意度: {int(self.satisfaction)}%"
        draw_text(self.screen, satisfaction_text, 15, 75, size=20, color=satisfaction_color)
        
        # 菜单等级
        menu_text = f"菜单等级: {self.menu_level}"
        draw_text(self.screen, menu_text, 15, 100, size=18, color=(255, 105, 180))
        
        # 每日统计面板
        stats_rect = (SCREEN_WIDTH - 230, 5, 225, 70)
        draw_rounded_rect(self.screen, (255, 255, 255), stats_rect, 15)
        draw_rounded_rect(self.screen, (200, 200, 200), stats_rect, 15, 3)
        
        daily_text = f"今日顾客: {self.daily_customers}"
        draw_text(self.screen, daily_text, SCREEN_WIDTH - 220, 15, size=18, color=(139, 69, 19))
        
        revenue_text = f"收入: {int(self.daily_revenue)} 金币"
        draw_text(self.screen, revenue_text, SCREEN_WIDTH - 220, 45, size=18, color=(139, 69, 19))
        
    def _draw_upgrade_costs(self):
        """绘制升级费用 - 卡通风格"""
        y_offset = 295
        
        # 升级费用面板
        cost_rect = (5, y_offset - 5, 180, 80)
        draw_rounded_rect(self.screen, (255, 255, 255), cost_rect, 10)
        draw_rounded_rect(self.screen, (200, 200, 200), cost_rect, 10, 2)
        
        # 厨师升级费用
        for chef in self.chefs:
            if chef.level < STAFF_TYPES['chef']['max_level']:
                cost = STAFF_TYPES['chef']['level_up_cost'][chef.level - 1]
                text = f"厨师Lv.{chef.level}→{chef.level+1}: {cost}金"
                draw_text(self.screen, text, 12, y_offset, size=16, color=(100, 100, 100))
                y_offset += 22
                break
                
        # 服务员升级费用
        for waiter in self.waiters:
            if waiter.level < STAFF_TYPES['waiter']['max_level']:
                cost = STAFF_TYPES['waiter']['level_up_cost'][waiter.level - 1]
                text = f"服务员Lv.{waiter.level}→{waiter.level+1}: {cost}金"
                draw_text(self.screen, text, 12, y_offset, size=16, color=(100, 100, 100))
                y_offset += 22
                break
                
        # 菜单解锁费用
        next_level = self.menu_level + 1
        has_next_menu = any(item['unlock_level'] == next_level for item in MENU_ITEMS)
        if has_next_menu:
            cost = 500 * next_level
            text = f"解锁菜单等级{next_level}: {cost}金"
            draw_text(self.screen, text, 12, y_offset, size=16, color=(100, 100, 100))
            
    def _draw_pause_overlay(self):
        """绘制暂停覆盖层 - 卡通风格"""
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((50, 50, 50))
        self.screen.blit(overlay, (0, 0))
        
        # 暂停面板
        panel_rect = (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 3 - 50, 300, 250)
        draw_rounded_rect(self.screen, (255, 255, 255), panel_rect, 20)
        draw_rounded_rect(self.screen, (100, 100, 100), panel_rect, 20, 5)
        
        # 暂停文本
        pause_text = "游戏暂停"
        draw_text(self.screen, pause_text, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + 20, 
                  size=40, color=(50, 50, 50), center=True)
        
        # 装饰线
        pygame.draw.line(self.screen, (200, 200, 200), 
                        (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 3 + 60),
                        (SCREEN_WIDTH // 2 + 100, SCREEN_HEIGHT // 3 + 60), 3)
        
        # 按钮
        self.buttons['pause_continue'].draw(self.screen)
        self.buttons['pause_quit'].draw(self.screen)
        
    def _draw_settlement(self):
        """绘制每日结算界面 - 卡通风格"""
        # 背景
        self.screen.fill((255, 248, 220))
        
        # 结算面板
        panel_rect = (SCREEN_WIDTH // 2 - 250, 80, 500, 450)
        draw_rounded_rect(self.screen, (255, 255, 255), panel_rect, 25)
        draw_rounded_rect(self.screen, (180, 140, 100), panel_rect, 25, 6)
        
        # 标题
        title_text = f"第 {self.day} 天结算"
        draw_text(self.screen, title_text, SCREEN_WIDTH // 2, 120, 
                  size=40, color=(139, 69, 19), center=True)
        
        # 装饰线
        pygame.draw.line(self.screen, (200, 160, 120), 
                        (SCREEN_WIDTH // 2 - 180, 170),
                        (SCREEN_WIDTH // 2 + 180, 170), 4)
        
        # 统计信息
        stats = [
            (f"接待顾客数: {self.daily_customers}", (65, 105, 225)),
            (f"今日收入: {int(self.daily_revenue)} 金币", (255, 165, 0)),
            (f"当前满意度: {int(self.satisfaction)}%", (50, 205, 50) if self.satisfaction > 60 else (255, 215, 0)),
            (f"当前金币: {int(self.gold)}", (255, 69, 0) if self.gold < 0 else (50, 205, 50)),
            "",
            (f"明日支出: {DIFFICULTY_SETTINGS['daily_expenses']} 金币", (150, 150, 150)),
            ("员工工资将在明天扣除", (150, 150, 150)),
        ]
        
        y_offset = 200
        for stat, color in stats:
            if stat:
                draw_text(self.screen, stat, SCREEN_WIDTH // 2, y_offset, 
                          size=24, color=color, center=True)
            y_offset += 45
        
        # 按钮
        self.buttons['settlement_next'].draw(self.screen)
        
    def _draw_game_over(self):
        """绘制游戏结束界面 - 卡通风格"""
        # 背景
        self.screen.fill((80, 80, 80))
        
        # 游戏结束面板
        panel_rect = (SCREEN_WIDTH // 2 - 280, 120, 560, 380)
        draw_rounded_rect(self.screen, (255, 100, 100), panel_rect, 25)
        draw_rounded_rect(self.screen, (200, 50, 50), panel_rect, 25, 8)
        
        # 标题
        title_text = "游戏结束"
        draw_text(self.screen, title_text, SCREEN_WIDTH // 2, 180, 
                  size=50, color=(255, 255, 255), center=True)
        
        # 装饰图标（哭脸）
        self._draw_sad_face(SCREEN_WIDTH // 2, 250, 40)
        
        # 原因
        if self.day > DIFFICULTY_SETTINGS['max_days']:
            reason = f"你经营了 {self.day} 天，未能达到目标金币 {DIFFICULTY_SETTINGS['target_gold']}"
        else:
            reason = "你的金币不足，无法继续经营"
        
        draw_text(self.screen, reason, SCREEN_WIDTH // 2, 320, 
                  size=22, color=(255, 255, 255), center=True)
        
        # 最终数据
        final_text = f"最终金币: {int(self.gold)} | 经营天数: {self.day}"
        draw_text(self.screen, final_text, SCREEN_WIDTH // 2, 360, 
                  size=24, color=(255, 215, 0), center=True)
        
        # 按钮
        self.buttons['gameover_restart'].draw(self.screen)
        self.buttons['gameover_quit'].draw(self.screen)
        
    def _draw_sad_face(self, x, y, size):
        """绘制卡通哭脸"""
        # 脸
        pygame.draw.circle(self.screen, (255, 215, 0), (x, y), size)
        pygame.draw.circle(self.screen, (0, 0, 0), (x, y), size, 3)
        
        # 眼睛（眼泪）
        pygame.draw.ellipse(self.screen, (135, 206, 250), 
                           (x - size//2 - 5, y - 5, 10, 15))
        pygame.draw.ellipse(self.screen, (135, 206, 250), 
                           (x + size//2 - 5, y - 5, 10, 15))
        
        # 嘴巴（倒过来的微笑）
        pygame.draw.arc(self.screen, (0, 0, 0), 
                       (x - size//3, y + 5, x + size//3, y + size//2),
                       3.14, 6.28, 3)
        
    def _draw_victory(self):
        """绘制胜利界面 - 卡通风格"""
        # 背景 - 渐变效果
        for i in range(SCREEN_HEIGHT):
            color = (100 + i // 4, 200, 100 + i // 4)
            pygame.draw.line(self.screen, color, (0, i), (SCREEN_WIDTH, i))
        
        # 胜利面板
        panel_rect = (SCREEN_WIDTH // 2 - 300, 100, 600, 420)
        draw_rounded_rect(self.screen, (255, 215, 0), panel_rect, 25)
        draw_rounded_rect(self.screen, (255, 140, 0), panel_rect, 25, 8)
        
        # 标题
        title_text = "恭喜！你成功了！"
        draw_text(self.screen, title_text, SCREEN_WIDTH // 2, 160, 
                  size=50, color=(255, 69, 0), center=True)
        
        # 星星装饰
        self._draw_star(SCREEN_WIDTH // 2 - 150, 180, 30, (255, 255, 255))
        self._draw_star(SCREEN_WIDTH // 2 + 150, 180, 30, (255, 255, 255))
        
        # 笑脸装饰
        self._draw_happy_face(SCREEN_WIDTH // 2, 250, 45)
        
        # 成就描述
        achievement = f"你在 {self.day} 天内达成了目标金币 {DIFFICULTY_SETTINGS['target_gold']}!"
        draw_text(self.screen, achievement, SCREEN_WIDTH // 2, 340, 
                  size=24, color=(50, 50, 50), center=True)
        
        # 最终数据
        final_text = f"最终金币: {int(self.gold)} | 满意度: {int(self.satisfaction)}%"
        draw_text(self.screen, final_text, SCREEN_WIDTH // 2, 390, 
                  size=26, color=(255, 255, 255), center=True)
        
        # 按钮
        self.buttons['gameover_restart'].draw(self.screen)
        self.buttons['gameover_quit'].draw(self.screen)
        
    def _draw_star(self, x, y, size, color):
        """绘制卡通星星"""
        points = []
        for i in range(10):
            import math
            angle = i * math.pi / 5 - math.pi / 2
            r = size if i % 2 == 0 else size // 2
            px = x + int(math.cos(angle) * r)
            py = y + int(math.sin(angle) * r)
            points.append((px, py))
        
        pygame.draw.polygon(self.screen, color, points)
        pygame.draw.polygon(self.screen, (200, 200, 0), points, 3)
        
    def _draw_happy_face(self, x, y, size):
        """绘制卡通笑脸"""
        # 脸
        pygame.draw.circle(self.screen, (255, 215, 0), (x, y), size)
        pygame.draw.circle(self.screen, (0, 0, 0), (x, y), size, 3)
        
        # 眼睛
        pygame.draw.ellipse(self.screen, (255, 255, 255), 
                           (x - size//3, y - size//4, 12, 15))
        pygame.draw.ellipse(self.screen, (255, 255, 255), 
                           (x + size//3 - 12, y - size//4, 12, 15))
        pygame.draw.circle(self.screen, (0, 0, 0), (x - size//3 + 6, y - size//4 + 5), 4)
        pygame.draw.circle(self.screen, (0, 0, 0), (x + size//3 - 6, y - size//4 + 5), 4)
        
        # 嘴巴（微笑）
        pygame.draw.arc(self.screen, (0, 0, 0), 
                       (x - size//2, y, x + size//2, y + size//2),
                       0, 3.14, 4)
        
    def end_day(self):
        """结束当天，进入结算"""
        self.state = STATE_DAILY_SETTLEMENT


class Button:
    """按钮类 - 卡通风格"""
    
    def __init__(self, x, y, width, height, text, action, color=(100, 149, 237)):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.action = action
        self.color = color
        self.is_hovered = False
        
    def draw(self, screen):
        """绘制按钮 - 卡通风格"""
        # 检查鼠标是否悬停
        mouse_pos = pygame.mouse.get_pos()
        self.is_hovered = (self.x <= mouse_pos[0] <= self.x + self.width and
                           self.y <= mouse_pos[1] <= self.y + self.height)
        
        # 悬停效果
        if self.is_hovered:
            # 放大一点
            scale = 1.05
            new_width = int(self.width * scale)
            new_height = int(self.height * scale)
            new_x = self.x - (new_width - self.width) // 2
            new_y = self.y - (new_height - self.height) // 2
            # 颜色变亮
            hover_color = tuple(min(255, c + 40) for c in self.color)
        else:
            new_x, new_y, new_width, new_height = self.x, self.y, self.width, self.height
            hover_color = self.color
        
        # 绘制按钮主体（圆角矩形）
        draw_rounded_rect(screen, hover_color, (new_x, new_y, new_width, new_height), 15)
        
        # 绘制边框
        draw_rounded_rect(screen, (50, 50, 50), (new_x, new_y, new_width, new_height), 15, 4)
        
        # 按钮高光
        highlight_rect = (new_x + 8, new_y + 6, new_width - 16, 12)
        draw_rounded_rect(screen, (255, 255, 255), highlight_rect, 6)
        
        # 绘制文本（使用中文支持）
        center_x = new_x + new_width // 2
        center_y = new_y + new_height // 2
        draw_text(screen, self.text, center_x, center_y, size=22, color=(255, 255, 255), center=True)
        
    def is_clicked(self, mouse_pos):
        """检查是否被点击"""
        return (self.x <= mouse_pos[0] <= self.x + self.width and
                self.y <= mouse_pos[1] <= self.y + self.height)
