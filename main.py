import pygame
import random
from Player import Player
from Obstacle import Obstacle
from Collectible import Collectible
from FloatingText import FloatingText

pygame.init()
pygame.mixer.init()

pygame.mixer.music.load("assets/background_music.wav" "")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

try:
    tile_collectible_sound = pygame.mixer.Sound("assets/tile_collectible_music.wav")
    tile_collectible_sound.set_volume(0.6)
except:
    tile_collectible_sound = None

try:
    cigarette_sound = pygame.mixer.Sound("assets/cigarette_sound.wav")
    cigarette_sound.set_volume(1.0)
except:
    cigarette_sound = None

try:
    micro_sound = pygame.mixer.Sound("assets/micro_sound.wav")
    micro_sound.set_volume(1.0)
except:
    micro_sound = None

try:
    game_over_sound = pygame.mixer.Sound("assets/game_over.mp3")
    game_over_sound.set_volume(0.7)
except:
    game_over_sound = None

try:
    snoop_power_sound = pygame.mixer.Sound("assets/snoop_power.wav")
    snoop_power_sound.set_volume(0.8)
except:
    snoop_power_sound = None


WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🌴 Snoop Run - West Coast Edition 🌴")

clock = pygame.time.Clock()

try:
    background = pygame.image.load("assets/background.png").convert()
    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
except:
    background = pygame.Surface((WIDTH, HEIGHT))
    background.fill((30, 30, 30))

bg_y = 0
bg_speed = 3
bg_speed_base = 3

player = Player(300, 400, 70, 130, 6, WIDTH, "assets/snoop.png")


obstacle_images = [
    "assets/obstacle1.png",
    "assets/obstacle2.png",
    "assets/obstacle3.png",
    "assets/obstacle4.png",
    "assets/obstacle5.png",
    "assets/obstacle6.png",
    "assets/obstacle7.png"
]

def check_collision_with_obstacles(test_rect, obstacles, ignore_obstacle=None):
    for obs in obstacles:
        if obs == ignore_obstacle:
            continue
    
        if test_rect.colliderect(obs.rect):
            return True
    return False

def get_safe_position(existing_obstacles, test_y=-60, min_distance=100):
    road_start = (WIDTH - 470) // 2
    road_left = road_start - 78
    road_right = road_start + 542
    max_attempts = 50
    
    for _ in range(max_attempts):
        x = random.randint(road_left, road_right - 60)
        test_rect = pygame.Rect(x, test_y, 60, 60)
        test_rect_inflated = test_rect.inflate(min_distance, min_distance)
        
        if not check_collision_with_obstacles(test_rect_inflated, existing_obstacles):
            return x
    
    return random.randint(road_left, road_right - 60)

GLOW_RADIUS = 60
SAFETY_MARGIN = 100
MAX_SPAWN_ATTEMPTS = 150

def is_valid_spawn(new_x, new_y, existing_collectibles, obstacles_list, glow_radius=GLOW_RADIUS, safety_margin=SAFETY_MARGIN):
    for collectible in existing_collectibles:
        dx = new_x - collectible.rect.centerx
        dy = new_y - collectible.rect.centery
        distance = (dx * dx + dy * dy) ** 0.5
        
        min_required_distance = (glow_radius * 2) + safety_margin
        
        if distance < min_required_distance:
            return False
    
    for obstacle in obstacles_list:
        dx = new_x - obstacle.rect.centerx
        dy = new_y - obstacle.rect.centery
        distance = (dx * dx + dy * dy) ** 0.5
        
        min_required_distance = glow_radius + 40 + safety_margin
        
        if distance < min_required_distance:
            return False
    
    return True

def spawn_collectible(existing_collectibles, obstacles_list, y_position, glow_radius=GLOW_RADIUS, safety_margin=SAFETY_MARGIN):
    road_start = (WIDTH - 470) // 2
    road_left = road_start - 78
    road_right = road_start + 542
    
    for attempt in range(MAX_SPAWN_ATTEMPTS):
        x = random.randint(road_left, road_right - 40)
        
        if is_valid_spawn(x, y_position, existing_collectibles, obstacles_list, glow_radius, safety_margin):
            return x
    
    return None

obstacles = []
for i in range(7):
    x = get_safe_position(obstacles)
    y = -60 - (i * random.randint(120, 200))
    speed = random.randint(2, 4)
    random_image = random.choice(obstacle_images)
    obstacles.append(Obstacle(x, y, 60, 60, speed, WIDTH, HEIGHT, random_image))

collectibles = []
for i in range(2):
    y = -100 - (i * random.randint(400, 600))
    x = spawn_collectible(collectibles, obstacles, y)
    
    if x is None:
        road_start = (WIDTH - 470) // 2
        x = road_start + random.randint(0, 400)
    
    speed = 3
    collectibles.append(Collectible(x, y, 40, 40, speed, WIDTH, HEIGHT, "assets/tile_collectible.png"))

for i in range(1):
    y = -500 - (i * random.randint(400, 600))
    x = spawn_collectible(collectibles, obstacles, y)
    
    if x is None:
        road_start = (WIDTH - 470) // 2
        x = road_start + random.randint(0, 400)
    
    speed = 3
    collectibles.append(Collectible(x, y, 40, 40, speed, WIDTH, HEIGHT, "assets/microphone.png", points=20))

y_smoking = -1000
x_smoking = spawn_collectible(collectibles, obstacles, y_smoking)
if x_smoking is None:
    x_smoking = random.randint(300, 500)
smoking_collectible = Collectible(x_smoking, y_smoking, 40, 40, 3, WIDTH, HEIGHT, "assets/smoking.png", points=50)
collectibles.append(smoking_collectible)

for i in range(1):
    y = -300 - (i * random.randint(500, 700))
    x = spawn_collectible(collectibles, obstacles, y)
    
    if x is None:
        road_start = (WIDTH - 470) // 2
        x = road_start + random.randint(0, 400)
    
    speed = 3
    collectibles.append(Collectible(x, y, 40, 40, speed, WIDTH, HEIGHT, "assets/cigarette.png", points=15))

floating_texts = []

score = 0
font = pygame.font.SysFont(None, 36)

coins_collected = 0
cigarettes_collected = 0
micros_collected = 0

super_power_active = False
super_power_timer = 0

game_over = False
paused = False

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                paused = not paused
                if paused:
                    pygame.mixer.music.pause()
                else:
                    pygame.mixer.music.unpause()
        
        if game_over and event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            
            try_again_rect = pygame.Rect(WIDTH // 2 - 150, 400, 300, 60)
            if try_again_rect.collidepoint(mouse_pos):
                game_over = False
                paused = False
                score = 0
                coins_collected = 0
                cigarettes_collected = 0
                micros_collected = 0
                
                super_power_active = False
                super_power_timer = 0
                
                bg_speed = bg_speed_base
                
                player.rect.x = 300
                player.rect.y = 400
                player.velocity_x = 0
                player.invincible = False
                player.invincible_timer = 0
                
                for i, obs in enumerate(obstacles):
                    x = get_safe_position([o for o in obstacles if o != obs])
                    y = -60 - (i * random.randint(120, 200))
                    obs.rect.x = x
                    obs.rect.y = y
                    obs.initial_x = x
                    obs.speed = random.randint(2, 4)
                
                repositioned_collectibles = []
                for collectible in collectibles:
                    collectible.collected = False
                    
                    if collectible.points == 50:
                        new_y = -1000
                    elif collectible.points == 20:
                        new_y = -random.randint(500, 700)
                    elif collectible.points == 15:
                        new_y = -random.randint(300, 600)
                    else:
                        new_y = -random.randint(100, 400)
                    
                    new_x = spawn_collectible(repositioned_collectibles, obstacles, new_y)
                    
                    if new_x is None:
                        road_start = (WIDTH - 470) // 2
                        new_x = road_start + random.randint(0, 400)
                    
                    collectible.rect.x = new_x
                    collectible.rect.y = new_y
                    collectible.initial_x = new_x
                    
                    repositioned_collectibles.append(collectible)
                
                floating_texts.clear()
                
                pygame.mixer.music.unpause()
            
            exit_rect = pygame.Rect(WIDTH // 2 - 150, 480, 300, 60)
            if exit_rect.collidepoint(mouse_pos):
                running = False
        
        if paused and event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            
            continue_rect = pygame.Rect(WIDTH // 2 - 150, 300, 300, 60)
            if continue_rect.collidepoint(mouse_pos):
                paused = False
                pygame.mixer.music.unpause()
            
            exit_rect = pygame.Rect(WIDTH // 2 - 150, 380, 300, 60)
            if exit_rect.collidepoint(mouse_pos):
                running = False

    if not game_over and not paused:
        player.move()

        if score >= 100:
            speed_multiplier = 1 + ((score - 100) * 0.0006)
            speed_multiplier = min(speed_multiplier, 2.5)
            bg_speed = bg_speed_base * speed_multiplier
        else:
            bg_speed = bg_speed_base

        bg_y += bg_speed
        if bg_y >= HEIGHT:
            bg_y = 0

        for obstacle in obstacles:
            obstacle.move()
            if obstacle.is_off_screen():
                new_x = get_safe_position([obs for obs in obstacles if obs != obstacle], test_y=-60, min_distance=80)
                obstacle.rect.x = new_x
                obstacle.initial_x = new_x
                obstacle.reset()
                base_speed = random.randint(2, 4)
                if score >= 100:
                    speed_multiplier = 1 + ((score - 100) * 0.0006)
                    speed_multiplier = min(speed_multiplier, 2.5)
                    obstacle.speed = base_speed * speed_multiplier
                else:
                    obstacle.speed = base_speed
                
                try:
                    new_image = pygame.image.load(random.choice(obstacle_images))
                    obstacle.image = pygame.transform.scale(new_image, (60, 60))
                except:
                    pass
                score += 1

            if not player.invincible:
                player_hitbox = player.rect.inflate(-30, -40)
                obstacle_hitbox = obstacle.rect.inflate(-25, -25)
                
                if player_hitbox.colliderect(obstacle_hitbox):
                    game_over = True
                    pygame.mixer.music.pause()
                    if snoop_power_sound:
                        snoop_power_sound.stop()
                    if game_over_sound:
                        game_over_sound.play()
        
        for i, obs1 in enumerate(obstacles):
            for obs2 in obstacles[i+1:]:
                if obs1.rect.colliderect(obs2.rect):
                    overlap_y = min(obs1.rect.bottom, obs2.rect.bottom) - max(obs1.rect.top, obs2.rect.top)
                    if overlap_y > 0:
                        if obs1.rect.y < obs2.rect.y:
                            obs2.rect.y += 2
                        else:
                            obs1.rect.y += 2

        for collectible in collectibles:
            collectible.move()
            
            if collectible.is_off_screen():
                if collectible.points == 50:
                    if random.random() < 0.15:
                        new_y = -random.randint(1000, 1500)
                        new_x = spawn_collectible([c for c in collectibles if c != collectible], obstacles, new_y)
                        
                        if new_x is None:
                            road_start = (WIDTH - 470) // 2
                            new_x = road_start + random.randint(0, 400)
                        
                        collectible.rect.x = new_x
                        collectible.initial_x = collectible.rect.x
                        collectible.rect.y = new_y
                        collectible.collected = False
                    else:
                        collectible.rect.y = -2000
                else:
                    new_y = -random.randint(100, 300)
                    new_x = spawn_collectible([c for c in collectibles if c != collectible], obstacles, new_y)
                    
                    if new_x is None:
                        road_start = (WIDTH - 470) // 2
                        new_x = road_start + random.randint(0, 400)
                    
                    collectible.rect.x = new_x
                    collectible.initial_x = collectible.rect.x
                    collectible.reset()
            
            if not collectible.collected and player.rect.colliderect(collectible.rect):
                if collectible.points >= 50:
                    text_color = (255, 255, 100)
                elif collectible.points >= 20:
                    text_color = (255, 215, 0)
                    micros_collected += 1
                    if micro_sound:
                        micro_sound.play()
                elif collectible.points == 15:
                    text_color = (255, 80, 80)
                    cigarettes_collected += 1
                    if cigarette_sound:
                        cigarette_sound.play()
                else:
                    text_color = (200, 100, 255)
                    coins_collected += 1
                    if tile_collectible_sound:
                        tile_collectible_sound.play()
                floating_text = FloatingText(collectible.rect.centerx, collectible.rect.centery, 
                                            f"+{collectible.points}", text_color)
                floating_texts.append(floating_text)
                
                collectible.collect()
                score += collectible.points
                
                if collectible.points == 50:
                    player.activate_invincibility()
                    
                    floating_text_power = FloatingText(WIDTH // 2, HEIGHT // 3, 
                                                       "SUPER POWER!", (255, 255, 0))
                    floating_texts.append(floating_text_power)
                    
                    pygame.mixer.music.pause()
                    if snoop_power_sound:
                        snoop_power_sound.play()
                    
                    super_power_active = True
                    super_power_timer = 300  # 5 secondes * 60 FPS

        # Mettre à jour et dessiner les textes flottants
        for text in floating_texts[:]:
            text.update()
            if not text.is_alive():
                floating_texts.remove(text)
        
        # Gérer le timer du Super Power
        if super_power_active:
            super_power_timer -= 1
            if super_power_timer <= 0:
                # Fin du super power : arrêter snoop_power et relancer la musique de fond
                super_power_active = False
                if snoop_power_sound:
                    snoop_power_sound.stop()
                pygame.mixer.music.unpause()

    
    screen.blit(background, (0, bg_y))
    screen.blit(background, (0, bg_y - HEIGHT))

    player.draw(screen)
    
    # Dessiner tous les collectibles (avant les obstacles pour qu'ils soient en arrière-plan)
    for collectible in collectibles:
        collectible.draw(screen)
    
    for obstacle in obstacles:
        obstacle.draw(screen)

    for text in floating_texts:
        text.draw(screen)

    score_font = pygame.font.SysFont('Arial Black', 42, bold=True)
    score_shadow = score_font.render(f"Score: {score}", True, (0, 0, 0))
    score_text = score_font.render(f"Score: {score}", True, (255, 215, 0))
    screen.blit(score_shadow, (12, 12))
    screen.blit(score_text, (10, 10))
    
    west_font = pygame.font.SysFont('Arial', 24, bold=True)
    west_text = west_font.render("WEST COAST", True, (255, 100, 200))
    screen.blit(west_text, (WIDTH - 180, 15))

    if paused:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        pause_title_font = pygame.font.SysFont('Arial Black', 80, bold=True)
        pause_title_shadow = pause_title_font.render("PAUSE", True, (0, 0, 0))
        pause_title_text = pause_title_font.render("PAUSE", True, (255, 215, 0))
        pause_title_rect = pause_title_text.get_rect(center=(WIDTH // 2, 120))
        screen.blit(pause_title_shadow, (pause_title_rect.x + 3, pause_title_rect.y + 3))
        screen.blit(pause_title_text, pause_title_rect)
        
        pause_score_font = pygame.font.SysFont('Arial', 42, bold=True)
        pause_score_text = pause_score_font.render(f"Score: {score}", True, (255, 255, 255))
        pause_score_rect = pause_score_text.get_rect(center=(WIDTH // 2, 210))
        screen.blit(pause_score_text, pause_score_rect)
        
        button_font = pygame.font.SysFont('Arial Black', 32, bold=True)
        mouse_pos = pygame.mouse.get_pos()
        
        continue_rect = pygame.Rect(WIDTH // 2 - 150, 300, 300, 60)
        continue_hover = continue_rect.collidepoint(mouse_pos)
        
        if continue_hover:
            pygame.draw.rect(screen, (100, 255, 100), continue_rect, border_radius=10)
            pygame.draw.rect(screen, (255, 255, 255), continue_rect, 3, border_radius=10)
        else:
            pygame.draw.rect(screen, (50, 200, 50), continue_rect, border_radius=10)
            pygame.draw.rect(screen, (200, 200, 200), continue_rect, 2, border_radius=10)
        
        continue_text = button_font.render("Continue", True, (255, 255, 255))
        continue_text_rect = continue_text.get_rect(center=continue_rect.center)
        screen.blit(continue_text, continue_text_rect)
        
        exit_rect = pygame.Rect(WIDTH // 2 - 150, 380, 300, 60)
        exit_hover = exit_rect.collidepoint(mouse_pos)
        
        if exit_hover:
            pygame.draw.rect(screen, (255, 100, 100), exit_rect, border_radius=10)
            pygame.draw.rect(screen, (255, 255, 255), exit_rect, 3, border_radius=10)
        else:
            pygame.draw.rect(screen, (200, 50, 50), exit_rect, border_radius=10)
            pygame.draw.rect(screen, (200, 200, 200), exit_rect, 2, border_radius=10)
        
        exit_text = button_font.render("Exit", True, (255, 255, 255))
        exit_text_rect = exit_text.get_rect(center=exit_rect.center)
        screen.blit(exit_text, exit_text_rect)

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        title_font = pygame.font.SysFont('Arial Black', 80, bold=True)
        title_shadow = title_font.render("GAME OVER", True, (0, 0, 0))
        title_text = title_font.render("GAME OVER", True, (255, 50, 50))
        title_rect = title_text.get_rect(center=(WIDTH // 2, 80))
        screen.blit(title_shadow, (title_rect.x + 3, title_rect.y + 3))
        screen.blit(title_text, title_rect)
        
        final_score_font = pygame.font.SysFont('Arial', 36, bold=True)
        final_score_text = final_score_font.render(f"Score Final: {score}", True, (255, 215, 0))
        final_score_rect = final_score_text.get_rect(center=(WIDTH // 2, 160))
        screen.blit(final_score_text, final_score_rect)
        
        stats_font = pygame.font.SysFont('Arial', 28, bold=True)
        stats_title = stats_font.render("Objets Collectés:", True, (200, 200, 255))
        stats_title_rect = stats_title.get_rect(center=(WIDTH // 2, 220))
        screen.blit(stats_title, stats_title_rect)
        
        coins_text = stats_font.render(f"🪙 Pièces: {coins_collected}", True, (255, 215, 0))
        coins_rect = coins_text.get_rect(center=(WIDTH // 2, 260))
        screen.blit(coins_text, coins_rect)
        
        cigarettes_text = stats_font.render(f"🚬 Cigarettes: {cigarettes_collected}", True, (255, 100, 100))
        cigarettes_rect = cigarettes_text.get_rect(center=(WIDTH // 2, 295))
        screen.blit(cigarettes_text, cigarettes_rect)
        
        micros_text = stats_font.render(f"🎤 Micros: {micros_collected}", True, (150, 200, 255))
        micros_rect = micros_text.get_rect(center=(WIDTH // 2, 330))
        screen.blit(micros_text, micros_rect)
        
        button_font = pygame.font.SysFont('Arial Black', 32, bold=True)
        mouse_pos = pygame.mouse.get_pos()
        
        try_again_rect = pygame.Rect(WIDTH // 2 - 150, 400, 300, 60)
        try_again_hover = try_again_rect.collidepoint(mouse_pos)
        
        if try_again_hover:
            pygame.draw.rect(screen, (100, 255, 100), try_again_rect, border_radius=10)
            pygame.draw.rect(screen, (255, 255, 255), try_again_rect, 3, border_radius=10)
        else:
            pygame.draw.rect(screen, (50, 200, 50), try_again_rect, border_radius=10)
            pygame.draw.rect(screen, (200, 200, 200), try_again_rect, 2, border_radius=10)
        
        try_again_text = button_font.render("Try Again", True, (255, 255, 255))
        try_again_text_rect = try_again_text.get_rect(center=try_again_rect.center)
        screen.blit(try_again_text, try_again_text_rect)
        
        exit_rect = pygame.Rect(WIDTH // 2 - 150, 480, 300, 60)
        exit_hover = exit_rect.collidepoint(mouse_pos)
        
        if exit_hover:
            pygame.draw.rect(screen, (255, 100, 100), exit_rect, border_radius=10)
            pygame.draw.rect(screen, (255, 255, 255), exit_rect, 3, border_radius=10)
        else:
            pygame.draw.rect(screen, (200, 50, 50), exit_rect, border_radius=10)
            pygame.draw.rect(screen, (200, 200, 200), exit_rect, 2, border_radius=10)
        
        exit_text = button_font.render("Exit", True, (255, 255, 255))
        exit_text_rect = exit_text.get_rect(center=exit_rect.center)
        screen.blit(exit_text, exit_text_rect)

    pygame.display.update()

pygame.quit()
