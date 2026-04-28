# -*- coding: utf-8 -*-
"""卡通风格PNG素材生成脚本"""

from PIL import Image, ImageDraw, ImageFont
import os

# 确保assets目录存在
os.makedirs('assets/customers', exist_ok=True)
os.makedirs('assets/furniture', exist_ok=True)
os.makedirs('assets/food', exist_ok=True)
os.makedirs('assets/ui', exist_ok=True)

# 颜色定义（卡通风格，明亮鲜艳）
COLORS = {
    'skin': (255, 228, 196),
    'hair_black': (50, 50, 50),
    'hair_brown': (139, 69, 19),
    'hair_blonde': (255, 215, 0),
    'shirt_blue': (100, 149, 237),
    'shirt_red': (255, 99, 71),
    'shirt_green': (144, 238, 144),
    'shirt_pink': (255, 182, 193),
    'shirt_orange': (255, 165, 0),
    'table_brown': (139, 90, 43),
    'table_light': (222, 184, 135),
    'chair_brown': (101, 67, 33),
    'stove_gray': (128, 128, 128),
    'stove_black': (30, 30, 30),
    'fire_orange': (255, 140, 0),
    'fire_yellow': (255, 255, 0),
    'plate_white': (255, 255, 255),
    'plate_gray': (220, 220, 220),
    'button_green': (50, 205, 50),
    'button_red': (255, 69, 0),
    'button_blue': (65, 105, 225),
    'button_yellow': (255, 215, 0),
    'bg_light': (255, 253, 208),
    'bg_wall': (255, 248, 220),
}


def draw_cartoon_customer(image, draw, x, y, gender='male', age='young', shirt_color=COLORS['shirt_blue']):
    """绘制卡通风格的顾客"""
    # 身体
    body_width = 40
    body_height = 50
    body_x = x - body_width // 2
    body_y = y
    
    # 绘制身体（椭圆形）
    draw.ellipse([body_x, body_y, body_x + body_width, body_y + body_height], 
                fill=shirt_color, outline=(0, 0, 0), width=2)
    
    # 头部
    head_radius = 20
    head_x = x
    head_y = y - 10
    draw.ellipse([head_x - head_radius, head_y - head_radius, 
                  head_x + head_radius, head_y + head_radius],
                fill=COLORS['skin'], outline=(0, 0, 0), width=2)
    
    # 头发
    if age == 'old':
        # 老人：灰白头发
        hair_color = (200, 200, 200)
    else:
        # 年轻人：随机颜色
        hair_color = COLORS['hair_black'] if gender == 'male' else COLORS['hair_brown']
    
    # 绘制头发（简单的弧形）
    if gender == 'male':
        # 男性：短发
        draw.pieslice([head_x - head_radius - 2, head_y - head_radius - 5,
                       head_x + head_radius + 2, head_y + 5],
                     180, 360, fill=hair_color, outline=(0, 0, 0), width=1)
    else:
        # 女性：长发
        draw.pieslice([head_x - head_radius - 5, head_y - head_radius - 8,
                       head_x + head_radius + 5, head_y + 10],
                     180, 360, fill=hair_color, outline=(0, 0, 0), width=1)
        # 两侧头发
        draw.ellipse([head_x - head_radius - 8, head_y - 5,
                      head_x - head_radius + 2, head_y + 20],
                    fill=hair_color, outline=(0, 0, 0), width=1)
        draw.ellipse([head_x + head_radius - 2, head_y - 5,
                      head_x + head_radius + 8, head_y + 20],
                    fill=hair_color, outline=(0, 0, 0), width=1)
    
    # 眼睛
    eye_y = head_y - 5
    eye_size = 4
    draw.ellipse([head_x - 8, eye_y - 2, head_x - 8 + eye_size, eye_y + 2],
                fill=(0, 0, 0))
    draw.ellipse([head_x + 4, eye_y - 2, head_x + 4 + eye_size, eye_y + 2],
                fill=(0, 0, 0))
    
    # 眼睛高光
    draw.ellipse([head_x - 7, eye_y - 1, head_x - 7 + 2, eye_y + 1],
                fill=(255, 255, 255))
    draw.ellipse([head_x + 5, eye_y - 1, head_x + 5 + 2, eye_y + 1],
                fill=(255, 255, 255))
    
    # 嘴巴
    if age == 'old':
        # 老人：简单的线
        draw.line([head_x - 5, head_y + 8, head_x + 5, head_y + 8],
                 fill=(0, 0, 0), width=2)
    else:
        # 年轻人：微笑
        draw.arc([head_x - 6, head_y + 3, head_x + 6, head_y + 13],
                0, 180, fill=(0, 0, 0), width=2)
    
    # 腮红（女性）
    if gender == 'female':
        draw.ellipse([head_x - 15, head_y + 2, head_x - 10, head_y + 7],
                    fill=(255, 192, 203), outline=(255, 192, 203))
        draw.ellipse([head_x + 10, head_y + 2, head_x + 15, head_y + 7],
                    fill=(255, 192, 203), outline=(255, 192, 203))


def draw_cartoon_table(image, draw, x, y, width=100, height=80):
    """绘制卡通风格的餐桌"""
    # 桌面
    table_top_x = x - width // 2
    table_top_y = y - height // 2
    
    # 绘制桌面（圆角矩形）
    radius = 10
    draw.rectangle([table_top_x + radius, table_top_y, 
                   table_top_x + width - radius, table_top_y + height],
                  fill=COLORS['table_brown'], outline=(0, 0, 0), width=2)
    draw.rectangle([table_top_x, table_top_y + radius, 
                   table_top_x + width, table_top_y + height - radius],
                  fill=COLORS['table_brown'], outline=(0, 0, 0), width=2)
    draw.pieslice([table_top_x, table_top_y, table_top_x + 2*radius, table_top_y + 2*radius],
                 180, 270, fill=COLORS['table_brown'], outline=(0, 0, 0), width=2)
    draw.pieslice([table_top_x + width - 2*radius, table_top_y, 
                   table_top_x + width, table_top_y + 2*radius],
                 270, 360, fill=COLORS['table_brown'], outline=(0, 0, 0), width=2)
    draw.pieslice([table_top_x, table_top_y + height - 2*radius, 
                   table_top_x + 2*radius, table_top_y + height],
                 90, 180, fill=COLORS['table_brown'], outline=(0, 0, 0), width=2)
    draw.pieslice([table_top_x + width - 2*radius, table_top_y + height - 2*radius, 
                   table_top_x + width, table_top_y + height],
                 0, 90, fill=COLORS['table_brown'], outline=(0, 0, 0), width=2)
    
    # 桌面高光
    draw.rectangle([table_top_x + 5, table_top_y + 5, 
                   table_top_x + width - 10, table_top_y + 15],
                  fill=COLORS['table_light'], outline=(0, 0, 0), width=1)
    
    # 桌腿
    leg_width = 12
    leg_height = 30
    # 前左腿
    draw.rectangle([table_top_x + 10, table_top_y + height, 
                    table_top_x + 10 + leg_width, table_top_y + height + leg_height],
                  fill=COLORS['chair_brown'], outline=(0, 0, 0), width=2)
    # 前右腿
    draw.rectangle([table_top_x + width - 10 - leg_width, table_top_y + height, 
                    table_top_x + width - 10, table_top_y + height + leg_height],
                  fill=COLORS['chair_brown'], outline=(0, 0, 0), width=2)


def draw_cartoon_stove(image, draw, x, y, width=80, height=60, is_cooking=False):
    """绘制卡通风格的炉灶"""
    # 炉灶主体
    stove_x = x - width // 2
    stove_y = y - height // 2
    
    # 绘制炉灶
    draw.rectangle([stove_x, stove_y, stove_x + width, stove_y + height],
                  fill=COLORS['stove_gray'], outline=(0, 0, 0), width=3)
    
    # 炉灶面板
    draw.rectangle([stove_x + 5, stove_y + 5, stove_x + width - 5, stove_y + height - 5],
                  fill=COLORS['stove_black'], outline=(0, 0, 0), width=1)
    
    # 炉头
    burner_radius = 12
    # 左炉头
    draw.ellipse([stove_x + 15 - burner_radius, stove_y + 20 - burner_radius,
                  stove_x + 15 + burner_radius, stove_y + 20 + burner_radius],
                fill=(80, 80, 80), outline=(0, 0, 0), width=2)
    # 右炉头
    draw.ellipse([stove_x + width - 15 - burner_radius, stove_y + 20 - burner_radius,
                  stove_x + width - 15 + burner_radius, stove_y + 20 + burner_radius],
                fill=(80, 80, 80), outline=(0, 0, 0), width=2)
    
    # 火焰（如果正在烹饪）
    if is_cooking:
        # 左火焰
        draw.ellipse([stove_x + 15 - 8, stove_y + 20 - 10,
                      stove_x + 15 + 8, stove_y + 20 + 2],
                    fill=COLORS['fire_yellow'], outline=COLORS['fire_orange'], width=2)
        # 右火焰
        draw.ellipse([stove_x + width - 15 - 8, stove_y + 20 - 10,
                      stove_x + width - 15 + 8, stove_y + 20 + 2],
                    fill=COLORS['fire_yellow'], outline=COLORS['fire_orange'], width=2)
    
    # 控制旋钮
    knob_radius = 6
    # 左旋钮
    draw.ellipse([stove_x + 20 - knob_radius, stove_y + height - 15 - knob_radius,
                  stove_x + 20 + knob_radius, stove_y + height - 15 + knob_radius],
                fill=(200, 200, 200), outline=(0, 0, 0), width=2)
    # 右旋钮
    draw.ellipse([stove_x + width - 20 - knob_radius, stove_y + height - 15 - knob_radius,
                  stove_x + width - 20 + knob_radius, stove_y + height - 15 + knob_radius],
                fill=(200, 200, 200), outline=(0, 0, 0), width=2)


def draw_cartoon_plate(image, draw, x, y, food_type='dish'):
    """绘制卡通风格的盘子和食物"""
    plate_radius = 25
    
    # 盘子
    draw.ellipse([x - plate_radius, y - plate_radius,
                  x + plate_radius, y + plate_radius],
                fill=COLORS['plate_white'], outline=COLORS['plate_gray'], width=3)
    
    # 盘子高光
    draw.ellipse([x - plate_radius + 5, y - plate_radius + 5,
                  x - plate_radius + 15, y - plate_radius + 12],
                fill=(255, 255, 255), outline=(255, 255, 255))
    
    # 食物
    if food_type == 'dish':
        # 通用菜品（彩色的）
        draw.ellipse([x - 15, y - 10, x + 15, y + 10],
                    fill=(255, 165, 0), outline=(0, 0, 0), width=2)
        # 装饰
        draw.ellipse([x - 8, y - 5, x - 3, y],
                    fill=(255, 69, 0), outline=(0, 0, 0), width=1)
        draw.ellipse([x + 3, y - 5, x + 8, y],
                    fill=(50, 205, 50), outline=(0, 0, 0), width=1)
    elif food_type == 'rice':
        # 米饭
        draw.ellipse([x - 12, y - 8, x + 12, y + 8],
                    fill=(255, 255, 255), outline=(200, 200, 200), width=2)
        # 米饭颗粒
        for i in range(5):
            rx = x - 8 + i * 4
            ry = y - 4 + (i % 2) * 4
            draw.ellipse([rx, ry, rx + 3, ry + 3],
                        fill=(240, 240, 240), outline=(200, 200, 200), width=1)


def draw_cartoon_button(image, draw, x, y, width, height, text, color=COLORS['button_green']):
    """绘制卡通风格的按钮"""
    button_x = x - width // 2
    button_y = y - height // 2
    radius = 10
    
    # 按钮主体
    draw.rectangle([button_x + radius, button_y, 
                   button_x + width - radius, button_y + height],
                  fill=color, outline=(0, 0, 0), width=3)
    draw.rectangle([button_x, button_y + radius, 
                   button_x + width, button_y + height - radius],
                  fill=color, outline=(0, 0, 0), width=3)
    draw.pieslice([button_x, button_y, button_x + 2*radius, button_y + 2*radius],
                 180, 270, fill=color, outline=(0, 0, 0), width=3)
    draw.pieslice([button_x + width - 2*radius, button_y, 
                   button_x + width, button_y + 2*radius],
                 270, 360, fill=color, outline=(0, 0, 0), width=3)
    draw.pieslice([button_x, button_y + height - 2*radius, 
                   button_x + 2*radius, button_y + height],
                 90, 180, fill=color, outline=(0, 0, 0), width=3)
    draw.pieslice([button_x + width - 2*radius, button_y + height - 2*radius, 
                   button_x + width, button_y + height],
                 0, 90, fill=color, outline=(0, 0, 0), width=3)
    
    # 按钮高光
    draw.rectangle([button_x + 5, button_y + 5, 
                   button_x + width - 10, button_y + 10],
                  fill=(255, 255, 255), outline=(255, 255, 255))
    
    # 按钮文本
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/simhei.ttf", 20)
    except:
        font = ImageFont.load_default()
    
    # 计算文本位置
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    text_x = x - text_width // 2
    text_y = y - text_height // 2
    
    draw.text((text_x, text_y), text, fill=(255, 255, 255), font=font, stroke_width=1, stroke_fill=(0, 0, 0))


def draw_cartoon_background(image, draw, width, height):
    """绘制卡通风格的餐厅背景"""
    # 背景色
    draw.rectangle([0, 0, width, height], fill=COLORS['bg_light'])
    
    # 墙壁
    wall_height = height // 3
    draw.rectangle([0, 0, width, wall_height], fill=COLORS['bg_wall'])
    
    # 墙壁装饰线
    draw.line([0, wall_height, width, wall_height], fill=(139, 90, 43), width=5)
    
    # 地板
    floor_y = wall_height + 100
    draw.rectangle([0, floor_y, width, height], fill=(210, 180, 140))
    
    # 地板纹理（简单的线条）
    for i in range(0, width, 50):
        draw.line([i, floor_y, i, height], fill=(180, 150, 120), width=2)
    
    # 窗户
    window_width = 150
    window_height = 100
    window_x = 100
    window_y = 50
    
    # 窗户框架
    draw.rectangle([window_x, window_y, window_x + window_width, window_y + window_height],
                  fill=(135, 206, 235), outline=(139, 90, 43), width=8)
    # 窗户分隔线
    draw.line([window_x + window_width//2, window_y, window_x + window_width//2, window_y + window_height],
             fill=(139, 90, 43), width=4)
    draw.line([window_x, window_y + window_height//2, window_x + window_width, window_y + window_height//2],
             fill=(139, 90, 43), width=4)
    
    # 另一个窗户
    window_x2 = width - 100 - window_width
    draw.rectangle([window_x2, window_y, window_x2 + window_width, window_y + window_height],
                  fill=(135, 206, 235), outline=(139, 90, 43), width=8)
    draw.line([window_x2 + window_width//2, window_y, window_x2 + window_width//2, window_y + window_height],
             fill=(139, 90, 43), width=4)
    draw.line([window_x2, window_y + window_height//2, window_x2 + window_width, window_y + window_height//2],
             fill=(139, 90, 43), width=4)


# 生成顾客素材
def generate_customers():
    """生成顾客素材"""
    shirt_colors = [COLORS['shirt_blue'], COLORS['shirt_red'], COLORS['shirt_green'], 
                    COLORS['shirt_pink'], COLORS['shirt_orange']]
    genders = ['male', 'female']
    ages = ['young', 'middle', 'old']
    
    customer_id = 1
    for gender in genders:
        for age in ages:
            for color in shirt_colors[:2]:  # 每种类型生成2种颜色
                # 创建透明背景的图片
                img = Image.new('RGBA', (80, 120), (255, 255, 255, 0))
                draw = ImageDraw.Draw(img)
                
                # 绘制顾客
                draw_cartoon_customer(img, draw, 40, 45, gender=gender, age=age, shirt_color=color)
                
                # 保存
                filename = f'assets/customers/customer_{customer_id}_{gender}_{age}.png'
                img.save(filename)
                print(f'已生成: {filename}')
                customer_id += 1


# 生成家具素材
def generate_furniture():
    """生成家具素材"""
    # 餐桌
    img = Image.new('RGBA', (120, 130), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    draw_cartoon_table(img, draw, 60, 50)
    img.save('assets/furniture/table.png')
    print('已生成: assets/furniture/table.png')
    
    # 炉灶（空闲）
    img = Image.new('RGBA', (100, 80), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    draw_cartoon_stove(img, draw, 50, 40, is_cooking=False)
    img.save('assets/furniture/stove_idle.png')
    print('已生成: assets/furniture/stove_idle.png')
    
    # 炉灶（烹饪中）
    img = Image.new('RGBA', (100, 80), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    draw_cartoon_stove(img, draw, 50, 40, is_cooking=True)
    img.save('assets/furniture/stove_cooking.png')
    print('已生成: assets/furniture/stove_cooking.png')


# 生成食物素材
def generate_food():
    """生成食物素材"""
    # 通用菜品
    img = Image.new('RGBA', (60, 60), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    draw_cartoon_plate(img, draw, 30, 30, food_type='dish')
    img.save('assets/food/dish.png')
    print('已生成: assets/food/dish.png')
    
    # 米饭
    img = Image.new('RGBA', (60, 60), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    draw_cartoon_plate(img, draw, 30, 30, food_type='rice')
    img.save('assets/food/rice.png')
    print('已生成: assets/food/rice.png')


# 生成UI素材
def generate_ui():
    """生成UI素材"""
    # 按钮素材
    buttons = [
        ('start', '开始游戏', COLORS['button_green']),
        ('quit', '退出游戏', COLORS['button_red']),
        ('pause', '暂停', COLORS['button_blue']),
        ('continue', '继续', COLORS['button_green']),
        ('upgrade', '升级', COLORS['button_yellow']),
        ('unlock', '解锁', COLORS['button_blue']),
        ('next_day', '下一天', COLORS['button_green']),
        ('end_day', '结束当天', COLORS['button_yellow']),
    ]
    
    for name, text, color in buttons:
        img = Image.new('RGBA', (160, 60), (255, 255, 255, 0))
        draw = ImageDraw.Draw(img)
        draw_cartoon_button(img, draw, 80, 30, 150, 50, text, color)
        img.save(f'assets/ui/button_{name}.png')
        print(f'已生成: assets/ui/button_{name}.png')
    
    # 背景
    img = Image.new('RGB', (1200, 800))
    draw = ImageDraw.Draw(img)
    draw_cartoon_background(img, draw, 1200, 800)
    img.save('assets/ui/background.png')
    print('已生成: assets/ui/background.png')


# 主函数
def main():
    """主生成函数"""
    print('开始生成卡通风格PNG素材...')
    print('='*50)
    
    generate_customers()
    generate_furniture()
    generate_food()
    generate_ui()
    
    print('='*50)
    print('所有素材生成完成！')


if __name__ == '__main__':
    main()
