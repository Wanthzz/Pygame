"""게임 전체에서 쓰는 설정값(상수) 모음."""
import os

# 화면
WIDTH = 480
HEIGHT = 640
FPS = 60
TITLE = "Vertical Shooter"

# 파일 위치 (이 파일이 있는 폴더 기준)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets")
HIGHSCORE_FILE = os.path.join(BASE_DIR, "highscore.txt")

# 스프라이트 시트에서 잘라 쓸 칸: (파일, (x, y, 가로, 세로), 확대 배율)
# ------------------
PLAYER_SHEET = ("ship.png", None, 3)  # 시트 전체를 확대하면 한 칸은 48 x 72
PLAYER_COLS = 5  # 왼쪽 기울기부터 정면을 거쳐 오른쪽 기울기까지
PLAYER_ROWS = 2  # 엔진 불꽃
PLAYER_TILT_INTERVAL = 3   # 기울기가 한 단계 바뀌는 간격(프레임)
PLAYER_FLAME_INTERVAL = 6  # 엔진 불꽃이 바뀌는 간격(프레임)

# 총알 애니메이션 (파일, 프레임별 영역, 확대 배율)
BULLET_FRAMES = ("laser-bolts.png", ((6, 18, 5, 12), (20, 18, 5, 13)), 2)  # 10 x 24
BULLET_ANIMATION_INTERVAL = 4  # 총알 모양이 바뀌는 간격(프레임)
ENEMY_ANIMATION_INTERVAL = 6   # 적 모양이 바뀌는 간격(프레임)
EXPLOSION_SCALE = 1.5 # 폭발 이펙트 크기
# ------------------

# 배경 (아래로 흐르는 속도, 픽셀/프레임)
BACKGROUND_IMAGE = "desert-backgorund-looped.png"
CLOUDS_IMAGE = "clouds-transparent.png"
BACKGROUND_SCALE = 2
BACKGROUND_SPEED = 1
CLOUDS_SPEED = 2

# 플레이어
PLAYER_SPEED = 6
# ------------------
ATK_SPEED = 250  # 자동 발사 간격(ms)
ATK_DMG = 10  # 총알 한 발의 공격력
# ------------------

# 총알
BULLET_SPEED = 10
# ------------------
BULLET_COUNT = 1  # 기본 공격 한 번에 발사하는 총알 수
BULLET_SIZE = 1
BULLET_PIERCE = False
# ------------------

# ------------------
# 적 종류별 애니메이션, 체력, 이동 속도(픽셀/프레임), 처치 점수
ENEMY_TYPES = {
    "small": {
        "frames": ("enemy-small.png", ((0, 0, 16, 16), (16, 0, 16, 16)), 3),  # 48 x 48
        "hp": 20,
        "speed_min": 4,
        "speed_max": 4,
        "score": 10,
    },
    "medium": {
        "frames": ("enemy-medium.png", ((0, 0, 32, 16), (32, 0, 32, 16)), 2),  # 64 x 32
        "hp": 30,
        "speed_min": 3,
        "speed_max": 3,
        "score": 20,
    },
    "big": {
        "frames": ("enemy-big.png", ((3, 2, 26, 30), (35, 2, 26, 30)), 2),  # 52 x 60
        "hp": 50,
        "speed_min": 2,
        "speed_max": 2,
        "score": 30,
    },
}
# ------------------
ENEMY_SPAWN_MS = 700  # 몇 밀리초마다 적이 하나씩 나타나는가
# ------------------
ENEMY_HP_INTERVAL_MS = 60_000  # 실제 플레이 시간 기준 적 체력 증가 주기
ENEMY_HP_GROWTH_DIVISOR = 8  # 값이 클수록 2차항에 의한 체력 증가가 완만해진다.
# ------------------

# 게임 규칙
# ------------------
START_LIVES = 10
AUGMENT_SCORE = 120  # 증강체 선택에 필요한 점수 간격
# ------------------

# 색 (R, G, B) / 반투명 막 (R, G, B, 투명도)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 0)
RED = (230, 50, 50)
# ------------------
GREEN = (50, 220, 80)
# ------------------
HUD_SHADE = (0, 0, 0, 140)
GAME_OVER_SHADE = (0, 0, 0, 170)
