"""종스크롤 슈팅 게임. 실행: python main.py"""
import sys

import pygame

from settings import (
    WIDTH, HEIGHT, FPS, TITLE, HIGHSCORE_FILE,
    # ------------------
    ENEMY_SPAWN_MS, ENEMY_HP_INTERVAL_MS, ENEMY_HP_GROWTH_DIVISOR,
    START_LIVES, AUGMENT_SCORE,
    # ------------------
    WHITE, YELLOW, RED, HUD_SHADE, GAME_OVER_SHADE,
)
from entities import Background, Player, Enemy
# ------------------
from effects import EXPLOSION_DELAY, Explosion, HitEffect
from augment import (
    apply_augment, create_augment_screen, get_available_augments,
    get_augment_choices, get_augment_choice,
)
# ------------------

SPAWN_ENEMY = pygame.USEREVENT + 1  # "적을 하나 만들 때가 됐다"는 타이머 이벤트
# ------------------
AUTO_FIRE = pygame.USEREVENT + 2  # 자동 공격 타이머 이벤트
# ------------------


def load_high_score():
    """HIGHSCORE_FILE 에서 최고 점수를 읽어 돌려준다."""
    # TODO(F5): 파일에서 최고 점수를 읽어 int 로 반환할 것.
    #           파일이 없거나 내용이 숫자가 아니면 0 을 반환할 것.
    try:
        with open(HIGHSCORE_FILE, "r", encoding="utf-8") as file:
            return int(file.read().strip())
    except (OSError, ValueError):
        return 0


def save_high_score(score):
    """최고 점수를 HIGHSCORE_FILE 에 저장한다."""
    # TODO(F5): score 를 파일에 저장할 것. (다음 실행 때 load_high_score() 로 읽을 수 있게)
    with open(HIGHSCORE_FILE, "w", encoding="utf-8") as file:
        file.write(str(score))


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 32)
        self.big_font = pygame.font.Font(None, 72)
        pygame.time.set_timer(SPAWN_ENEMY, ENEMY_SPAWN_MS)
        self.background = Background()
        # 밝은 배경 위에서도 글자가 보이도록 깔아 줄 반투명 어두운 막
        self.hud_shade = pygame.Surface((WIDTH, 44), pygame.SRCALPHA)
        self.hud_shade.fill(HUD_SHADE)
        self.dark_shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # 시작·게임 오버 화면용
        self.dark_shade.fill(GAME_OVER_SHADE)
        self.high_score = load_high_score()
        self.running = True
        self.on_title = True  # True 면 시작 화면, SPACE 를 누르면 False 가 되며 게임 시작
        self.reset()

    def reset(self):
        """새 판을 시작한다. 스프라이트·점수·생명을 처음 상태로 되돌린다."""
        self.all_sprites = pygame.sprite.Group()  # 화면에 그릴 모든 스프라이트
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        # ------------------
        self.effects = pygame.sprite.Group()
        # ------------------
        self.player = Player()
        self.all_sprites.add(self.player)
        self.score = 0
        # ------------------
        pygame.time.set_timer(AUTO_FIRE, self.player.atk_speed)
        self.play_time_ms = 0
        self.augments = []
        self.augment_choices = []
        self.augment_screen = None
        # ------------------
        self.lives = START_LIVES
        self.game_over = False

    # ------------------
    def choosing_augment(self):
        """선택 점수에 도달했고 획득 가능한 증강체가 남아 있는지 확인한다."""
        next_score = (len(self.augments) + 1) * AUGMENT_SCORE
        if self.game_over or self.score < next_score:
            return False
        return bool(get_available_augments(self.augments))
    # ------------------

    # ------------------
    def select_augment(self, choice):
        """증강체를 적용하고 발사 간격이 바뀌었을 때만 타이머를 갱신한다."""
        previous_interval = self.player.atk_speed
        extra_lives = apply_augment(choice, self.player)
        self.lives += extra_lives
        if self.player.atk_speed != previous_interval:
            # 증강체 획득 순서에 따른 오차를 줄이기 위해 타이머에 전달할 때만 반올림한다.
            pygame.time.set_timer(AUTO_FIRE, max(1, round(self.player.atk_speed)))
        self.augments.append(choice)
        self.augment_choices = []
        self.augment_screen = None
    # ------------------

    # ------------------
    def enemy_hp_bonus(self):
        """현재 플레이 시간에 따라 새로 등장할 적의 추가 체력을 계산한다."""
        stage = self.play_time_ms // ENEMY_HP_INTERVAL_MS
        return stage + stage ** 2 // ENEMY_HP_GROWTH_DIVISOR
    # ------------------

    # ---------------- 입력 ----------------
    def handle_events(self):
        # ------------------
        paused = self.choosing_augment()
        # ------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif self.on_title:
                self.handle_title_event(event)  # 시작 화면 입력은 여기서만 처리
            # ------------------
            elif paused and event.type in (SPAWN_ENEMY, AUTO_FIRE):
                continue  # 선택 키와 함께 들어온 타이머 이벤트도 무시한다.
            # ------------------
            elif event.type == SPAWN_ENEMY and not self.game_over:
                # ------------------
                enemy = Enemy(bonus_hp=self.enemy_hp_bonus())
                # ------------------
                self.enemies.add(enemy)
                self.all_sprites.add(enemy)
            # ------------------
            elif event.type == AUTO_FIRE and not self.game_over:
                bullets = self.player.shoot()
                self.bullets.add(*bullets)
                self.all_sprites.add(*bullets)
            # ------------------
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                # ------------------
                elif self.choosing_augment():
                    choice = get_augment_choice(event.key, self.augment_choices)
                    if choice is not None:
                        self.select_augment(choice)
                # ------------------
                # TODO(F5): 게임 오버 상태에서 R 키를 누르면 self.reset() 으로 새 판을 시작할 것.
                elif event.key == pygame.K_r and self.game_over:
                    self.reset()

    def handle_title_event(self, event):
        """시작 화면의 입력: SPACE 면 새 판 시작, ESC 면 종료. (적 생성·발사 없음)"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.on_title = False
                self.reset()
            elif event.key == pygame.K_ESCAPE:
                self.running = False

    # ---------------- 갱신 ----------------
    def update(self):
        # ------------------
        if self.choosing_augment():
            return  # 증강 선택 중에는 효과도 멈춘다.
        self.effects.update()  # 게임 종료 직전에 생긴 효과도 끝까지 재생한다.
        if self.game_over:
            return
        # ------------------

        self.background.update()
        if self.on_title:
            return  # 시작 화면에서는 배경만 흐름.

        # ------------------
        self.player.update(pygame.key.get_pressed(), self.play_time_ms)
        # ------------------
        self.bullets.update()
        self.enemies.update()

        # ------------------
        for enemy in self.enemies:
            for bullet in pygame.sprite.spritecollide(enemy, self.bullets, False):
                if bullet.hit(enemy):
                    impact = enemy.rect.clip(bullet.rect).center
                    self.effects.add(HitEffect(impact))
            if enemy.hp <= 0:
                self.effects.add(Explosion(enemy.rect, delay=EXPLOSION_DELAY))
                enemy.kill()
                self.score += enemy.score
        # ------------------

        # ------------------
        for enemy in list(self.enemies):
            collided = self.player.rect.colliderect(enemy.rect)
            if collided or enemy.rect.top > HEIGHT:
                if collided:
                    self.effects.add(Explosion(enemy.rect))
                enemy.kill()
                self.lose_life()
        # ------------------

    # ------------------
    def lose_life(self):
        if self.game_over:
            return
        self.lives -= 1
        self.player.on_damage(self.play_time_ms)
        if self.lives <= 0:
            self.end_game()
    # ------------------

    def end_game(self):
        """게임 오버 처리."""
        self.game_over = True
        # TODO(F5): 이번 점수가 최고 점수보다 높으면 self.high_score 를 바꾸고 save_high_score() 로 저장할 것.
        if self.score > self.high_score:
            self.high_score = self.score
            save_high_score(self.high_score)

    # ---------------- 그리기 ----------------
    def draw_text(self, text, font, color, **position):
        """글자를 화면에 그린다. 예: self.draw_text("Hi", self.font, WHITE, center=(240, 320))"""
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(**position))

    def draw(self):
        self.background.draw(self.screen)
        if self.on_title:
            self.draw_title()
            pygame.display.flip()
            return
        self.all_sprites.draw(self.screen)
        # ------------------
        self.effects.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw_hp_bar(self.screen)
        # ------------------
        if self.game_over:
            self.screen.blit(self.dark_shade, (0, 0))  # 게임 오버 글자가 잘 보이게
        # ------------------
        elif self.choosing_augment():
            # 화면을 처음 열 때만 뽑아 선택할 때까지 카드와 키 순서를 유지한다.
            if self.augment_screen is None:
                self.augment_choices = get_augment_choices(self.augments)
                self.augment_screen = create_augment_screen(self.augment_choices)
            self.screen.blit(self.augment_screen, (0, 0))
        # ------------------
        self.screen.blit(self.hud_shade, (0, 0))  # 점수·생명 글자 뒤 어두운 띠
        self.draw_text(f"LIVES: {self.lives}", self.font, WHITE, topright=(WIDTH - 10, 10))
        # TODO(F3): 화면 왼쪽 위에 현재 점수를 "SCORE: 120" 형태로 표시할 것.
        self.draw_text(f"SCORE: {self.score}", self.font, WHITE, topleft=(10, 10))
        if self.game_over:
            self.draw_game_over()
        pygame.display.flip()

    def draw_title(self):
        """시작 화면: 게임 이름, 플레이어 그림, 조작 안내, 깜빡이는 시작 안내."""
        cx = WIDTH // 2
        self.screen.blit(self.dark_shade, (0, 0))
        self.draw_text(TITLE, self.big_font, YELLOW, center=(cx, 150))
        self.screen.blit(self.player.image, self.player.image.get_rect(center=(cx, 270)))
        # ------------------
        controls = ("LEFT / RIGHT : Move", "R : Restart", "ESC : Quit")
        # ------------------
        for i, line in enumerate(controls):
            self.draw_text(line, self.font, WHITE, center=(cx, 370 + i * 34))
        if pygame.time.get_ticks() // 500 % 2 == 0:  # 0.5초마다 깜빡임
            self.draw_text("Press SPACE to start", self.font, YELLOW, center=(cx, 540))

    def draw_game_over(self):
        """게임 오버 화면. self.game_over 가 True 일 때 draw() 가 부른다."""
        # TODO(F4): 화면 가운데에 "GAME OVER" 와 이번 판 점수를 표시할 것.
        self.draw_text("GAME OVER", self.big_font, RED, center=(WIDTH // 2, HEIGHT // 2 - 40))
        self.draw_text(f"SCORE: {self.score}", self.font, WHITE, center=(WIDTH // 2, HEIGHT // 2 + 20))
        # TODO(F5): 최고 점수("HIGH SCORE: 300")와 재시작 안내("Press R to restart")도 표시할 것.
        self.draw_text(f"HIGH SCORE: {self.high_score}", self.font, YELLOW, center=(WIDTH // 2, HEIGHT // 2 + 60))
        self.draw_text("Press R to restart", self.font, WHITE, center=(WIDTH // 2, HEIGHT // 2 + 110))

    # ---------------- 게임 루프 ----------------
    def step(self):
        """한 프레임: 입력 → 갱신 → 그리기."""
        # ------------------
        # 입력으로 게임이 시작·재개되기 전에 직전 프레임의 플레이 시간만 누적한다.
        if not self.on_title and not self.game_over and not self.choosing_augment():
            self.play_time_ms += self.clock.get_time()
        # ------------------
        self.handle_events()
        self.update()
        self.draw()

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.step()
        pygame.quit()


if __name__ == "__main__":
    Game().run()
    sys.exit()
