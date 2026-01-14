"""
HARMONIZER DEFEAT CUTSCENE - PROFESSIONAL INTEGRATION
Senior Developer Implementation

This cutscene triggers when Harmonizer is defeated and shows:
1. Harmonizer: "I AM NOT DONE YET"
2. A-12: "WHO DECIDED THAT?"
3. A-12 shoots the Harmonizer
4. Victory and transition to end screen

Features:
- Player frozen during cutscene
- GiftBombs stop spawning
- Boss can't stun
- Smooth dialogue typing effect
- Automatic progression
"""

import pygame as pg

# ============================================
# IMPROVED CUTSCENE BASE (Your system enhanced)
# ============================================

def draw_text(screen, text, size, color, x, y):
    """Draw text with proper font rendering"""
    font = pg.font.SysFont("Arial", size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.topleft = (x, y)
    screen.blit(text_surface, text_rect)


# ============================================
# HARMONIZER DEFEAT CUTSCENE
# ============================================

class HarmonizerDefeatCutscene:
    """
    Cutscene that plays when Harmonizer is defeated.
    
    Steps:
    1. Screen freezes, Harmonizer says "I AM NOT DONE YET"
    2. A-12 responds "WHO DECIDED THAT?"
    3. A-12 shoots Harmonizer (spark projectile)
    4. Harmonizer dies with explosion effect
    5. Victory screen appears
    """
    
    def __init__(self, player, harmonizer):
        self.name = 'harmonizer_defeat'
        self.step = 0
        self.timer = 0
        self.cut_scene_running = True
        
        # References to game objects
        self.player = player
        self.harmonizer = harmonizer
        
        # Cutscene projectile (for final shot)
        self.final_shot = None
        
        # Dialogue
        self.dialogue = {
            'boss': "HARMONIZER: I AM NOT DONE YET...",
            'player': "A-12: WHO DECIDED THAT?"
        }
        self.text_counter = 0
        self.text_speed = 0.5  # Characters per frame
        
        # Visual effects
        self.flash_timer = 0
        self.explosion_particles = []
        
        # Store original player position
        self.original_player_facing = player.facing
        
        # Make player face the boss
        if self.harmonizer.rect.centerx > self.player.rect.centerx:
            self.player.facing = "right"
        else:
            self.player.facing = "left"
    
    def update(self):
        """Update cutscene logic"""
        self.timer += 1
        
        pressed = pg.key.get_pressed()
        space_pressed = pressed[pg.K_SPACE]
        
        # ========================================
        # STEP 0: Harmonizer's final words
        # ========================================
        if self.step == 0:
            # Type out dialogue
            if int(self.text_counter) < len(self.dialogue['boss']):
                self.text_counter += self.text_speed
            else:
                # Wait for player to press space or auto-advance after 2 seconds
                if space_pressed or self.timer > 120:
                    self.step = 1
                    self.text_counter = 0
                    self.timer = 0
        
        # ========================================
        # STEP 1: A-12's response
        # ========================================
        elif self.step == 1:
            # Type out dialogue
            if int(self.text_counter) < len(self.dialogue['player']):
                self.text_counter += self.text_speed
            else:
                # Wait for player to press space or auto-advance
                if space_pressed or self.timer > 100:
                    self.step = 2
                    self.timer = 0
                    # Create the final shot projectile
                    self._create_final_shot()
        
        # ========================================
        # STEP 2: A-12 shoots Harmonizer
        # ========================================
        elif self.step == 2:
            # Update projectile
            if self.final_shot:
                self.final_shot['x'] += self.final_shot['vx']
                self.final_shot['y'] += self.final_shot['vy']
                
                # Check if projectile hits boss
                proj_rect = pg.Rect(self.final_shot['x'] - 6, self.final_shot['y'] - 6, 12, 12)
                if proj_rect.colliderect(self.harmonizer.rect):
                    self.step = 3
                    self.timer = 0
                    self._create_explosion()
            
            # Timeout if projectile misses
            if self.timer > 120:
                self.step = 3
                self.timer = 0
                self._create_explosion()
        
        # ========================================
        # STEP 3: Explosion effect
        # ========================================
        elif self.step == 3:
            self.flash_timer += 1
            
            # Update explosion particles
            for particle in self.explosion_particles:
                particle['x'] += particle['vx']
                particle['y'] += particle['vy']
                particle['life'] -= 1
            
            # Remove dead particles
            self.explosion_particles = [p for p in self.explosion_particles if p['life'] > 0]
            
            # End cutscene after explosion
            if self.timer > 90:  # 1.5 seconds
                self.cut_scene_running = False
        
        return self.cut_scene_running
    
    def _create_final_shot(self):
        """Create the projectile that defeats the boss"""
        # Calculate direction to boss
        dx = self.harmonizer.rect.centerx - self.player.rect.centerx
        dy = self.harmonizer.rect.centery - self.player.rect.centery
        
        import math
        dist = math.hypot(dx, dy) or 1
        speed = 12  # Fast dramatic shot
        
        self.final_shot = {
            'x': self.player.rect.centerx,
            'y': self.player.rect.centery,
            'vx': (dx / dist) * speed,
            'vy': (dy / dist) * speed,
            'color': (255, 255, 100)  # Bright yellow
        }
    
    def _create_explosion(self):
        """Create explosion particle effect"""
        import random
        for _ in range(30):
            angle = random.uniform(0, 6.28)  # 2*pi
            speed = random.uniform(2, 8)
            self.explosion_particles.append({
                'x': self.harmonizer.rect.centerx,
                'y': self.harmonizer.rect.centery,
                'vx': speed * (1 if random.random() > 0.5 else -1),
                'vy': speed * (1 if random.random() > 0.5 else -1),
                'life': random.randint(30, 60),
                'color': random.choice([
                    (255, 200, 50),   # Yellow
                    (255, 100, 50),   # Orange
                    (255, 50, 50),    # Red
                    (100, 200, 255),  # Blue
                ])
            })
    
    def draw(self, screen):
        """Draw cutscene visuals"""
        
        # ========================================
        # STEP 0: Boss dialogue
        # ========================================
        if self.step == 0:
            # Draw dialogue box (top of screen)
            box_rect = pg.Rect(50, 50, screen.get_width() - 100, 100)
            pg.draw.rect(screen, (20, 20, 40), box_rect, border_radius=10)
            pg.draw.rect(screen, (0, 255, 255), box_rect, 3, border_radius=10)
            
            # Draw text
            draw_text(
                screen,
                self.dialogue['boss'][0:int(self.text_counter)],
                36,
                (255, 100, 100),  # Red for boss
                70,
                80
            )
            
            # "Press SPACE" hint
            if int(self.text_counter) >= len(self.dialogue['boss']):
                hint_text = "Press SPACE to continue..."
                draw_text(screen, hint_text, 20, (150, 150, 150), 
                         screen.get_width() - 300, 140)
        
        # ========================================
        # STEP 1: Player dialogue
        # ========================================
        elif self.step == 1:
            # Draw dialogue box
            box_rect = pg.Rect(50, 50, screen.get_width() - 100, 100)
            pg.draw.rect(screen, (20, 20, 40), box_rect, border_radius=10)
            pg.draw.rect(screen, (0, 255, 255), box_rect, 3, border_radius=10)
            
            # Draw text
            draw_text(
                screen,
                self.dialogue['player'][0:int(self.text_counter)],
                36,
                (0, 255, 255),  # Cyan for player
                70,
                80
            )
            
            # "Press SPACE" hint
            if int(self.text_counter) >= len(self.dialogue['player']):
                hint_text = "Press SPACE to continue..."
                draw_text(screen, hint_text, 20, (150, 150, 150), 
                         screen.get_width() - 300, 140)
        
        # ========================================
        # STEP 2: Shooting animation
        # ========================================
        elif self.step == 2:
            # Draw the projectile
            if self.final_shot:
                pg.draw.circle(screen, self.final_shot['color'], 
                              (int(self.final_shot['x']), int(self.final_shot['y'])), 8)
                # Glow effect
                pg.draw.circle(screen, (255, 255, 200), 
                              (int(self.final_shot['x']), int(self.final_shot['y'])), 12, 2)
        
        # ========================================
        # STEP 3: Explosion
        # ========================================
        elif self.step == 3:
            # Screen flash effect
            if self.flash_timer < 30:
                flash_alpha = int(200 * (1 - self.flash_timer / 30))
                flash_surface = pg.Surface((screen.get_width(), screen.get_height()))
                flash_surface.set_alpha(flash_alpha)
                flash_surface.fill((255, 255, 255))
                screen.blit(flash_surface, (0, 0))
            
            # Draw explosion particles
            for particle in self.explosion_particles:
                size = int(particle['life'] / 10) + 2
                pg.draw.circle(screen, particle['color'], 
                              (int(particle['x']), int(particle['y'])), size)


# ============================================
# CUTSCENE MANAGER (Enhanced)
# ============================================

class CutSceneManager:
    """Manages all cutscenes in the game"""
    
    def __init__(self, screen):
        self.cut_scenes_complete = []
        self.cut_scene = None
        self.cut_scene_running = False
        
        # Drawing variables
        self.screen = screen
        self.letterbox_size = 0
        self.letterbox_target = 100  # Height of black bars
    
    def start_cut_scene(self, cut_scene):
        """Start a new cutscene"""
        if cut_scene.name not in self.cut_scenes_complete:
            self.cut_scenes_complete.append(cut_scene.name)
            self.cut_scene = cut_scene
            self.cut_scene_running = True
            self.letterbox_size = 0
    
    def end_cut_scene(self):
        """End the current cutscene"""
        self.cut_scene = None
        self.cut_scene_running = False
        self.letterbox_size = 0
    
    def update(self):
        """Update current cutscene"""
        if self.cut_scene_running:
            # Animate letterbox bars
            if self.letterbox_size < self.letterbox_target:
                self.letterbox_size += 3
            
            # Update cutscene
            self.cut_scene_running = self.cut_scene.update()
        else:
            # Fade out letterbox
            if self.letterbox_size > 0:
                self.letterbox_size -= 5
            else:
                self.end_cut_scene()
    
    def draw(self):
        """Draw current cutscene"""
        if self.cut_scene_running or self.letterbox_size > 0:
            # Draw letterbox bars (cinematic black bars)
            pg.draw.rect(self.screen, (0, 0, 0), 
                        (0, 0, self.screen.get_width(), self.letterbox_size))
            pg.draw.rect(self.screen, (0, 0, 0), 
                        (0, self.screen.get_height() - self.letterbox_size, 
                         self.screen.get_width(), self.letterbox_size))
            
            # Draw specific cutscene content
            if self.cut_scene:
                self.cut_scene.draw(self.screen)