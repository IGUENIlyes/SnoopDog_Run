import pygame

class FloatingText:
    """Texte flottant animé pour afficher les points gagnés"""
    
    def __init__(self, x, y, text, color=(255, 215, 0)):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.alpha = 255  # Opacité
        self.lifetime = 60  # Durée de vie en frames (1 seconde à 60 FPS)
        self.speed = 2  # Vitesse de montée
        self.font = pygame.font.SysFont('Arial Black', 32, bold=True)
        
    def update(self):
        """Met à jour la position et l'opacité du texte"""
        self.y -= self.speed  # Monte vers le haut
        self.lifetime -= 1
        # Fade out progressif
        self.alpha = max(0, int(255 * (self.lifetime / 60)))
        
    def is_alive(self):
        """Vérifie si le texte est encore visible"""
        return self.lifetime > 0
    
    def draw(self, screen):
        """Dessine le texte avec effet d'ombre et opacité"""
        if self.is_alive():
            # Créer le texte avec opacité
            text_surface = self.font.render(self.text, True, self.color)
            text_surface.set_alpha(self.alpha)
            
            # Ombre pour effet professionnel
            shadow_surface = self.font.render(self.text, True, (0, 0, 0))
            shadow_surface.set_alpha(self.alpha // 2)
            
            # Position centrée sur le collectible
            text_rect = text_surface.get_rect(center=(self.x, self.y))
            shadow_rect = shadow_surface.get_rect(center=(self.x + 2, self.y + 2))
            
            # Dessiner l'ombre puis le texte
            screen.blit(shadow_surface, shadow_rect)
            screen.blit(text_surface, text_rect)
