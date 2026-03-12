import pygame
import sys
import time
import json
import os
import math
from settings import *
from sprites import Grid, Button

class Game:
    def load_best_time(self):
        if os.path.exists("record.json"):
            with open("record.json", "r") as f:
                return json.load(f).get("best_time", float('inf'))
        return float('inf')
        
    def save_best_time(self, new_time):
        with open("record.json", "w") as f:
            json.dump({"best_time": new_time}, f)

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)

        pygame.key.stop_text_input()

        self.clock = pygame.time.Clock()
        
        # 字體設定
        self.title_font = pygame.font.SysFont(["georgia", "timesnewroman", "serif"], 90, bold=True)
        self.font = pygame.font.SysFont("arial", 40)
        self.small_font = pygame.font.SysFont(FONT_NAME, 25) 
        self.heart_font = pygame.font.SysFont("arial", 55)

        # 系統狀態
        self.running = True
        self.max_lives = 3
        self.best_time = self.load_best_time()

        self.key_dict = {
            pygame.K_1: 1, pygame.K_KP1: 1, pygame.K_2: 2, pygame.K_KP2: 2,
            pygame.K_3: 3, pygame.K_KP3: 3, pygame.K_4: 4, pygame.K_KP4: 4,
            pygame.K_5: 5, pygame.K_KP5: 5, pygame.K_6: 6, pygame.K_KP6: 6,
            pygame.K_7: 7, pygame.K_KP7: 7, pygame.K_8: 8, pygame.K_KP8: 8,
            pygame.K_9: 9, pygame.K_KP9: 9, pygame.K_DELETE: 0, pygame.K_BACKSPACE: 0
        }

    def start_screen(self):
        btn_w, btn_h = 220, 70
        center_x = (WIDTH - btn_w) / 2
        
        play_btn = Button("PLAY", center_x, 400, btn_w, btn_h, self.font, BTN_PRIMARY, BTN_HOVER)
        quit_btn = Button("QUIT", center_x, 500, btn_w, btn_h, self.font, (149, 165, 166), (127, 140, 141))

        start_ticks = pygame.time.get_ticks()
        waiting = True
        
        while waiting:
            self.clock.tick(FPS)
            self.screen.fill(BG_COLOR)

            offset_y = math.sin((pygame.time.get_ticks() - start_ticks) * 0.003) * 10 
            
            # 渲染標題
            title_surf = self.title_font.render("SUDOKU", True, TITLE_COLOR)
            self.screen.blit(title_surf, title_surf.get_rect(center=(WIDTH/2, 180 + offset_y)))
            
            mouse_pos = pygame.mouse.get_pos()
            cursor_hand = False
            
            for btn in [play_btn, quit_btn]:
                if btn.check_hover(mouse_pos): cursor_hand = True
                btn.draw(self.screen)
            
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if cursor_hand else pygame.SYSTEM_CURSOR_ARROW)
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT or quit_btn.is_clicked(event):
                    pygame.quit()
                    sys.exit()
                if play_btn.is_clicked(event):
                    waiting = False

    def new(self):
        self.grid = Grid(9, 9, WIDTH, WIDTH)
        self.lives = self.max_lives
        self.game_over = self.game_won = False
        self.damage_timer = 0
        self.start_time = time.time()
        self.elapsed_time = 0
        self.dragging = False
        self.drag_start_pos = None
        self.drag_value = 0

    def process_mistake(self, is_mistake):
        if is_mistake:
            self.lives -= 1
            self.damage_timer = 30 
            if self.lives <= 0:
                self.lives = 0
                self.game_over = True

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.events()
            self.update()
            self.draw()

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.MOUSEBUTTONDOWN and not (self.game_over or self.game_won):
                clicked = self.grid.click(pygame.mouse.get_pos())
                if clicked:
                    r, c = clicked
                    self.grid.select(r, c)
                    if self.grid.board[r][c] != 0 and self.grid.original_board[r][c] == 0:
                        self.dragging = True
                        self.drag_start_pos = (r, c)
                        self.drag_value = self.grid.board[r][c]

            if event.type == pygame.MOUSEBUTTONUP and self.dragging:
                target = self.grid.click(pygame.mouse.get_pos())
                if target and target != self.drag_start_pos:
                    t_row, t_col = target
                    s_row, s_col = self.drag_start_pos
                    if self.grid.original_board[t_row][t_col] == 0:
                        self.grid.board[t_row][t_col], self.grid.board[s_row][s_col] = self.grid.board[s_row][s_col], self.grid.board[t_row][t_col]
                        self.process_mistake(self.grid.check_mistake(t_row, t_col) or self.grid.check_mistake(s_row, s_col))
                        self.check_win_condition()
                self.dragging = False
                self.drag_start_pos = None
                self.drag_value = 0

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.new()
                elif event.key == pygame.K_ESCAPE:
                    self.running = False
                elif self.grid.selected and not (self.game_over or self.game_won):
                    if event.key in self.key_dict:
                        self.process_mistake(self.grid.place(self.key_dict[event.key]))
                        self.check_win_condition()

    def check_win_condition(self):
        if self.grid.is_finished():
            self.game_won = True
            if self.elapsed_time < self.best_time:
                self.best_time = self.elapsed_time
                self.save_best_time(self.best_time)

    def update(self):
        if not self.game_over and not self.game_won:
            self.elapsed_time = time.time() - self.start_time
        if self.damage_timer > 0:
            self.damage_timer -= 1

    def draw(self):
        self.screen.fill(WHITE)
        
        hover_pos = self.grid.click(pygame.mouse.get_pos()) if self.dragging else None
        if self.grid:
            self.grid.draw(self.screen, self.font, self.drag_start_pos, hover_pos, self.drag_value)

        ui_y = 545 
        show_heart = self.damage_timer > 0 and (self.damage_timer % 8) < 4

        # 畫生命值
        for i in range(self.max_lives):
            if i < self.lives or (i == self.lives and show_heart):
                heart_color = (255, 50, 50)
            else:
                heart_color = (200, 200, 200) 
            heart_surface = self.heart_font.render("♥", True, heart_color)
            self.screen.blit(heart_surface, (20 + (i * 50), ui_y - 12))

        # 畫時間
        mins, secs = int(self.elapsed_time // 60), int(self.elapsed_time % 60)
        time_text = self.small_font.render(f"TIME: {mins:02d}:{secs:02d}", True, BLACK)
        self.screen.blit(time_text, (WIDTH - 160, ui_y))

        # 畫拖曳數字
        if self.dragging:
            floating_text = self.font.render(str(self.drag_value), True, DARKGREY)
            self.screen.blit(floating_text, floating_text.get_rect(center=pygame.mouse.get_pos()))

        # 畫結算畫面
        if self.game_over or self.game_won:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(150 if self.game_over else 230)
            overlay.fill(BLACK if self.game_over else WHITE)
            self.screen.blit(overlay, (0, 0))
            
            msg = "GAME OVER" if self.game_over else "YOU WIN!"
            color = (255, 0, 0) if self.game_over else (0, 180, 0)
            text_surf = self.font.render(msg, True, color)
            self.screen.blit(text_surf, text_surf.get_rect(center=(WIDTH/2, HEIGHT/2 - 50)))

            if self.game_won:
                b_min, b_sec = int(self.best_time // 60), int(self.best_time % 60)
                best_text = self.small_font.render(f"Best Time: {b_min:02d}:{b_sec:02d}", True, BLACK)
                self.screen.blit(best_text, best_text.get_rect(center=(WIDTH/2, HEIGHT/2)))
                time_text = self.small_font.render(f"Clear Time: {mins:02d}:{secs:02d}", True, BLACK)
                self.screen.blit(time_text, time_text.get_rect(center=(WIDTH/2, HEIGHT/2 + 30)))

            sub_msg = "Press 'R' to Restart" if self.game_over else "Press 'R' to Play Again"
            sub_color = WHITE if self.game_over else BLACK
            sub_surf = self.small_font.render(sub_msg, True, sub_color)
            self.screen.blit(sub_surf, sub_surf.get_rect(center=(WIDTH/2, HEIGHT/2 + (0 if self.game_over else 60))))

        pygame.display.flip()

if __name__ == "__main__":
    game = Game()
    game.start_screen()
    game.new()
    game.run()