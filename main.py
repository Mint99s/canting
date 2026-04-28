# -*- coding: utf-8 -*-
"""餐厅经营模拟游戏 - 主文件"""

import pygame
import sys
from config import *
from game_logic import Game


def main():
    """游戏主函数"""
    # 初始化Pygame
    pygame.init()
    
    # 设置中文字体支持
    try:
        # 尝试使用系统中文字体
        font_paths = [
            "C:/Windows/Fonts/simhei.ttf",  # 黑体
            "C:/Windows/Fonts/simsun.ttc",  # 宋体
            "C:/Windows/Fonts/msyh.ttc",    # 微软雅黑
        ]
        font_loaded = False
        for font_path in font_paths:
            try:
                # 测试字体是否可用
                test_font = pygame.font.Font(font_path, 20)
                # 这里我们不全局设置字体，而是在需要的地方使用
                font_loaded = True
                break
            except:
                continue
    except:
        pass
    
    # 创建游戏窗口
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("餐厅经营模拟 - Restaurant Management Simulator")
    
    # 创建游戏实例
    game = Game(screen)
    
    # 游戏主循环
    running = True
    clock = pygame.time.Clock()
    
    # 添加一个结束当天的按钮（临时解决方案，用于测试）
    # 在实际游戏中，可能需要设计更自然的结束当天的机制
    end_day_button_created = False
    
    while running:
        # 计算时间增量（秒）
        dt = clock.tick(FPS) / 1000.0
        
        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle_event(event)
                
        # 动态添加结束当天按钮（只在游戏进行中显示）
        if game.state == STATE_PLAYING and not end_day_button_created:
            # 创建结束当天按钮
            from game_logic import Button
            game.buttons['end_day'] = Button(
                SCREEN_WIDTH - 170, 70,
                BUTTON_WIDTH, BUTTON_HEIGHT,
                "结束当天", game.end_day, color=ORANGE
            )
            end_day_button_created = True
        
        # 更新游戏状态
        game.update(dt)
        
        # 绘制游戏
        game.draw()
        
        # 更新显示
        pygame.display.flip()
        
    # 退出游戏
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
