import pygame

class Player:
    def __init__(self, x, y, width, height, speed, screen_width, image_path=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.base_speed = speed
        self.screen_width = screen_width
        
        road_start = (screen_width - 470) // 2
        self.road_left = road_start - 78
        self.road_right = road_start + 542
        
        self.velocity_x = 0
        self.acceleration = 0.6
        self.deceleration = 0.4
        self.max_speed = self.base_speed
        
        self.state = "idle"
        self.previous_state = "idle"
        
        self.invincible = False
        self.invincible_timer = 0
        self.invincible_duration = 300
        
        self.animation_frames = []
        self.current_frame = 0
        self.animation_speed = 8
        self.animation_speed_running = 6
        self.animation_speed_idle = 12
        self.animation_counter = 0
        
        if image_path:
            base_path = image_path.replace(".png", "")
            animation_loaded = False
            
            for i in range(1, 5):
                try:
                    frame = pygame.image.load(f"{base_path}_run{i}.png")
                    frame = pygame.transform.scale(frame, (width, height))
                    self.animation_frames.append(frame)
                    animation_loaded = True
                except:
                    pass
            
            if not animation_loaded:
                try:
                    static_image = pygame.image.load(image_path)
                    static_image = pygame.transform.scale(static_image, (width, height))
                    self.animation_frames.append(static_image)
                except:
                    self.animation_frames = []
        
        self.image = self.animation_frames[0] if self.animation_frames else None
    
    def update_state(self, keys):
        self.previous_state = self.state
        
        if keys[pygame.K_LEFT] and keys[pygame.K_RIGHT]:
            self.state = "idle"
        elif keys[pygame.K_LEFT]:
            self.state = "run_left"
        elif keys[pygame.K_RIGHT]:
            self.state = "run_right"
        else:
            self.state = "idle"
        
        if self.state != self.previous_state:
            self.animation_counter = 0
    
    def apply_movement(self):
        if self.state == "run_left":
            self.velocity_x -= self.acceleration
            if self.velocity_x < -self.max_speed:
                self.velocity_x = -self.max_speed
        
        elif self.state == "run_right":
            self.velocity_x += self.acceleration
            if self.velocity_x > self.max_speed:
                self.velocity_x = self.max_speed
        
        else:
            if self.velocity_x > 0:
                self.velocity_x -= self.deceleration
                if self.velocity_x < 0:
                    self.velocity_x = 0
            elif self.velocity_x < 0:
                self.velocity_x += self.deceleration
                if self.velocity_x > 0:
                    self.velocity_x = 0
        
        new_x = self.rect.x + self.velocity_x
        
        if new_x < self.road_left:
            new_x = self.road_left
            self.velocity_x = 0
        elif new_x + self.rect.width > self.road_right:
            new_x = self.road_right - self.rect.width
            self.velocity_x = 0
        
        self.rect.x = new_x
    
    def update_animation(self):
        if len(self.animation_frames) <= 1:
            return
        
        if self.state == "idle":
            current_anim_speed = self.animation_speed_idle
            if abs(self.velocity_x) < 0.1:
                current_anim_speed = self.animation_speed_idle * 2
        else:
            current_anim_speed = self.animation_speed_running
            speed_factor = abs(self.velocity_x) / self.max_speed
            current_anim_speed = int(self.animation_speed_running / (0.5 + speed_factor * 0.5))
        
        self.animation_counter += 1
        
        if self.animation_counter >= current_anim_speed:
            self.animation_counter = 0
            self.current_frame = (self.current_frame + 1) % len(self.animation_frames)
            self.image = self.animation_frames[self.current_frame]
    
    def move(self):
        keys = pygame.key.get_pressed()
        
        self.update_state(keys)
        self.apply_movement()
        self.update_animation()
        
        if self.invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False
                self.invincible_timer = 0
    
    def get_state(self):
        return self.state
    
    def is_moving(self):
        return abs(self.velocity_x) > 0.1
    
    def activate_invincibility(self):
        self.invincible = True
        self.invincible_timer = self.invincible_duration
    
    def draw(self, screen):
        if self.image:
            screen.blit(self.image, self.rect)
        else:
            pygame.draw.rect(screen, (0, 200, 0), self.rect)
        
        if self.invincible:
            blink_speed = 10
            if (self.invincible_timer // blink_speed) % 2 == 0:
                pygame.draw.rect(screen, (0, 255, 255), self.rect, 3)
    
    def reset_position(self, x, y):
        self.rect.x = x
        self.rect.y = y
