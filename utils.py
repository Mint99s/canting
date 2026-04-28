# -*- coding: utf-8 -*-
"""工具函数模块"""

import pygame
import os

# 全局字体缓存
_font_cache = {}

def get_chinese_font(size=24):
    """获取支持中文的字体"""
    global _font_cache
    
    cache_key = f'chinese_{size}'
    if cache_key in _font_cache:
        return _font_cache[cache_key]
    
    # 尝试加载Windows系统中文字体
    font_paths = [
        "C:/Windows/Fonts/simhei.ttf",      # 黑体
        "C:/Windows/Fonts/simsun.ttc",      # 宋体
        "C:/Windows/Fonts/msyh.ttc",        # 微软雅黑
        "C:/Windows/Fonts/simkai.ttf",      # 楷体
        "C:/Windows/Fonts/STSONG.TTF",      # 华文宋体
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                font = pygame.font.Font(font_path, size)
                _font_cache[cache_key] = font
                return font
            except Exception as e:
                continue
    
    # 如果都失败，使用默认字体
    font = pygame.font.Font(None, size)
    _font_cache[cache_key] = font
    return font


def draw_text(screen, text, x, y, size=24, color=(0, 0, 0), center=False):
    """绘制中文文本（自动处理字体）"""
    font = get_chinese_font(size)
    text_surface = font.render(text, True, color)
    
    if center:
        text_rect = text_surface.get_rect(center=(x, y))
        screen.blit(text_surface, text_rect)
    else:
        screen.blit(text_surface, (x, y))


def draw_rounded_rect(screen, color, rect, radius=10, width=0):
    """绘制圆角矩形（卡通风格）"""
    x, y, w, h = rect
    
    # 绘制四个圆角
    pygame.draw.circle(screen, color, (x + radius, y + radius), radius, width)
    pygame.draw.circle(screen, color, (x + w - radius, y + radius), radius, width)
    pygame.draw.circle(screen, color, (x + radius, y + h - radius), radius, width)
    pygame.draw.circle(screen, color, (x + w - radius, y + h - radius), radius, width)
    
    # 绘制中间矩形
    pygame.draw.rect(screen, color, (x + radius, y, w - 2 * radius, h), width)
    pygame.draw.rect(screen, color, (x, y + radius, w, h - 2 * radius), width)


def draw_cartoon_character(screen, x, y, character_type='customer', gender='male', mood='happy'):
    """
    绘制卡通风格的角色
    
    参数:
        screen: Pygame屏幕对象
        x, y: 中心坐标
        character_type: 角色类型 ('customer', 'chef', 'waiter')
        gender: 性别 ('male', 'female')
        mood: 心情 ('happy', 'neutral', 'angry')
    """
    # 颜色定义
    skin_color = (255, 228, 196)
    hair_colors = {
        'male': [(50, 50, 50), (139, 69, 19)],
        'female': [(139, 69, 19), (255, 215, 0), (255, 64, 64)]
    }
    shirt_colors = {
        'customer': [(100, 149, 237), (255, 99, 71), (144, 238, 144), (255, 182, 193)],
        'chef': [(255, 255, 255)],
        'waiter': [(200, 200, 200), (240, 240, 240)]
    }
    
    import random
    hair_color = random.choice(hair_colors[gender])
    shirt_color = random.choice(shirt_colors[character_type])
    
    # 身体
    body_width = 40
    body_height = 50
    body_x = x - body_width // 2
    body_y = y
    
    # 绘制身体（椭圆形，卡通风格）
    pygame.draw.ellipse(screen, shirt_color, 
                       (body_x, body_y, body_width, body_height))
    pygame.draw.ellipse(screen, (50, 50, 50), 
                       (body_x, body_y, body_width, body_height), 2)
    
    # 头部
    head_radius = 22
    head_x = x
    head_y = y - 15
    
    # 绘制头部（圆形）
    pygame.draw.circle(screen, skin_color, (head_x, head_y), head_radius)
    pygame.draw.circle(screen, (50, 50, 50), (head_x, head_y), head_radius, 2)
    
    # 头发
    if gender == 'male':
        # 男性短发
        pygame.draw.arc(screen, hair_color, 
                       (head_x - head_radius - 3, head_y - head_radius - 5,
                        head_x + head_radius + 3, head_y + 8),
                       3.14, 6.28, 5)
    else:
        # 女性长发
        pygame.draw.arc(screen, hair_color, 
                       (head_x - head_radius - 8, head_y - head_radius - 8,
                        head_x + head_radius + 8, head_y + 12),
                       3.14, 6.28, 6)
        # 两侧头发
        pygame.draw.ellipse(screen, hair_color, 
                           (head_x - head_radius - 10, head_y - 5,
                            12, 30))
        pygame.draw.ellipse(screen, hair_color, 
                           (head_x + head_radius - 2, head_y - 5,
                            12, 30))
    
    # 眼睛
    eye_y = head_y - 3
    eye_size = 5
    
    # 左眼
    pygame.draw.circle(screen, (255, 255, 255), (head_x - 8, eye_y), eye_size)
    pygame.draw.circle(screen, (50, 50, 50), (head_x - 8, eye_y), 3)
    pygame.draw.circle(screen, (255, 255, 255), (head_x - 7, eye_y - 1), 1)
    
    # 右眼
    pygame.draw.circle(screen, (255, 255, 255), (head_x + 8, eye_y), eye_size)
    pygame.draw.circle(screen, (50, 50, 50), (head_x + 8, eye_y), 3)
    pygame.draw.circle(screen, (255, 255, 255), (head_x + 9, eye_y - 1), 1)
    
    # 嘴巴（根据心情）
    mouth_y = head_y + 8
    if mood == 'happy':
        # 微笑
        pygame.draw.arc(screen, (200, 100, 100), 
                       (head_x - 8, mouth_y - 5, head_x + 8, mouth_y + 8),
                       0, 3.14, 2)
    elif mood == 'angry':
        # 生气（倒过来的微笑）
        pygame.draw.arc(screen, (200, 50, 50), 
                       (head_x - 8, mouth_y - 2, head_x + 8, mouth_y + 8),
                       3.14, 6.28, 2)
        # 眉毛（向下倾斜）
        pygame.draw.line(screen, (50, 50, 50), 
                        (head_x - 15, head_y - 12), (head_x - 5, head_y - 8), 2)
        pygame.draw.line(screen, (50, 50, 50), 
                        (head_x + 15, head_y - 12), (head_x + 5, head_y - 8), 2)
    else:
        # 中性
        pygame.draw.line(screen, (200, 100, 100), 
                        (head_x - 6, mouth_y), (head_x + 6, mouth_y), 2)
    
    # 腮红（女性）
    if gender == 'female':
        pygame.draw.ellipse(screen, (255, 192, 203), 
                           (head_x - 18, head_y + 2, 8, 5))
        pygame.draw.ellipse(screen, (255, 192, 203), 
                           (head_x + 10, head_y + 2, 8, 5))
    
    # 厨师帽
    if character_type == 'chef':
        # 绘制厨师帽
        hat_points = [
            (head_x - 25, head_y - head_radius),
            (head_x, head_y - head_radius - 35),
            (head_x + 25, head_y - head_radius)
        ]
        pygame.draw.polygon(screen, (255, 255, 255), hat_points)
        pygame.draw.polygon(screen, (50, 50, 50), hat_points, 2)
    
    # 服务员托盘
    if character_type == 'waiter':
        # 绘制托盘
        tray_x = x - 25
        tray_y = y - 30
        pygame.draw.ellipse(screen, (139, 90, 43), 
                           (tray_x, tray_y, 50, 15))
        pygame.draw.ellipse(screen, (50, 50, 50), 
                           (tray_x, tray_y, 50, 15), 2)


def draw_cartoon_table(screen, x, y, is_available=True):
    """
    绘制卡通风格的餐桌
    
    参数:
        screen: Pygame屏幕对象
        x, y: 中心坐标
        is_available: 是否可用
    """
    # 颜色定义
    table_color = (139, 90, 43)
    table_light = (205, 175, 149)
    leg_color = (101, 67, 33)
    
    width = 100
    height = 80
    
    # 桌面（圆角矩形）
    table_x = x - width // 2
    table_y = y - height // 2
    
    # 绘制桌面
    draw_rounded_rect(screen, table_color, (table_x, table_y, width, height), 15)
    draw_rounded_rect(screen, (50, 50, 50), (table_x, table_y, width, height), 15, 3)
    
    # 桌面高光
    highlight_rect = (table_x + 10, table_y + 8, width - 20, 12)
    draw_rounded_rect(screen, table_light, highlight_rect, 5)
    
    # 桌腿
    leg_width = 14
    leg_height = 35
    
    # 前左腿
    leg1_x = table_x + 12
    leg1_y = table_y + height
    pygame.draw.rect(screen, leg_color, (leg1_x, leg1_y, leg_width, leg_height))
    pygame.draw.rect(screen, (50, 50, 50), (leg1_x, leg1_y, leg_width, leg_height), 2)
    
    # 前右腿
    leg2_x = table_x + width - 12 - leg_width
    leg2_y = table_y + height
    pygame.draw.rect(screen, leg_color, (leg2_x, leg2_y, leg_width, leg_height))
    pygame.draw.rect(screen, (50, 50, 50), (leg2_x, leg2_y, leg_width, leg_height), 2)
    
    # 状态指示
    if is_available:
        # 绿色圆圈表示可用
        pygame.draw.circle(screen, (50, 205, 50), (x, y), 15, 3)
        # 绘制对勾
        pygame.draw.line(screen, (50, 205, 50), 
                        (x - 8, y), (x - 2, y + 6), 3)
        pygame.draw.line(screen, (50, 205, 50), 
                        (x - 2, y + 6), (x + 8, y - 6), 3)
    else:
        # 红色圆圈表示不可用
        pygame.draw.circle(screen, (255, 99, 71), (x, y), 15, 3)
        # 绘制X
        pygame.draw.line(screen, (255, 99, 71), 
                        (x - 7, y - 7), (x + 7, y + 7), 3)
        pygame.draw.line(screen, (255, 99, 71), 
                        (x + 7, y - 7), (x - 7, y + 7), 3)


def draw_cartoon_stove(screen, x, y, is_cooking=False):
    """
    绘制卡通风格的炉灶
    
    参数:
        screen: Pygame屏幕对象
        x, y: 中心坐标
        is_cooking: 是否正在烹饪
    """
    # 颜色定义
    stove_color = (128, 128, 128)
    stove_dark = (80, 80, 80)
    burner_color = (60, 60, 60)
    
    width = 100
    height = 80
    
    stove_x = x - width // 2
    stove_y = y - height // 2
    
    # 炉灶主体
    draw_rounded_rect(screen, stove_color, (stove_x, stove_y, width, height), 10)
    draw_rounded_rect(screen, (50, 50, 50), (stove_x, stove_y, width, height), 10, 3)
    
    # 炉灶面板（深色）
    panel_rect = (stove_x + 8, stove_y + 8, width - 16, height - 16)
    draw_rounded_rect(screen, stove_dark, panel_rect, 8)
    
    # 炉头
    burner_radius = 14
    
    # 左炉头
    burner1_x = stove_x + 28
    burner1_y = stove_y + 28
    pygame.draw.circle(screen, burner_color, (burner1_x, burner1_y), burner_radius)
    pygame.draw.circle(screen, (50, 50, 50), (burner1_x, burner1_y), burner_radius, 2)
    
    # 右炉头
    burner2_x = stove_x + width - 28
    burner2_y = stove_y + 28
    pygame.draw.circle(screen, burner_color, (burner2_x, burner2_y), burner_radius)
    pygame.draw.circle(screen, (50, 50, 50), (burner2_x, burner2_y), burner_radius, 2)
    
    # 火焰（如果正在烹饪）
    if is_cooking:
        # 左火焰
        for i in range(3):
            flame_radius = 8 - i * 2
            flame_color = (255, 200 - i * 50, 0) if i < 2 else (255, 255, 0)
            pygame.draw.ellipse(screen, flame_color, 
                               (burner1_x - flame_radius, burner1_y - flame_radius - 5,
                                flame_radius * 2, flame_radius * 2))
        
        # 右火焰
        for i in range(3):
            flame_radius = 8 - i * 2
            flame_color = (255, 200 - i * 50, 0) if i < 2 else (255, 255, 0)
            pygame.draw.ellipse(screen, flame_color, 
                               (burner2_x - flame_radius, burner2_y - flame_radius - 5,
                                flame_radius * 2, flame_radius * 2))
    
    # 控制旋钮
    knob_radius = 7
    
    # 左旋钮
    knob1_x = stove_x + 28
    knob1_y = stove_y + height - 18
    pygame.draw.circle(screen, (200, 200, 200), (knob1_x, knob1_y), knob_radius)
    pygame.draw.circle(screen, (50, 50, 50), (knob1_x, knob1_y), knob_radius, 2)
    
    # 右旋钮
    knob2_x = stove_x + width - 28
    knob2_y = stove_y + height - 18
    pygame.draw.circle(screen, (200, 200, 200), (knob2_x, knob2_y), knob_radius)
    pygame.draw.circle(screen, (50, 50, 50), (knob2_x, knob2_y), knob_radius, 2)


def draw_cartoon_button(screen, x, y, width, height, text, 
                        color=(100, 149, 237), is_hovered=False):
    """
    绘制卡通风格的按钮
    
    参数:
        screen: Pygame屏幕对象
        x, y: 左上角坐标
        width, height: 尺寸
        text: 按钮文本
        color: 按钮颜色
        is_hovered: 是否悬停
    """
    # 悬停效果
    if is_hovered:
        # 放大一点
        scale = 1.05
        new_width = int(width * scale)
        new_height = int(height * scale)
        new_x = x - (new_width - width) // 2
        new_y = y - (new_height - height) // 2
        # 颜色变亮
        color = tuple(min(255, c + 30) for c in color)
    else:
        new_x, new_y, new_width, new_height = x, y, width, height
    
    # 绘制按钮主体
    draw_rounded_rect(screen, color, (new_x, new_y, new_width, new_height), 12)
    draw_rounded_rect(screen, (50, 50, 50), (new_x, new_y, new_width, new_height), 12, 3)
    
    # 按钮高光
    highlight_rect = (new_x + 8, new_y + 6, new_width - 16, 10)
    draw_rounded_rect(screen, (255, 255, 255), highlight_rect, 5)
    
    # 绘制文本
    from utils import draw_text
    center_x = new_x + new_width // 2
    center_y = new_y + new_height // 2
    draw_text(screen, text, center_x, center_y, size=22, color=(255, 255, 255), center=True)
