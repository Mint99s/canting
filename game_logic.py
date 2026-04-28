# -*- coding: utf-8 -*-
"""游戏逻辑模块"""

import pygame
import random
import sys
import os
from config import *
from entities import Customer, Table, Chef, Waiter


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


# 预加载UI素材
_background_image = load_asset(ASSET_PATHS['ui']['background'])
_button_images = {}
for key, path in ASSET_PATHS['ui'].items():
    if key.startswith('button_'):
        _button_images[key] = load_asset(path)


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
    """游戏主类"""
    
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
        
        # 字体
        self.font_small = pygame.font.Font(None, FONT_SMALL)
        self.font_medium = pygame.font.Font(None, FONT_MEDIUM)
        self.font_large = pygame.font.Font(None, FONT_LARGE)
        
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
            "开始游戏", self._start_game, color=GREEN,
            image_key='button_start'
        )
        
        self.buttons['menu_quit'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 30,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "退出游戏", self._quit_game, color=RED,
            image_key='button_quit'
        )
        
        # 游戏中按钮
        self.buttons['game_pause'] = Button(
            SCREEN_WIDTH - 170, 10,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "暂停", self._toggle_pause, color=YELLOW,
            image_key='button_pause'
        )
        
        self.buttons['upgrade_chef'] = Button(
            10, 120,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "升级厨师", self._upgrade_chef, color=ORANGE,
            image_key='button_upgrade'
        )
        
        self.buttons['upgrade_waiter'] = Button(
            10, 180,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "升级服务员", self._upgrade_waiter, color=ORANGE,
            image_key='button_upgrade'
        )
        
        self.buttons['unlock_menu'] = Button(
            10, 240,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "解锁菜单", self._unlock_menu, color=PINK,
            image_key='button_unlock'
        )
        
        # 暂停菜单按钮
        self.buttons['pause_continue'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 - 50,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "继续游戏", self._toggle_pause, color=GREEN,
            image_key='button_continue'
        )
        
        self.buttons['pause_quit'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 30,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "返回菜单", self._return_to_menu, color=RED,
            image_key='button_quit'
        )
        
        # 每日结算按钮
        self.buttons['settlement_next'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 100,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "下一天", self._next_day, color=GREEN,
            image_key='button_next_day'
        )
        
        # 游戏结束按钮
        self.buttons['gameover_restart'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 30,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "重新开始", self._restart_game, color=GREEN,
            image_key='button_start'
        )
        
        self.buttons['gameover_quit'] = Button(
            SCREEN_WIDTH // 2 - BUTTON_WIDTH // 2,
            SCREEN_HEIGHT // 2 + 110,
            BUTTON_WIDTH, BUTTON_HEIGHT,
            "退出游戏", self._quit_game, color=RED,
            image_key='button_quit'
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
        # 简单的结束条件：可以设置为一定时间后，或者手动结束
        # 这里使用简化的逻辑：当没有顾客且当天有接待过顾客时，可以结束当天
        # 实际游戏中可能需要更复杂的逻辑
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
        # 优先使用背景PNG素材
        if _background_image:
            # 调整背景图片大小以适应屏幕
            scaled_background = pygame.transform.scale(_background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
            self.screen.blit(scaled_background, (0, 0))
        else:
            # 备用：使用纯色背景
            self.screen.fill(LIGHT_BROWN)
        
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
            
    def _draw_menu(self):
        """绘制菜单界面"""
        # 标题
        title = self.font_large.render("餐厅经营模拟", True, BROWN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
        self.screen.blit(title, title_rect)
        
        # 副标题
        subtitle = self.font_medium.render("Restaurant Management Simulator", True, DARK_GRAY)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + 60))
        self.screen.blit(subtitle, subtitle_rect)
        
        # 按钮
        self.buttons['menu_start'].draw(self.screen)
        self.buttons['menu_quit'].draw(self.screen)
        
    def _draw_game(self):
        """绘制游戏界面"""
        # 绘制厨房区域
        kitchen_x, kitchen_y = KITCHEN_SETTINGS['position']
        pygame.draw.rect(self.screen, GRAY, (kitchen_x - 100, kitchen_y - 100, 200, 200))
        pygame.draw.rect(self.screen, DARK_GRAY, (kitchen_x - 95, kitchen_y - 95, 190, 190), 5)
        
        # 厨房标签
        kitchen_text = self.font_small.render("厨房", True, WHITE)
        self.screen.blit(kitchen_text, (kitchen_x - 25, kitchen_y - 90))
        
        # 绘制厨师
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
        """绘制UI信息"""
        # 金币
        gold_text = self.font_medium.render(f"金币: {int(self.gold)}", True, YELLOW)
        self.screen.blit(gold_text, (10, 10))
        
        # 天数
        day_text = self.font_medium.render(f"第 {self.day} 天", True, BLUE)
        self.screen.blit(day_text, (10, 40))
        
        # 满意度
        satisfaction_text = self.font_medium.render(f"满意度: {int(self.satisfaction)}%", True, 
                                                    GREEN if self.satisfaction > 60 else 
                                                    YELLOW if self.satisfaction > 30 else RED)
        self.screen.blit(satisfaction_text, (10, 70))
        
        # 菜单等级
        menu_text = self.font_small.render(f"菜单等级: {self.menu_level}", True, PINK)
        self.screen.blit(menu_text, (10, 100))
        
        # 每日统计
        daily_text = self.font_small.render(f"今日顾客: {self.daily_customers} | 收入: {int(self.daily_revenue)}", True, BROWN)
        self.screen.blit(daily_text, (SCREEN_WIDTH - 300, 70))
        
    def _draw_upgrade_costs(self):
        """绘制升级费用"""
        y_offset = 290
        
        # 厨师升级费用
        for chef in self.chefs:
            if chef.level < STAFF_TYPES['chef']['max_level']:
                cost = STAFF_TYPES['chef']['level_up_cost'][chef.level - 1]
                text = self.font_small.render(f"厨师Lv.{chef.level}→{chef.level+1}: {cost}金", True, DARK_GRAY)
                self.screen.blit(text, (10, y_offset))
                y_offset += 25
                break
                
        # 服务员升级费用
        for waiter in self.waiters:
            if waiter.level < STAFF_TYPES['waiter']['max_level']:
                cost = STAFF_TYPES['waiter']['level_up_cost'][waiter.level - 1]
                text = self.font_small.render(f"服务员Lv.{waiter.level}→{waiter.level+1}: {cost}金", True, DARK_GRAY)
                self.screen.blit(text, (10, y_offset))
                y_offset += 25
                break
                
        # 菜单解锁费用
        next_level = self.menu_level + 1
        has_next_menu = any(item['unlock_level'] == next_level for item in MENU_ITEMS)
        if has_next_menu:
            cost = 500 * next_level
            text = self.font_small.render(f"解锁菜单等级{next_level}: {cost}金", True, DARK_GRAY)
            self.screen.blit(text, (10, y_offset))
            
    def _draw_pause_overlay(self):
        """绘制暂停覆盖层"""
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # 暂停文本
        pause_text = self.font_large.render("游戏暂停", True, WHITE)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(pause_text, pause_rect)
        
        # 按钮
        self.buttons['pause_continue'].draw(self.screen)
        self.buttons['pause_quit'].draw(self.screen)
        
    def _draw_settlement(self):
        """绘制每日结算界面"""
        # 背景
        self.screen.fill(LIGHT_BROWN)
        
        # 标题
        title = self.font_large.render(f"第 {self.day} 天结算", True, BROWN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        # 统计信息
        stats = [
            f"接待顾客数: {self.daily_customers}",
            f"今日收入: {int(self.daily_revenue)} 金币",
            f"当前满意度: {int(self.satisfaction)}%",
            f"当前金币: {int(self.gold)}",
            "",
            f"每日支出: {DIFFICULTY_SETTINGS['daily_expenses']} 金币",
            "员工工资将在明天扣除",
        ]
        
        y_offset = 180
        for stat in stats:
            text = self.font_medium.render(stat, True, DARK_GRAY)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 50
            
        # 按钮
        self.buttons['settlement_next'].draw(self.screen)
        
    def _draw_game_over(self):
        """绘制游戏结束界面"""
        # 背景
        self.screen.fill(DARK_GRAY)
        
        # 标题
        title = self.font_large.render("游戏结束", True, RED)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title, title_rect)
        
        # 原因
        if self.day > DIFFICULTY_SETTINGS['max_days']:
            reason = f"你经营了 {self.day} 天，未能达到目标金币 {DIFFICULTY_SETTINGS['target_gold']}"
        else:
            reason = f"你的金币不足，无法继续经营"
        reason_text = self.font_medium.render(reason, True, WHITE)
        reason_rect = reason_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(reason_text, reason_rect)
        
        # 最终数据
        final_text = self.font_medium.render(f"最终金币: {int(self.gold)} | 经营天数: {self.day}", True, YELLOW)
        final_rect = final_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(final_text, final_rect)
        
        # 按钮
        self.buttons['gameover_restart'].draw(self.screen)
        self.buttons['gameover_quit'].draw(self.screen)
        
    def _draw_victory(self):
        """绘制胜利界面"""
        # 背景
        self.screen.fill(GREEN)
        
        # 标题
        title = self.font_large.render("恭喜！你成功了！", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(title, title_rect)
        
        # 成就描述
        achievement = f"你在 {self.day} 天内达成了目标金币 {DIFFICULTY_SETTINGS['target_gold']}!"
        achievement_text = self.font_medium.render(achievement, True, YELLOW)
        achievement_rect = achievement_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(achievement_text, achievement_rect)
        
        # 最终数据
        final_text = self.font_medium.render(f"最终金币: {int(self.gold)} | 满意度: {int(self.satisfaction)}%", True, WHITE)
        final_rect = final_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(final_text, final_rect)
        
        # 按钮
        self.buttons['gameover_restart'].draw(self.screen)
        self.buttons['gameover_quit'].draw(self.screen)
        
    def end_day(self):
        """结束当天，进入结算"""
        self.state = STATE_DAILY_SETTLEMENT


class Button:
    """按钮类"""
    
    def __init__(self, x, y, width, height, text, action, color=BLUE, hover_color=LIGHT_GRAY, image_key=None):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.action = action
        self.color = color
        self.hover_color = hover_color
        self.font = pygame.font.Font(None, FONT_MEDIUM)
        self.is_hovered = False
        self.image_key = image_key
        self.image = None
        
        # 尝试加载PNG素材
        if image_key and image_key in _button_images:
            self.image = _button_images[image_key]
            if self.image:
                # 调整图片大小
                self.image = pygame.transform.scale(self.image, (width, height))
        
    def draw(self, screen):
        """绘制按钮"""
        # 检查鼠标是否悬停
        mouse_pos = pygame.mouse.get_pos()
        self.is_hovered = (self.x <= mouse_pos[0] <= self.x + self.width and
                           self.y <= mouse_pos[1] <= self.y + self.height)
        
        # 优先使用PNG素材
        if self.image:
            # 绘制PNG图片
            if self.is_hovered:
                # 悬停时稍微放大
                hover_image = pygame.transform.scale(self.image, 
                                                     (int(self.width * 1.05), int(self.height * 1.05)))
                hover_rect = hover_image.get_rect(center=(self.x + self.width // 2, 
                                                          self.y + self.height // 2))
                screen.blit(hover_image, hover_rect)
            else:
                screen.blit(self.image, (self.x, self.y))
        else:
            # 备用：使用原有的绘制方法
            # 绘制按钮背景
            color = self.hover_color if self.is_hovered else self.color
            pygame.draw.rect(screen, color, (self.x, self.y, self.width, self.height), border_radius=BUTTON_RADIUS)
            
            # 绘制边框
            pygame.draw.rect(screen, DARK_GRAY, (self.x, self.y, self.width, self.height), 3, border_radius=BUTTON_RADIUS)
            
            # 绘制文本
            text_surface = self.font.render(self.text, True, WHITE)
            text_rect = text_surface.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
            screen.blit(text_surface, text_rect)
        
    def is_clicked(self, mouse_pos):
        """检查是否被点击"""
        return (self.x <= mouse_pos[0] <= self.x + self.width and
                self.y <= mouse_pos[1] <= self.y + self.height)
