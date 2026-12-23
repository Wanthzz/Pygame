# ------------------
"""증강체 선택지와 효과, 숫자 키 입력, 선택 화면 그리기."""
import random

import pygame

from settings import WIDTH, HEIGHT, WHITE


# 왼쪽부터 각 카드를 선택하는 숫자 키와 키패드 키
CHOICE_KEYS = (
    (pygame.K_1, pygame.K_KP1),
    (pygame.K_2, pygame.K_KP2),
    (pygame.K_3, pygame.K_KP3),
)


# 간지럼 괴물
def _tickle_monster(player):
    player.atk_dmg *= 0.3
    player.atk_speed /= 3


# 양손잡이
def _dual_wield(player):
    player.bullet_count += 1
    player.atk_speed /= 1.1


# 묵직한 한 방
def _big_shot(player):
    player.atk_speed /= 0.30
    player.atk_dmg *= 2
    player.bullet_size *= 4.5
    player.bullet_pierce = True


# 민병대
def _homeguard(player):
    player.homeguard_multiplier = 1.5
    player.homeguard_cooldown_ms = 6000


# 치명적인 공격
def _its_critical(player):
    player.crit_chance = 0.5
    player.crit_multiplier = 2


# 아티스트 보호
def _hands_off_the_talent(player):
    player_rect = player.rect

    def distance_multiplier(enemy):
        distance = pygame.Vector2(player_rect.center).distance_to(enemy.rect.center)
        return 1 + min(distance // 5, 100) / 100

    player.distance_multiplier = distance_multiplier


# 능력치 더하기 능력치 더하기 능력치!
def _stats_on_stats_on_stats(player):
    player.atk_dmg *= 1 + random.randint(10, 30) / 100
    player.atk_speed /= 1 + random.randint(10, 30) / 100
    extra_lives = random.randint(1, 3)
    player.move_speed += random.randint(1, 2)
    return extra_lives


AUGMENTS = {
    "간지럼 괴물": {
        "description": "공격력이 70% 감소합니다. 공격 속도가 200% 증가합니다. 묵직한 한 방을 획득할 수 없습니다.",
        "effect": _tickle_monster,
    },
    "양손잡이": {
        "description": "기본 공격 시 추가 투사체를 발사합니다. 공격 속도가 10% 증가합니다.",
        "effect": _dual_wield,
    },
    "묵직한 한 방": {
        "description": "공격 속도가 70% 감소합니다. 공격력이 100% 증가합니다. 총알의 크기가 커지며 적을 관통합니다. 간지럼 괴물을 획득할 수 없습니다.",
        "effect": _big_shot,
    },
    "민병대": {
        "description": "이동 속도가 50% 증가합니다. 피해를 입은 후 6초 동안은 효과가 멈춥니다.",
        "effect": _homeguard,
    },
    "치명적인 공격": {
        "description": "50% 확률로 200%의 피해를 입힙니다.",
        "effect": _its_critical,
    },
    "아티스트 보호": {
        "description": "적과의 거리가 멀수록 높은 피해를 입힙니다.",
        "effect": _hands_off_the_talent,
    },
    "능력치 더하기 능력치 더하기 능력치!": {
        "description": "공격력, 공격 속도, 생명, 이동 속도가 무작위로 증가합니다.",
        "effect": _stats_on_stats_on_stats,
    },
}

KOREAN_FONTS = "malgungothic,applegothic,notosanscjkkr,notosanskr,nanumgothic,gulim"
CARD_WIDTH = 142
CARD_SHADOW = (35, 101, 181)
CARD_BLUE = (79, 180, 255)
CARD_LIGHT_BLUE = (186, 225, 255)
INK = (13, 12, 33)


def _build_exclusions(*groups):
    """모든 증강체는 자기 자신을 제외하고, 같은 그룹의 증강체도 서로 제외한다."""
    exclusions = {name: {name} for name in AUGMENTS}
    for group in groups:
        for name in group:
            exclusions[name].update(group)
    return exclusions


EXCLUSIVE_AUGMENTS = _build_exclusions(
    {"묵직한 한 방", "간지럼 괴물"},
)


def get_available_augments(owned):
    """이번 판에 획득한 증강체들의 제외 규칙을 모두 적용한다."""
    excluded = set()
    for name in owned:
        excluded.update(EXCLUSIVE_AUGMENTS[name])
    return [name for name in AUGMENTS if name not in excluded]


def get_augment_choices(owned):
    """획득 가능한 증강체 중 선택 키 개수만큼 중복 없이 뽑는다."""
    remaining = get_available_augments(owned)
    return random.sample(remaining, min(len(remaining), len(CHOICE_KEYS)))


def get_augment_choice(key, choices):
    """현재 화면에 표시된 순서대로 숫자 키를 연결한다."""
    for name, keys in zip(choices, CHOICE_KEYS):
        if key in keys:
            return name
    return None


def apply_augment(name, player):
    """증강체 효과를 적용하고 추가로 얻은 생명 수를 반환한다."""
    effect = AUGMENTS[name].get("effect")
    if effect is None:
        return 0
    return effect(player) or 0


def _text(screen, text, font, center, color):
    label = font.render(text, True, color)
    screen.blit(label, label.get_rect(center=center))


def _wrap_text(text, font):
    """카드 폭에 맞춰 이름과 설명을 어절 단위로 나눈다."""
    lines = []
    line = ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if line and (line.endswith(".") or font.size(candidate)[0] > CARD_WIDTH - 16):
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines


def _box(screen, rect, color, cut=6):
    """모서리를 계단 모양으로 깎은 픽셀 아트 상자."""
    pygame.draw.rect(screen, color, rect.inflate(-2 * cut, 0))
    pygame.draw.rect(screen, color, rect.inflate(0, -2 * cut))
    pygame.draw.rect(screen, color, rect.inflate(-cut, -cut))


def _draw_card(screen, card):
    _box(screen, card.inflate(6, 6).move(0, 3), INK)
    _box(screen, card, CARD_SHADOW)
    _box(screen, card.move(0, -4), CARD_BLUE)
    _box(screen, card.inflate(-6, -6).move(0, -4), (20, 30, 55))


def create_augment_screen(choices):
    """이번 선택지의 카드만 그려 화면 중앙에 배치한다."""
    screen = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    screen.fill((9, 8, 27, 190))
    title_font = pygame.font.Font(None, 48)
    name_font = pygame.font.SysFont(KOREAN_FONTS, 19, bold=True)
    description_font = pygame.font.SysFont(KOREAN_FONTS, 15)
    number_font = pygame.font.Font(None, 32)
    cards = [
        (_wrap_text(name, name_font), _wrap_text(AUGMENTS[name]["description"], description_font))
        for name in choices
    ]
    name_height = name_font.get_linesize()
    name_rows = max(len(names) for names, _ in cards)
    extra_height = (name_rows - 1) * name_height
    line_height = description_font.get_linesize() + 2
    card_height = 96 + extra_height + max(len(lines) for _, lines in cards) * line_height
    cx, cy = WIDTH // 2, HEIGHT // 2
    title_y = cy - card_height // 2 - 50
    _text(screen, "CHOOSE AN AUGMENT", title_font, (cx, title_y + 4), INK)
    _text(screen, "CHOOSE AN AUGMENT", title_font, (cx, title_y), WHITE)
    spacing = CARD_WIDTH + 10
    first_x = cx - (len(cards) - 1) * spacing // 2
    for number, (names, lines) in enumerate(cards, 1):
        x = first_x + (number - 1) * spacing
        card = pygame.Rect(0, 0, CARD_WIDTH, card_height)
        card.center = (x, cy)
        _draw_card(screen, card)
        y = card.top + 23 + (name_rows - len(names)) * name_height // 2
        for line in names:
            _text(screen, line, name_font, (x, y), CARD_LIGHT_BLUE)
            y += name_height
        y = cy - 4 + extra_height // 2 - (len(lines) - 1) * line_height // 2
        for line in lines:
            _text(screen, line, description_font, (x, y), WHITE)
            y += line_height
        _text(screen, f"[{number}]", number_font, (x, card.bottom - 29), CARD_BLUE)
    return screen
# ------------------
