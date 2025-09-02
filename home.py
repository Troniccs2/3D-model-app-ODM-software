import pygame
import sys

# Initialize pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 1000, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("accidentsScene3DModeler - Home")

# Colors
BACKGROUND_COLOR = (25, 35, 55)
TITLE_COLOR = (255, 255, 255)
TEXT_COLOR = (200, 220, 255)
SUBTITLE_COLOR = (70, 170, 255)

# Fonts
title_font = pygame.font.SysFont("Arial", 48, bold=True)
text_font = pygame.font.SysFont("Arial", 20)

def run_home():
    running = True
    clock = pygame.time.Clock()
    
    while running:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
                return  # Return to main app
        
        # Draw home page
        screen.fill(BACKGROUND_COLOR)
        
        # Draw centered text saying "Home Page Demo"
        demo_text = title_font.render("Home Page Demo", True, SUBTITLE_COLOR)
        demo_rect = demo_text.get_rect(center=(WIDTH//2, HEIGHT//2))
        screen.blit(demo_text, demo_rect)
        
        # Update display
        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    run_home()