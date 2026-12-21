"""게임에 나오는 것들 — Background(배경), Player(플레이어), Bullet(총알), Enemy(적)."""
import os
import random

import pygame

from settings import (
    ASSET_DIR, WIDTH, HEIGHT,
    # ------------------
    PLAYER_FRAME, BULLET_FRAME, ENEMY_TYPES,
    # ------------------
    BACKGROUND_IMAGE, CLOUDS_IMAGE, BACKGROUND_SCALE, BACKGROUND_SPEED, CLOUDS_SPEED,
    # ------------------
    PLAYER_SPEED, ATK_SPEED, ATK_DMG,
    BULLET_SPEED, BULLET_COUNT, BULLET_SIZE, BULLET_PIERCE, RED, GREEN,
    # ------------------
)

_image_cache = {}


def load_frame(name, frame=None, scale=1):
    """assets/ 의 그림 name 에서 frame=(x, y, 가로, 세로) 칸 하나를 잘라 scale로 키운다.

    frame 이 None 이면 그림 전체. 픽셀 그림이라 부드럽게 하지 않고 픽셀 그대로 키운다.
    같은 그림은 한 번만 만들어 두고 다시 쓴다. pygame.display.set_mode() 다음에 불러야 한다.
    """
    key = (name, frame, scale)
    if key not in _image_cache:
        image = pygame.image.load(os.path.join(ASSET_DIR, name)).convert_alpha()
        if frame is not None:
            image = image.subsurface(pygame.Rect(frame))
        w, h = image.get_size()
        _image_cache[key] = pygame.transform.scale(image, (w * scale, h * scale))
    return _image_cache[key]


class Background:
    """아래로 천천히 흐르는 사막 배경 + 조금 더 빨리 흐르는 구름."""

    def __init__(self):
        self.ground = load_frame(BACKGROUND_IMAGE, scale=BACKGROUND_SCALE)
        self.clouds = load_frame(CLOUDS_IMAGE, scale=BACKGROUND_SCALE)
        self.x = (WIDTH - self.ground.get_width()) // 2  # 가운데 맞춤
        self.ground_y = 0
        self.clouds_y = 0

    def update(self):
        self.ground_y = (self.ground_y + BACKGROUND_SPEED) % self.ground.get_height()
        self.clouds_y = (self.clouds_y + CLOUDS_SPEED) % (HEIGHT + self.clouds.get_height())

    def draw(self, screen):
        # 같은 그림을 위아래로 이어 붙여 끊김 없이 반복한다.
        screen.blit(self.ground, (self.x, self.ground_y))
        screen.blit(self.ground, (self.x, self.ground_y - self.ground.get_height()))
        screen.blit(self.clouds, (self.x, self.clouds_y - self.clouds.get_height()))


class Player(pygame.sprite.Sprite):
    """화면 아래쪽에서 좌우로 움직이는 플레이어 비행기."""

    def __init__(self):
        super().__init__()
        self.image = load_frame(*PLAYER_FRAME)
        self.rect = self.image.get_rect(midbottom=(WIDTH // 2, HEIGHT - 10))
        # ------------------
        self.atk_speed = ATK_SPEED  # 자동 발사 간격(ms)
        self.atk_dmg = ATK_DMG
        self.move_speed = PLAYER_SPEED
        self.homeguard_multiplier = 1
        self.homeguard_cooldown_ms = 0
        self.homeguard_ready_ms = 0
        self.bullet_count = BULLET_COUNT
        self.bullet_size = BULLET_SIZE
        self.bullet_pierce = BULLET_PIERCE
        self.crit_chance = 0.0
        self.crit_multiplier = 1
        self.distance_multiplier = None
        # ------------------

    # ------------------
    def on_damage(self, play_time_ms):
        self.homeguard_ready_ms = play_time_ms + self.homeguard_cooldown_ms
    # ------------------

    # ------------------
    def update(self, keys, play_time_ms=0):
        """매 프레임 한 번 불린다. keys 는 pygame.key.get_pressed() 의 결과."""
        speed = self.move_speed
        if play_time_ms >= self.homeguard_ready_ms:
            speed = round(speed * self.homeguard_multiplier)

        if keys[pygame.K_LEFT]:
            self.rect.x -= speed
        if keys[pygame.K_RIGHT]:
            self.rect.x += speed
        self.rect.left = max(0, self.rect.left)
        self.rect.right = min(WIDTH, self.rect.right)
    # ------------------

    def shoot(self):
        # ------------------
        """플레이어 위에 가로로 나란히 배치한 총알 목록을 돌려준다."""
        bullets = [
            Bullet(
                self.rect.centerx, self.rect.top,
                self.atk_dmg, self.bullet_size, self.bullet_pierce,
                crit_chance=self.crit_chance, crit_multiplier=self.crit_multiplier,
                distance_multiplier=self.distance_multiplier,
            )
            for _ in range(self.bullet_count)
        ]
        if len(bullets) > 1:
            width = bullets[0].rect.width
            spacing = width + self.rect.width // 4
            row_width = width + (len(bullets) - 1) * spacing
            # 화면 가장자리에서도 총알 사이의 간격을 유지한다.
            left = max(0, min(self.rect.centerx - row_width // 2, WIDTH - row_width))
            for i, bullet in enumerate(bullets):
                bullet.rect.left = left + i * spacing
        return bullets
        # ------------------


class Bullet(pygame.sprite.Sprite):
    """플레이어가 쏜 총알. 위로 날아간다."""

    # ------------------
    def __init__(
        self, x, y, damage=ATK_DMG, size=BULLET_SIZE, pierce=BULLET_PIERCE,
        *, crit_chance=0.0, crit_multiplier=1, distance_multiplier=None,
    ):
        super().__init__()
        self.damage = damage
        self.crit_chance = crit_chance
        self.crit_multiplier = crit_multiplier
        self.distance_multiplier = distance_multiplier
        self.pierce = pierce
        self.hit_enemies = set() if pierce else None
        name, frame, scale = BULLET_FRAME
        self.image = load_frame(name, frame, scale * size)
        self.rect = self.image.get_rect(midbottom=(x, y))
    # ------------------

    # ------------------
    def hit(self, enemy):
        """관통탄은 같은 적과 여러 프레임 겹쳐도 한 번만 피해를 준다."""
        if self.pierce:
            if enemy in self.hit_enemies:
                return
            self.hit_enemies.add(enemy)
        else:
            self.kill()
        damage = self.damage
        if self.crit_chance > 0 and random.random() < self.crit_chance:
            damage *= self.crit_multiplier
        if self.distance_multiplier is not None:
            damage *= self.distance_multiplier(enemy)
        enemy.hp = round(enemy.hp - damage, 2)
    # ------------------

    def update(self):
        # TODO(F2): 매 프레임 BULLET_SPEED 만큼 위로 움직이게 할 것.
        #           총알이 화면 위로 완전히 나가면 self.kill() 로 없앨 것.
        self.rect.y -= BULLET_SPEED
        if self.rect.bottom <= 0:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    # ------------------
    """화면 위에서 나타나 아래로 내려오는 적. 종류에 따라 외형과 능력치가 정해진다."""

    def __init__(self, bonus_hp=0):
        super().__init__()
        self.enemy_type = random.choice(list(ENEMY_TYPES))
        stats = ENEMY_TYPES[self.enemy_type]
        self.image = load_frame(*stats["frame"])
        x = random.randint(0, WIDTH - self.image.get_width())
        self.rect = self.image.get_rect(bottomleft=(x, 0))
        self.speed = random.randint(stats["speed_min"], stats["speed_max"])
        self.max_hp = stats["hp"] + bonus_hp
        self.hp = self.max_hp
        self.score = stats["score"]
    # ------------------

    def update(self):
        self.rect.y += self.speed

    # ------------------
    def draw_hp_bar(self, screen):
        """피격된 적 위에 남은 체력은 초록색, 잃은 체력은 붉은색으로 표시한다."""
        if self.hp == self.max_hp:
            return
        bar = pygame.Rect(self.rect.left, self.rect.top - 9, self.rect.width, 5)
        pygame.draw.rect(screen, RED, bar)
        bar.width = round(bar.width * self.hp / self.max_hp)
        pygame.draw.rect(screen, GREEN, bar)
    # ------------------
