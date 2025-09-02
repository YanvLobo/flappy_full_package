
from __future__ import annotations
import os
import sys
import math
import json
import random


try:
    import pygame
except Exception as e:  
    print("Pygame not installed. pip install pygame-ce or pygame")
    raise

# ---------------------------- Config ----------------------------
WIDTH, HEIGHT = 480, 800  
FPS = 60
TITLE = "Flappy Power-Ups"

# Physics
GRAVITY = 1400.0         
LOW_GRAVITY = 800.0        
FLAP_IMPULSE = -380.0      
TERMINAL_VY = 900.0

# Pipes
PIPE_SPEED = 150.0        
PIPE_GAP = 180             
PIPE_SPAWN_EVERY = 1.6     
PIPE_MIN_Y = 160
PIPE_MAX_Y = HEIGHT - 260
PIPE_WIDTH = 72

# Ground
GROUND_H = 90
GROUND_Y = HEIGHT - GROUND_H

# Bird
BIRD_X = int(WIDTH * 0.28)
BIRD_RADIUS = 18

# Power-ups
POWERUP_RADIUS = 16
POWERUP_SPAWN_CHANCE = 0.40   
STAR_DURATION = 5.0
FEATHER_DURATION = 3.0


COL_SKY = (142, 205, 255)
COL_GROUND = (222, 206, 167)
COL_GROUND_DARK = (197, 180, 140)
COL_GRASS = (124, 190, 98)
COL_PIPE = (90, 190, 90)
COL_PIPE_SHADE = (70, 150, 70)
COL_BIRD_MAIN = (255, 226, 66)
COL_BIRD_SHADE = (240, 200, 50)
COL_WING = (247, 170, 30)
COL_WHITE = (255, 255, 255)
COL_BLACK = (22, 30, 33)
COL_UI = (20, 40, 60)
COL_SHIELD = (120, 200, 255)
COL_STAR = (255, 245, 100)
COL_FEATHER = (255, 220, 140)
COL_SHADOW = (0, 0, 0, 40)

BEST_FILE = "best_score.json"
ASSETS_DIR = "assets"


HELP_ICON_R = 16

# ---------------------------- Utils ----------------------------
class SoundBank:
    def __init__(self):
        self.sounds = {}
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=256)
        except Exception:
            pass
        self.load_optional("flap", os.path.join(ASSETS_DIR, "sfx", "flap.wav"))
        self.load_optional("score", os.path.join(ASSETS_DIR, "sfx", "score.wav"))
        self.load_optional("power", os.path.join(ASSETS_DIR, "sfx", "power.wav"))
        self.load_optional("hit", os.path.join(ASSETS_DIR, "sfx", "hit.wav"))
     
        bgm = os.path.join(ASSETS_DIR, "music", "bgm.ogg")
        if not os.path.exists(bgm):
            bgm = os.path.join(ASSETS_DIR, "music", "bgm.wav")
        if os.path.exists(bgm):
            try:
                pygame.mixer.music.load(bgm)
                pygame.mixer.music.set_volume(0.35)
                pygame.mixer.music.play(-1)
            except Exception:
                pass

    def load_optional(self, key, path):
        if os.path.exists(path):
            try:
                self.sounds[key] = pygame.mixer.Sound(path)
            except Exception:
                self.sounds[key] = None
        else:
            self.sounds[key] = None

    def play(self, key):
        s = self.sounds.get(key)
        if s:
            try:
                s.play()
            except Exception:
                pass


def load_best_score() -> int:
    if os.path.exists(BEST_FILE):
        try:
            with open(BEST_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return int(data.get("best", 0))
        except Exception:
            return 0
    return 0


def save_best_score(best: int) -> None:
    try:
        with open(BEST_FILE, "w", encoding="utf-8") as f:
            json.dump({"best": int(best)}, f)
    except Exception:
        pass


class Bird:
    def __init__(self):
        self.x = BIRD_X
        self.y = HEIGHT * 0.48
        self.vy = 0.0
        self.alive = True
        self.wing_phase = 0.0
        self.has_shield = False
        self.star_t = 0.0
        self.feather_t = 0.0

    def reset(self):
        self.__init__()

    @property
    def gravity(self) -> float:
        return LOW_GRAVITY if self.feather_t > 0 else GRAVITY

    def flap(self, sounds: SoundBank | None = None):
        if not self.alive:
            return
        self.vy = FLAP_IMPULSE
        if sounds:
            sounds.play("flap")

    def update(self, dt):
        self.wing_phase += dt * 10.0
      
        self.vy += self.gravity * dt
        self.vy = min(self.vy, TERMINAL_VY)
        self.y += self.vy * dt

      
        if self.star_t > 0:
            self.star_t = max(0.0, self.star_t - dt)
        if self.feather_t > 0:
            self.feather_t = max(0.0, self.feather_t - dt)

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - BIRD_RADIUS), int(self.y - BIRD_RADIUS), BIRD_RADIUS*2, BIRD_RADIUS*2)

    def collide_with_ground(self) -> bool:
        return (self.y + BIRD_RADIUS) >= GROUND_Y

    def draw(self, surf: pygame.Surface):
  
        sh = pygame.Surface((BIRD_RADIUS*4, BIRD_RADIUS*2), pygame.SRCALPHA)
        pygame.draw.ellipse(sh, (0,0,0,45), (0,0, BIRD_RADIUS*4, BIRD_RADIUS))
        surf.blit(sh, (int(self.x - BIRD_RADIUS*2), int(self.y + BIRD_RADIUS)))
      
        pygame.draw.circle(surf, COL_BIRD_MAIN, (int(self.x), int(self.y)), BIRD_RADIUS)
        pygame.draw.circle(surf, COL_BIRD_SHADE, (int(self.x-4), int(self.y+3)), BIRD_RADIUS-6)
    
        pygame.draw.circle(surf, COL_BLACK, (int(self.x), int(self.y)), BIRD_RADIUS, 2)
    
        eye_pos = (int(self.x + 6), int(self.y - 6))
        pygame.draw.circle(surf, COL_WHITE, eye_pos, 5)
        pygame.draw.circle(surf, COL_BLACK, eye_pos, 2)
     
        beak = [
            (self.x + 12, self.y - 1),
            (self.x + 26, self.y + 3),
            (self.x + 12, self.y + 7)
        ]
        pygame.draw.polygon(surf, (252, 185, 60), [(int(x), int(y)) for x, y in beak])
        pygame.draw.line(surf, COL_WHITE, (int(self.x + 14), int(self.y + 1)), (int(self.x + 18), int(self.y + 2)), 1)
        pygame.draw.polygon(surf, COL_BLACK, [(int(x), int(y)) for x, y in beak], 2)
    
        tail = [
            (self.x - 18, self.y + 2),
            (self.x - 28, self.y - 2),
            (self.x - 18, self.y - 6)
        ]
        pygame.draw.polygon(surf, COL_BIRD_SHADE, [(int(x), int(y)) for x, y in tail])
        pygame.draw.polygon(surf, COL_BLACK, [(int(x), int(y)) for x, y in tail], 2)
 
        a = math.sin(self.wing_phase) * 0.9 - 0.6
        wing = [
            (self.x - 2, self.y + 4),
            (self.x - 2 - 18*math.cos(a), self.y + 4 - 18*math.sin(a)),
            (self.x - 2 - 9*math.cos(a+1.2), self.y + 4 - 9*math.sin(a+1.2)),
        ]
        pygame.draw.polygon(surf, COL_WING, [(int(x), int(y)) for x, y in wing])
        pygame.draw.polygon(surf, COL_BLACK, [(int(x), int(y)) for x, y in wing], 2)
    
        if self.has_shield:
            pygame.draw.circle(surf, COL_SHIELD, (int(self.x), int(self.y)), BIRD_RADIUS+6, 3)


class PipePair:
    def __init__(self, x: float):
        self.x = x
     
        gap_center = random.randint(PIPE_MIN_Y, PIPE_MAX_Y)
        self.gap_top = gap_center - PIPE_GAP//2
        self.gap_bottom = gap_center + PIPE_GAP//2
        self.passed = False
        self.width = PIPE_WIDTH
        self.speed = PIPE_SPEED
        self.powerup: PowerUp | None = None 

    def attach_powerup(self):
        if random.random() <= POWERUP_SPAWN_CHANCE:
            kind = random.choice(["shield", "star", "feather"])  
            px = self.x + self.width + 40
            py = (self.gap_top + self.gap_bottom) // 2
            self.powerup = PowerUp(kind, px, py)

    def update(self, dt):
        self.x -= self.speed * dt
        if self.powerup:
            self.powerup.x -= self.speed * dt

    def offscreen(self):
        return self.x + self.width < -10

    def rects(self):
        top_rect = pygame.Rect(int(self.x), 0, self.width, int(self.gap_top))
        bottom_rect = pygame.Rect(int(self.x), int(self.gap_bottom), self.width, HEIGHT - int(self.gap_bottom))
        return top_rect, bottom_rect

    def collides(self, bird: Bird) -> bool:
        r = bird.rect()
        t, b = self.rects()
        return r.colliderect(t) or r.colliderect(b)

    def draw(self, surf: pygame.Surface):
        t, b = self.rects()
        
        pygame.draw.rect(surf, COL_PIPE, t)
        pygame.draw.rect(surf, COL_PIPE, b) 
        shade_w = 10
        pygame.draw.rect(surf, COL_PIPE_SHADE, (t.right - shade_w, t.top, shade_w, t.height))
        pygame.draw.rect(surf, COL_PIPE_SHADE, (b.right - shade_w, b.top, shade_w, b.height))
        pygame.draw.rect(surf, (110, 220, 110), (t.x-4, t.bottom-14, t.w+8, 14))
        pygame.draw.rect(surf, (110, 220, 110), (b.x-4, b.y, b.w+8, 14))
        if self.powerup:
            self.powerup.draw(surf)


class PowerUp:
    def __init__(self, kind: str, x: float, y: float):
        assert kind in ("shield", "star", "feather")
        self.kind = kind
        self.x = float(x)
        self.y = float(y)
        self.r = POWERUP_RADIUS
        self.collected = False

    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - self.r), int(self.y - self.r), self.r*2, self.r*2)

    def apply(self, bird: Bird, sounds: SoundBank | None):
        if self.kind == "shield":
            bird.has_shield = True
        elif self.kind == "star":
            bird.star_t = STAR_DURATION
        else:  
            bird.feather_t = FEATHER_DURATION
        if sounds:
            sounds.play("power")
        self.collected = True

    def draw(self, surf: pygame.Surface):
        if self.kind == "shield":
            pygame.draw.circle(surf, COL_SHIELD, (int(self.x), int(self.y)), self.r)
            pygame.draw.circle(surf, COL_WHITE, (int(self.x), int(self.y)), self.r-6, 2)
        elif self.kind == "star":

            pts = []
            for i in range(10):
                ang = i * math.pi/5
                rad = self.r if i % 2 == 0 else self.r * 0.45
                pts.append((self.x + rad*math.cos(ang), self.y + rad*math.sin(ang)))
            pygame.draw.polygon(surf, COL_STAR, [(int(x), int(y)) for x, y in pts])
            pygame.draw.polygon(surf, COL_BLACK, [(int(x), int(y)) for x, y in pts], 1)
        else:
      
            tip = (self.x, self.y - self.r)
            base_l = (self.x - self.r*0.6, self.y + self.r*0.6)
            base_r = (self.x + self.r*0.6, self.y + self.r*0.6)
            pygame.draw.polygon(surf, COL_FEATHER, [(int(tip[0]), int(tip[1])), (int(base_l[0]), int(base_l[1])), (int(base_r[0]), int(base_r[1]))])
            pygame.draw.line(surf, COL_BLACK, (int(self.x), int(self.y - self.r*0.5)), (int(self.x), int(self.y + self.r*0.5)), 2)


# ---------------------------- Game ----------------------------
MENU, INSTR, PLAYING, GAME_OVER = range(4)

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font_big = pygame.font.SysFont("arialroundedmtbold", 48) or pygame.font.SysFont("arial", 48, bold=True)
        self.font_med = pygame.font.SysFont("arialroundedmtbold", 28) or pygame.font.SysFont("arial", 28, bold=True)
        self.font_small = pygame.font.SysFont("arial", 20)

        self.sfx = None
        try:
            self.sfx = SoundBank()
        except Exception:
            self.sfx = None

        self.state = MENU
        self.reset_world()

        self.best_score = load_best_score()

        self.clouds_far = [(random.randint(0, WIDTH), random.randint(30, 180), random.randint(18, 30), random.uniform(6, 12)) for _ in range(8)]
        self.clouds_near = [(random.randint(0, WIDTH), random.randint(120, 300), random.randint(26, 44), random.uniform(18, 28)) for _ in range(8)]

        self.running = True
        self.show_help = False

    def reset_world(self):
        self.bird = Bird()
        self.pipes: list[PipePair] = []
        self.spawn_t = 0.0
        self.score = 0

    # ---------------- Art helpers -----------------
    def draw_cloud(self, cx, cy, r, layer=0):
 
        shadow = pygame.Surface((r*4, r*2), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0,0,0,35 if layer==0 else 50), (0,0, r*4, r))
        self.screen.blit(shadow, (int(cx - r*2), int(cy + r*0.6)))

        color = (245, 250, 255) if layer==0 else (238, 246, 255)
        for dx, dy, rr in [(-r*0.8, -r*0.1, r), (0, -r*0.3, r*1.2), (r*0.8, -r*0.05, r)]:
            pygame.draw.circle(self.screen, color, (int(cx+dx), int(cy+dy)), int(rr))
  
        tex = pygame.Surface((r*3, r*2), pygame.SRCALPHA)
        for _ in range(22):
            tx = random.randint(0, tex.get_width()-1)
            ty = random.randint(0, tex.get_height()-1)
            tex.set_at((tx,ty), (255,255,255,35))
        self.screen.blit(tex, (int(cx - tex.get_width()/2), int(cy - tex.get_height()/2)))
    
        pygame.draw.arc(self.screen, (220,230,240), (int(cx-r*1.6), int(cy-r*0.9), int(r*3.2), int(r*1.8)), math.pi*0.1, math.pi*0.9, 2)

    def draw_ground(self):
        pygame.draw.rect(self.screen, COL_GROUND, (0, GROUND_Y, WIDTH, GROUND_H))
 
        pygame.draw.rect(self.screen, COL_GROUND_DARK, (0, GROUND_Y+GROUND_H-18, WIDTH, 18))
    
        for x in range(0, WIDTH, 24):
            pygame.draw.polygon(self.screen, COL_GRASS, [(x,GROUND_Y),(x+12,GROUND_Y-6),(x+24,GROUND_Y)])
      
        for x in range(8, WIDTH, 56):
            pygame.draw.circle(self.screen, COL_GRASS, (x, GROUND_Y-4), 4)
            pygame.draw.circle(self.screen, COL_GRASS, (x+6, GROUND_Y-5), 3)

    def draw_help_icon(self):
        self.help_center = (WIDTH-HELP_ICON_R-12, HELP_ICON_R+12)
        pygame.draw.circle(self.screen, (255,255,255), self.help_center, HELP_ICON_R)
        pygame.draw.circle(self.screen, COL_UI, self.help_center, HELP_ICON_R, 2)
        q = self.font_med.render("?", True, COL_UI)
        self.screen.blit(q, (self.help_center[0]-q.get_width()//2, self.help_center[1]-q.get_height()//2))

    def help_icon_hit(self, pos):
        if not hasattr(self, 'help_center'):
            return False
        dx = pos[0]-self.help_center[0]
        dy = pos[1]-self.help_center[1]
        return dx*dx+dy*dy <= HELP_ICON_R*HELP_ICON_R

    def draw_help_panel(self):
        panel = pygame.Surface((WIDTH-60, HEIGHT-220), pygame.SRCALPHA)
        panel.fill((255,255,255,236))
        self.screen.blit(panel, (30, 100))
        y = 120
        title = self.font_med.render("Ajuda – Buffs da Partida", True, COL_UI)
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 110))
        lines = [
            "Escudo: permite atravessar UM par de canos sem morrer.",
            "Estrela: dobra a pontuação por 5 segundos (x2).",
            "Pena Dourada: reduz a gravidade por ~3 segundos.",
            "Dica: o escudo não protege contra o chão.",
        ]
        y = 160
        for ln in lines:
            t = self.font_small.render("- "+ln, True, COL_UI)
            self.screen.blit(t, (48, y))
            y += 28
        b = self.font_small.render("Clique fora para fechar", True, COL_UI)
        self.screen.blit(b, (WIDTH//2 - b.get_width()//2, HEIGHT-120))

    # ---------------- Screens -----------------
    def draw_sky(self):
        self.screen.fill(COL_SKY)
     
        for i, (cx, cy, cr, spd) in enumerate(self.clouds_far):
            self.draw_cloud(cx, cy, cr, layer=0)
            cx -= spd * (1.0/ FPS)
            if cx < -cr-20:
                cx = WIDTH + random.randint(0, 160)
                cy = random.randint(30, 180)
            self.clouds_far[i] = (cx, cy, cr, spd)
   
        for i, (cx, cy, cr, spd) in enumerate(self.clouds_near):
            self.draw_cloud(cx, cy, cr, layer=1)
            cx -= spd * (1.0/ FPS)
            if cx < -cr-20:
                cx = WIDTH + random.randint(0, 180)
                cy = random.randint(120, 300)
            self.clouds_near[i] = (cx, cy, cr, spd)
   
        self.draw_ground()

    def draw_hud(self):

        txt = self.font_big.render(str(self.score), True, COL_UI)
        self.screen.blit(txt, (WIDTH//2 - txt.get_width()//2, 14))

     
        x = 12
        y = 12
        if self.bird.has_shield:
            pygame.draw.circle(self.screen, COL_SHIELD, (x+14, y+14), 14)
            pygame.draw.circle(self.screen, COL_WHITE, (x+14, y+14), 9, 2)
            x += 36
        if self.bird.star_t > 0:
       
            pts = []
            for i in range(10):
                ang = i * math.pi/5
                rad = 14 if i % 2 == 0 else 6
                pts.append((x+14 + rad*math.cos(ang), y+14 + rad*math.sin(ang)))
            pygame.draw.polygon(self.screen, COL_STAR, [(int(px), int(py)) for px, py in pts])
            ttxt = self.font_small.render(f"{self.bird.star_t:0.1f}s", True, COL_UI)
            self.screen.blit(ttxt, (x+30, y+2))
            x += 90
        if self.bird.feather_t > 0:
            pygame.draw.circle(self.screen, COL_FEATHER, (x+14, y+14), 14)
            ttxt = self.font_small.render(f"{self.bird.feather_t:0.1f}s", True, COL_UI)
            self.screen.blit(ttxt, (x+30, y+2))

        self.draw_help_icon()

        if self.show_help:
            self.draw_help_panel()

    def draw_menu(self):
        self.draw_sky()
 
        title = self.font_big.render(TITLE, True, COL_UI)
        shadow = self.font_big.render(TITLE, True, (255,255,255))
        self.screen.blit(shadow, (WIDTH//2 - shadow.get_width()//2, 142))
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 138))

     
        btn_w, btn_h = 240, 60
        self.start_btn = pygame.Rect(WIDTH//2 - btn_w//2, 300, btn_w, btn_h)
        pygame.draw.rect(self.screen, (255,255,255), self.start_btn, border_radius=16)
        pygame.draw.rect(self.screen, COL_UI, self.start_btn, 3, border_radius=16)
        st = self.font_med.render("Iniciar", True, COL_UI)
        self.screen.blit(st, (self.start_btn.centerx - st.get_width()//2, self.start_btn.centery - st.get_height()//2))

   
        hint = self.font_small.render("[I] Instruções  |  Clique/Toque/ESPAÇO para jogar", True, COL_UI)
        self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, 380))

        self.bird.y = HEIGHT*0.55 + math.sin(pygame.time.get_ticks()/450.0)*8
        self.bird.draw(self.screen)


        left_pipe = PipePair(-40); left_pipe.gap_top = 260; left_pipe.gap_bottom = 260+PIPE_GAP
        left_pipe.draw(self.screen)
        right_pipe = PipePair(WIDTH-40); right_pipe.gap_top = 220; right_pipe.gap_bottom = 220+PIPE_GAP
        right_pipe.draw(self.screen)

   
        self.draw_help_icon()
        if self.show_help:
            self.draw_help_panel()

        pygame.display.flip()

    def draw_instructions(self):
        self.draw_sky()
        blk = pygame.Surface((WIDTH-60, HEIGHT-200), pygame.SRCALPHA)
        blk.fill((255, 255, 255, 230))
        self.screen.blit(blk, (30, 100))
        y = 120
        lines = [
            "CONTROLES:",
            "- Clique/Toque/ESPAÇO para voar.",
            "OBJETIVO:",
            "- Passe pelos espaços entre os canos. +1 ponto por par.",
            "POWER-UPS:",
            "- Escudo: atravessa UM cano sem morrer.",
            "- Estrela: pontos x2 por 5s.",
            "- Pena Dourada: reduz gravidade por 3s.",
            "DICAS:",
            "- Toques curtos funcionam melhor que toques longos.",
            "- Evite bater no chão! (escudo não protege o chão)",
        ]
        for line in lines:
            f = self.font_small.render(line, True, COL_UI)
            self.screen.blit(f, (48, y))
            y += 28
        b = self.font_med.render("[ESC] Voltar", True, COL_UI)
        self.screen.blit(b, (WIDTH//2 - b.get_width()//2, HEIGHT-120))

        self.draw_help_icon()
        if self.show_help:
            self.draw_help_panel()
        pygame.display.flip()

    def draw_game(self):
        self.draw_sky()
       
        for p in self.pipes:
            p.draw(self.screen)
   
        self.bird.draw(self.screen)
    
        self.draw_hud()
        pygame.display.flip()

    def draw_game_over(self):
        self.draw_game()
    
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 110))
        self.screen.blit(overlay, (0, 0))
        t = self.font_big.render("GAME OVER", True, COL_WHITE)
        self.screen.blit(t, (WIDTH//2 - t.get_width()//2, 180))
        s1 = self.font_med.render(f"Pontuação: {self.score}", True, COL_WHITE)
        s2 = self.font_med.render(f"Melhor: {self.best_score}", True, COL_WHITE)
        self.screen.blit(s1, (WIDTH//2 - s1.get_width()//2, 260))
        self.screen.blit(s2, (WIDTH//2 - s2.get_width()//2, 300))
        r = self.font_small.render("[R] Reiniciar  |  [ESC] Menu", True, COL_WHITE)
        self.screen.blit(r, (WIDTH//2 - r.get_width()//2, 360))
   
        self.draw_help_icon()
        if self.show_help:
            self.draw_help_panel()
        pygame.display.flip()

    def start_game(self):
        self.reset_world()
        self.state = PLAYING

    def spawn_pipe(self):
        x = WIDTH + 40
        p = PipePair(x)
        p.attach_powerup()
        self.pipes.append(p)

    def handle_input(self, event):
  
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_UP):
            if self.state == PLAYING:
                self.bird.flap(self.sfx)
            elif self.state in (MENU, GAME_OVER):
                self.start_game()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.state == PLAYING:
     
                if self.help_icon_hit(event.pos):
                    self.show_help = not self.show_help
                else:
                    self.bird.flap(self.sfx)
            elif self.state == MENU:

                if hasattr(self, 'start_btn') and self.start_btn.collidepoint(event.pos):
                    self.start_game()
                elif self.help_icon_hit(event.pos):
                    self.show_help = not self.show_help
                else:
                    self.start_game()
            elif self.state == GAME_OVER:
                if self.help_icon_hit(event.pos):
                    self.show_help = not self.show_help
                else:
                    self.start_game()
        elif event.type == getattr(pygame, 'FINGERDOWN', 0): 
            pos = (int(event.x*WIDTH), int(event.y*HEIGHT))
            if self.state == PLAYING:
                if self.help_icon_hit(pos):
                    self.show_help = not self.show_help
                else:
                    self.bird.flap(self.sfx)
            else:
                self.start_game()

   
        if event.type == pygame.KEYDOWN:
            if self.state == MENU and (event.key == pygame.K_i):
                self.state = INSTR
            elif self.state == INSTR and (event.key == pygame.K_ESCAPE):
                self.state = MENU
            elif self.state == GAME_OVER:
                if event.key == pygame.K_r:
                    self.start_game()
                elif event.key == pygame.K_ESCAPE:
                    self.state = MENU
      
            if event.key == pygame.K_h:
                self.show_help = not self.show_help

    def update_playing(self, dt):
        self.bird.update(dt)


        self.spawn_t += dt
        if self.spawn_t >= PIPE_SPAWN_EVERY:
            self.spawn_t = 0.0
            self.spawn_pipe()

        for p in list(self.pipes):
            p.update(dt)

   
            if p.powerup and not p.powerup.collected and self.bird.rect().colliderect(p.powerup.rect()):
                p.powerup.apply(self.bird, self.sfx)

            if not p.passed and (p.x + p.width) < self.bird.x:
                p.passed = True
                add = 2 if self.bird.star_t > 0 else 1
                self.score += add
                if self.sfx:
                    self.sfx.play("score")

    
            if p.collides(self.bird):
                if self.bird.has_shield:
              
                    self.bird.has_shield = False
             
                    self.bird.x += 4
                else:
                    if self.sfx:
                        self.sfx.play("hit")
                    self.state = GAME_OVER

   
            if p.offscreen():
                self.pipes.remove(p)

        
        if self.bird.collide_with_ground():
            if self.sfx:
                self.sfx.play("hit")
            self.state = GAME_OVER

    def loop(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit(0)
                self.handle_input(event)

            if self.state == MENU:
                self.draw_menu()
            elif self.state == INSTR:
                self.draw_instructions()
            elif self.state == PLAYING:
                self.update_playing(dt)
                self.draw_game()
            elif self.state == GAME_OVER:
                if self.score > self.best_score:
                    self.best_score = self.score
                    save_best_score(self.best_score)
                self.draw_game_over()


if __name__ == "__main__":
    Game().loop()
