import pygame
import random

class Collectible:
    def __init__(self, x, y, width, height, speed, screen_width, screen_height, image_path=None, points=10):
        self.rect = pygame.Rect(x, y, width, height)
        self.initial_x = x
        self.speed = speed
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.image = None
        self.collected = False  # Pour savoir si le collectible a été ramassé
        self.points = points  # Nombre de points donnés par ce collectible
        self.pulse_counter = 0  # Pour l'animation de pulsation
        
        # Charger l'image du collectible
        if image_path:
            try:
                self.image = pygame.image.load(image_path)
                self.image = pygame.transform.scale(self.image, (width, height))
            except:
                self.image = None
    
    def move(self):
        """Fait descendre le collectible (Snoop monte, collectibles descendent)"""
        self.rect.y += self.speed
        self.pulse_counter += 0.1  # Incrémenter pour l'animation
    
    def is_off_screen(self):
        """Vérifie si le collectible est sorti de l'écran par le bas"""
        return self.rect.top > self.screen_height
    
    def draw(self, screen):
        """Dessine le collectible s'il n'a pas été collecté avec effet lumineux"""
        if not self.collected:  # Effet de pulsation
            import math
            pulse = abs(math.sin(self.pulse_counter)) * 6 + 10  # Varie entre 10 et 16 (réduit)
            
            if self.image:
                # Créer un effet de lueur autour du collectible
                glow_surface = pygame.Surface((self.rect.width + int(pulse) * 2, 
                                              self.rect.height + int(pulse) * 2), pygame.SRCALPHA)
                
                # Plusieurs cercles pour l'effet de lueur avec pulsation
                glow_size = self.rect.width + int(pulse) * 2
                for i in range(3):
                    alpha = int(35 - (i * 10) + abs(math.sin(self.pulse_counter)) * 18)  # Alpha réduit (35-53)
                    size = glow_size - (i * 6)
                    if self.points >= 50:  # Smoking - lueur dorée très intense
                        color = (255, 255, 100, min(alpha, 255))
                    elif self.points >= 20:  # Micro - lueur dorée intense
                        color = (255, 215, 0, min(alpha, 255))
                    else:  # Autres collectibles - lueur violette
                        color = (200, 100, 255, min(alpha, 255))
                    pygame.draw.circle(glow_surface, color, 
                                     (glow_surface.get_width() // 2, glow_surface.get_height() // 2), 
                                     size // 2)
                
                # Dessiner la lueur puis l'image
                screen.blit(glow_surface, (self.rect.x - int(pulse), self.rect.y - int(pulse)))
                screen.blit(self.image, self.rect)
            else:
                # Si pas d'image, dessiner un cercle doré avec lueur
                glow_surface = pygame.Surface((self.rect.width + int(pulse) * 2, 
                                              self.rect.height + int(pulse) * 2), pygame.SRCALPHA)
                for i in range(3):
                    alpha = int(35 - (i * 10) + abs(math.sin(self.pulse_counter)) * 18)  # Alpha réduit
                    if self.points >= 50:  # Smoking - lueur dorée très brillante
                        color = (255, 255, 100, min(alpha, 255))
                    else:  # Lueur dorée classique
                        color = (255, 215, 0, min(alpha, 255))
                    pygame.draw.circle(glow_surface, color, 
                                     (glow_surface.get_width() // 2, glow_surface.get_height() // 2), 
                                     (self.rect.width + int(pulse) - i * 3) // 2)
                screen.blit(glow_surface, (self.rect.x - int(pulse), self.rect.y - int(pulse)))
                pygame.draw.circle(screen, (255, 215, 0), self.rect.center, self.rect.width // 2)
    
    def reset(self):
        """Repositionne le collectible en haut de l'écran"""
        self.rect.y = -self.rect.height
        self.rect.x = self.initial_x
        self.collected = False  # Le collectible redevient disponible
    
    def collect(self):
        """Marque le collectible comme collecté"""
        self.collected = True
