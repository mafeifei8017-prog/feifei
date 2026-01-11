import random
import math
import sys
from datetime import datetime, timedelta

# 初始化pygame
pygame.init()
# 设置屏幕（全屏模式，视觉效果最佳）
screen_info = pygame.display.Info()
SCREEN_WIDTH = screen_info.current_w
SCREEN_HEIGHT = screen_info.current_h
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("2026跨年倒计时-烟花特效")
clock = pygame.time.Clock()
FPS = 60

# 颜色常量（基础色+渐变色）
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
BRIGHT_COLORS = [RED, GREEN, BLUE, YELLOW, CYAN, MAGENTA,
                 (255, 165, 0), (128, 0, 128), (0, 128, 0), (255, 105, 180)]

# 重力加速度（控制粒子下落，模拟真实物理效果）
GRAVITY = 0.2
# 烟花粒子衰减速度（控制消失快慢）
FADE_SPEED = 2

# -------------------------- 烟花粒子类（核心特效） --------------------------
class FireworkParticle:
    def __init__(self, x, y, color):
        self.x = x          # 粒子初始x坐标
        self.y = y          # 粒子初始y坐标
        self.color = color  # 粒子颜色（随机鲜艳色）
        # 随机爆炸角度（0-360度）
        self.angle = random.uniform(0, 2 * math.pi)
        # 随机爆炸速度（控制扩散范围）
        self.speed = random.uniform(2, 6)
        # 粒子速度分量
        self.vx = math.cos(self.angle) * self.speed
        self.vy = math.sin(self.angle) * self.speed
        # 粒子透明度（初始不透明，逐渐消失）
        self.alpha = 255
        # 粒子大小（随机，模拟烟花颗粒感）
        self.size = random.uniform(2, 4)

    def update(self):
        """更新粒子状态：重力下落+速度衰减+透明度降低"""
        self.vy += GRAVITY  # 重力加速度，y轴速度递增（下落）
        self.vx *= 0.98     # x轴速度衰减，扩散越来越慢
        self.vy *= 0.98     # y轴速度衰减，下落减速
        # 更新坐标
        self.x += self.vx
        self.y += self.vy
        # 透明度衰减（逐渐消失）
        self.alpha -= FADE_SPEED
        self.alpha = max(0, self.alpha)

    def draw(self):
        """绘制粒子（带透明度）"""
        if self.alpha > 0:
            # 生成带透明度的颜色
            alpha_color = (*self.color, self.alpha)
            # 创建临时表面绘制透明粒子
            temp_surface = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
            pygame.draw.circle(temp_surface, alpha_color, (int(self.size), int(self.size)), int(self.size))
            screen.blit(temp_surface, (int(self.x - self.size), int(self.y - self.size)))

# -------------------------- 烟花炮筒类（上升流程） --------------------------
class Firework:
    def __init__(self):
        # 炮筒起始位置：屏幕底部随机x坐标，固定y坐标
        self.x = random.randint(50, SCREEN_WIDTH - 50)
        self.y = SCREEN_HEIGHT
        # 炮筒颜色（深橘色，模拟炮仗）
        self.tube_color = (200, 80, 0)
        # 上升速度（固定向上）
        self.speed = random.uniform(-10, -6)
        # 爆炸高度（随机，屏幕中上部）
        self.explode_height = random.randint(SCREEN_HEIGHT//4, SCREEN_HEIGHT//2)
        # 烟花粒子颜色（随机鲜艳色）
        self.firework_color = random.choice(BRIGHT_COLORS)
        # 状态标记：False=上升中，True=已爆炸
        self.exploded = False
        # 粒子列表（爆炸后生成）
        self.particles = []

    def update(self):
        """更新烟花状态：上升 → 到达高度后爆炸 → 生成粒子"""
        if not self.exploded:
            # 炮筒上升阶段
            self.y += self.speed
            # 到达随机爆炸高度，触发爆炸
            if self.y <= self.explode_height:
                self.explode()
        else:
            # 爆炸后更新所有粒子状态
            for particle in self.particles:
                particle.update()
            # 清理透明度为0的粒子，优化性能
            self.particles = [p for p in self.particles if p.alpha > 0]

    def explode(self):
        """爆炸逻辑：生成大量随机粒子"""
        self.exploded = True
        # 生成50~80个粒子（数量随机，烟花大小不同）
        particle_num = random.randint(50, 80)
        for _ in range(particle_num):
            self.particles.append(FireworkParticle(self.x, self.y, self.firework_color))

    def draw(self):
        """绘制烟花：上升阶段画炮筒 → 爆炸后画粒子"""
        if not self.exploded:
            # 绘制上升炮筒（细长矩形，模拟炮仗轨迹）
            pygame.draw.rect(screen, self.tube_color, (int(self.x-2), int(self.y), 4, 15))
            # 炮筒尾部火花（亮色小点）
            spark_color = (255, 200, 0)
            pygame.draw.circle(screen, spark_color, (int(self.x), int(self.y+15)), 2)
        else:
            # 绘制爆炸后的所有粒子
            for particle in self.particles:
                particle.draw()

# -------------------------- 文字绘制工具类（发光+渐变+边框） --------------------------
class TextDrawer:
    @staticmethod
    def draw_glow_text(text, font_size, center_pos, main_color=WHITE, glow_color=YELLOW, glow_radius=5):
        """绘制带发光阴影的文字（倒计时专用）"""
        font = pygame.font.SysFont("SimHei, Microsoft YaHei, Arial", font_size, bold=True)
        # 1. 绘制发光阴影（多层模糊扩散，实现发光效果）
        for i in range(glow_radius, 0, -1):
            shadow_surf = font.render(text, True, glow_color)
            shadow_pos = (center_pos[0] - shadow_surf.get_width()//2 + i,
                          center_pos[1] - shadow_surf.get_height()//2 + i)
            # 阴影透明化，实现渐变发光
            shadow_surf.set_alpha(255 // (glow_radius - i + 1))
            screen.blit(shadow_surf, shadow_pos)
        # 2. 绘制主文字（实心高亮）
        main_surf = font.render(text, True, main_color)
        main_pos = (center_pos[0] - main_surf.get_width()//2,
                    center_pos[1] - main_surf.get_height()//2)
        screen.blit(main_surf, main_pos)

    @staticmethod
    def draw_gradient_border_text(text, font_size, center_pos):
        """绘制彩色渐变边框+实心填充的新年文字（2026新年快乐专用）"""
        font = pygame.font.SysFont("SimHei, Microsoft YaHei, Arial", font_size, bold=True)
        # 文字填充色（白色高亮）
        fill_color = WHITE
        # 渐变边框颜色序列（彩虹渐变，视觉冲击力拉满）
        border_colors = [RED, YELLOW, GREEN, CYAN, BLUE, MAGENTA, RED]
        border_width = 3

        # 1. 绘制渐变边框（多层不同颜色偏移，实现渐变效果）
        for idx, color in enumerate(border_colors):
            angle = idx * (2 * math.pi / len(border_colors))
            offset_x = math.cos(angle) * border_width
            offset_y = math.sin(angle) * border_width
            border_surf = font.render(text, True, color)
            border_pos = (center_pos[0] - border_surf.get_width()//2 + offset_x,
                          center_pos[1] - border_surf.get_height()//2 + offset_y)
            screen.blit(border_surf, border_pos)
        # 2. 绘制文字主体（居中覆盖，实现边框+填充效果）
        main_surf = font.render(text, True, fill_color)
        main_pos = (center_pos[0] - main_surf.get_width()//2,
                    center_pos[1] - main_surf.get_height()//2)
        screen.blit(main_surf, main_pos)

# -------------------------- 核心倒计时+主循环 --------------------------
def calculate_countdown():
    """计算到2026年1月1日00:00的剩余时间"""
    target_time = datetime(2026, 1, 1, 0, 0, 0)
    now = datetime.now()
    delta = target_time - now
    if delta.total_seconds() < 0:
        return "00:00:00"
    # 转换为 时:分:秒 格式
    hours, remainder = divmod(delta.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

def main():
    fireworks = []  # 烟花列表
    text_drawer = TextDrawer()
    is_new_year = False  # 新年标记
    clock_tick = 0       # 帧率计数，控制烟花生成频率

    while True:
        # 事件监听（ESC退出全屏/关闭窗口）
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        # 填充黑色背景（全黑底色凸显烟花和文字）
        screen.fill(BLACK)

        # 控制烟花生成频率（每10帧生成1个，避免画面拥挤）
        clock_tick += 1
        if clock_tick % 10 == 0 and not is_new_year:
            fireworks.append(Firework())

        # 更新并绘制所有烟花
        for firework in fireworks[:]:
            firework.update()
            firework.draw()
            # 清理已消失的烟花（优化性能）
            if firework.exploded and len(firework.particles) == 0:
                fireworks.remove(firework)

        # 倒计时逻辑
        countdown_str = calculate_countdown()
        if countdown_str == "00:00:00":
            is_new_year = True
            # 新年状态：生成更多烟花，氛围感拉满
            if clock_tick % 5 == 0:
                fireworks.append(Firework())
            # 绘制新年渐变边框文字
            text_drawer.draw_gradient_border_text(
                "2026新年快乐", 120, (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50)
            )
        else:
            # 倒计时状态：绘制超大发光数字
            text_drawer.draw_glow_text(
                countdown_str, 200, (SCREEN_WIDTH//2, SCREEN_HEIGHT//2),
                main_color=WHITE, glow_color=(255, 0, 0), glow_radius=8
            )
            # 绘制副标题
            text_drawer.draw_glow_text(
                "跨年倒计时", 60, (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 120),
                main_color=YELLOW, glow_color=RED, glow_radius=3
            )

        # 更新屏幕+控制帧率
        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()