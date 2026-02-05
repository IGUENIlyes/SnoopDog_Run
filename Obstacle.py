import pygame
import random

class Obstacle:
    def __init__(self, x, y, width, height, speed, screen_width, screen_height, image_path=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.initial_x = x
        self.speed = speed
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.image = None
        
        if image_path:
            try:
                self.image = pygame.image.load(image_path)
                self.image = pygame.transform.scale(self.image, (width, height))
            except:
                self.image = None
    
    def move(self):
        self.rect.y += self.speed
    
    def is_off_screen(self):
        return self.rect.top > self.screen_height
    
    def reset(self):
        self.rect.y = -100
        self.rect.x = self.initial_x
    
    def draw(self, screen):
        if self.image:
            screen.blit(self.image, self.rect)
        else:
            pygame.draw.rect(screen, (200, 0, 0), self.rect)
    
    def reset(self):
        self.rect.y = -self.rect.height
        self.rect.x = self.initial_x
