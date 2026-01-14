"""
A-12: RESTORE THE REAL CHRISTMAS (All-in-one file)
Single-file Pygame project implementation with:
 - Menu, Workshop, City, Forest, Laser Grid, Wiring Puzzle (drag-to-connect), Tower, End
 - Player: move, punch, spark, emotion pulse
 - Enemies: DroneElf, SecurityBot, GlitchReindeer
 - Midboss: HoloBeast
 - Final boss: Harmonizer
 - Laser obstacles drawn and colliding
 - Wiring puzzle: drag endpoint to matching colored endpoint on opposite side
 - HUD, dialog queue, progress indicator, health/pulse bars
 - Lots of comments and organization to be easy to modify

"""
import json
import pygame
import random
import math
from collections import deque
import os
from cut_scenes import HarmonizerDefeatCutscene,CutSceneManager

# ---------------------------
# Initialization & Constants
# ---------------------------
import sys


def path(p):
    """ Finds the path to the asset whether running as script or EXE """
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, p)
    return os.path.join(os.path.abspath("."), p)


# use it everywhere!
# image = pygame.image.load(path("A-12_character1.png")).convert_alpha()

pygame.init()

WIDTH, HEIGHT = 1000, 700
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("A-12: Restore the Real Christmas")

# Fonts
FONT = pygame.font.SysFont("Arial", 20)
BIGFONT = pygame.font.SysFont("Arial", 32)
TITLEFONT = pygame.font.SysFont("Arial", 60, bold=True)
CLOCK = pygame.time.Clock()
FPS = 60

# Color palette (cyberpunk style)
WHITE = (240, 240, 240)
BLACK = (10, 10, 10)
RED = (200, 50, 50)
GREEN = (60, 180, 75)
NEON_GREEN = (50, 255, 50)
YELLOW = (230, 220, 80)
BLUE = (80, 150, 240)
CYAN = (0, 255, 255)
GREY = (100, 100, 100)
PURPLE = (160, 80, 220)
DARK_BG = (12, 12, 26)
ORANGE = (230, 21, 108)

# Game states
STATE_MENU = "menu"
STATE_SETTINGS = "settings"
STATE_INTRO = "intro"
STATE_WORKSHOP = "workshop"
STATE_CITY = "city"
STATE_FOREST = "forest"
STATE_SHOP = "shop"
STATE_UPGRADE = "upgrade_menu"
STATE_TOWER = "tower"
STATE_END = "end"
STATE_LASER_GRID = "laser_grid"
STATE_WIRING_PUZZLE = "wiring_puzzle"
STATE_SECRET_TERMINAL = "secret_terminal" 
STATE_GAME_OVER = "game_over" # Add this to your constants

# Utility functions
def draw_text(surface, text, x, y, font=FONT, color=WHITE, center=False):
    """Render text onto a surface."""
    surf = font.render(str(text), True, color)
    if center:
        rect = surf.get_rect(center=(x, y))
        surface.blit(surf, rect)
    else:
        surface.blit(surf, (x, y))

def circle_collide(cx, cy, cr, rect):
    """Check circle to rectangle collision (for pulse radius effects)."""
    nearest_x = max(rect.left, min(cx, rect.right))
    nearest_y = max(rect.top, min(cy, rect.bottom))
    dx = cx - nearest_x
    dy = cy - nearest_y
    return dx*dx + dy*dy <= cr*cr



import pygame
import math

# ============================================
# SETTINGS MANAGER - Handles all game settings
# ============================================
class DifficultyManager:
    """
    Centralized difficulty settings and stat modifiers.
    
    All enemy/boss stats are multiplied by these values.
    """
    
    # Difficulty multipliers
    DIFFICULTY_SETTINGS = {
        'easy': {
            'enemy_health_multiplier': 0.7,      # 70% health
            'enemy_damage_multiplier': 0.7,      # 70% damage
            'boss_health_multiplier': 0.7,       # 70% boss health
            'boss_damage_multiplier': 0.7,       # 70% boss damage
            'spawn_rate_multiplier': 0.8,        # 80% spawn rate (fewer enemies)
            'player_damage_boost': 1.2,          # 20% more player damage
        },
        'normal': {
            'enemy_health_multiplier': 1.0,      # 100% health (baseline)
            'enemy_damage_multiplier': 1.0,      # 100% damage
            'boss_health_multiplier': 1.0,       # 100% boss health
            'boss_damage_multiplier': 1.0,       # 100% boss damage
            'spawn_rate_multiplier': 1.0,        # Normal spawn rate
            'player_damage_boost': 1.0,          # Normal player damage
        },
        'hard': {
            'enemy_health_multiplier': 1.5,      # 150% health
            'enemy_damage_multiplier': 1.3,      # 130% damage
            'boss_health_multiplier': 1.5,       # 150% boss health
            'boss_damage_multiplier': 1.3,       # 130% boss damage
            'spawn_rate_multiplier': 1.2,        # 120% spawn rate (more enemies)
            'player_damage_boost': 0.9,          # 10% less player damage (harder)
        }
    }
    
    @staticmethod
    def get_multiplier(stat_name):
        """Get the current difficulty multiplier for a stat"""
        difficulty = settings_manager.get('difficulty')
        return DifficultyManager.DIFFICULTY_SETTINGS[difficulty].get(stat_name, 1.0)
    
    @staticmethod
    def apply_enemy_stats(base_health, base_damage=None):
        """
        Apply difficulty multipliers to enemy stats.
        Returns (scaled_health, scaled_damage)
        """
        health_mult = DifficultyManager.get_multiplier('enemy_health_multiplier')
        damage_mult = DifficultyManager.get_multiplier('enemy_damage_multiplier')
        
        scaled_health = int(base_health * health_mult)
        scaled_damage = int(base_damage * damage_mult) if base_damage else None
        
        return scaled_health, scaled_damage
    
    @staticmethod
    def apply_boss_stats(base_health):
        """Apply difficulty multipliers to boss stats"""
        health_mult = DifficultyManager.get_multiplier('boss_health_multiplier')
        return int(base_health * health_mult)
    
    @staticmethod
    def apply_player_damage(base_damage):
        """Apply difficulty multiplier to player damage"""
        damage_mult = DifficultyManager.get_multiplier('player_damage_boost')
        return int(base_damage * damage_mult)
    
    @staticmethod
    def get_spawn_rate_multiplier():
        """Get spawn rate multiplier for difficulty"""
        return DifficultyManager.get_multiplier('spawn_rate_multiplier')

class SettingsManager:
    """
    Centralized settings management with persistence.
    
    Settings stored:
    - Volume levels (master, sfx, music)
    - Difficulty (easy, normal, hard)
    - Visual options (screen shake, particles, etc.)
    """
    
    def __init__(self):
        # Default settings
        self.settings = {
            'master_volume': 0.7,
            'sfx_volume': 0.8,
            'music_volume': 0.5,
            'difficulty': 'normal',  # easy, normal, hard
            'screen_shake': True,
            'show_fps': False,
        }
        
        self.settings_file = 'game_settings.json'
        self.load_settings()
    
    def load_settings(self):
        """Load settings from file if it exists"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    loaded = json.load(f)
                    self.settings.update(loaded)
                print("✓ Settings loaded from file")
        except Exception as e:
            print(f"✗ Could not load settings: {e}")
    
    def save_settings(self):
        """Save current settings to file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
            print("✓ Settings saved")
        except Exception as e:
            print(f"✗ Could not save settings: {e}")
    
    def get(self, key):
        """Get a setting value"""
        return self.settings.get(key)
    
    def set(self, key, value):
        """Set a setting value"""
        self.settings[key] = value
    
    def apply_to_sound_manager(self, sound_manager):
        """
        Apply volume settings to sound manager.
        
        ✅ FIX: Master volume affects SFX volume
        """
        if hasattr(sound_manager, 'set_master_volume'):
            sound_manager.set_master_volume(self.settings['master_volume'])
        if hasattr(sound_manager, 'set_sfx_volume'):
            sound_manager.set_sfx_volume(self.settings['sfx_volume'])
    
    def apply_to_music_manager(self, music_manager):
        """
        Apply volume settings to music manager.
        
        ✅ FIX: Master volume AND music volume both affect final volume
        """
        if hasattr(music_manager, 'set_volume'):
            # ✅ CRITICAL: Multiply master * music for final volume
            final_volume = self.settings['master_volume'] * self.settings['music_volume']
            music_manager.set_volume(final_volume)
            print(f"🎵 Applied music volume: master={self.settings['master_volume']:.2f} × music={self.settings['music_volume']:.2f} = {final_volume:.2f}")


# Create global settings manager
settings_manager = SettingsManager()


# ============================================
# SLIDER UI COMPONENT
# ============================================

class Slider:
    """
    Interactive slider for volume/value adjustment
    """
    
    def __init__(self, x, y, width, min_val=0.0, max_val=1.0, initial_val=0.5):
        self.rect = pygame.Rect(x, y, width, 20)
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.dragging = False
        
        # Visual properties
        self.track_color = (80, 80, 80)
        self.fill_color = (0, 200, 255)
        self.handle_color = (255, 255, 255)
        self.handle_radius = 10
    
    def get_handle_x(self):
        """Calculate handle X position based on current value"""
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        return self.rect.x + int(ratio * self.rect.width)
    
    def handle_event(self, event):
        """Handle mouse events for dragging"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            handle_x = self.get_handle_x()
            # Check if clicked on handle
            if abs(mx - handle_x) <= self.handle_radius and abs(my - self.rect.centery) <= self.handle_radius:
                self.dragging = True
                return True
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if self.dragging:
                self.dragging = False
                return True
        
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging:
                mx, my = event.pos
                # Clamp to slider bounds
                mx = max(self.rect.x, min(mx, self.rect.right))
                # Calculate new value
                ratio = (mx - self.rect.x) / self.rect.width
                self.value = self.min_val + ratio * (self.max_val - self.min_val)
                return True
        
        return False
    
    def set_value(self, value):
        """Set slider value programmatically"""
        self.value = max(self.min_val, min(value, self.max_val))
    
    def draw(self, surface):
        """Draw the slider"""
        # Track background
        pygame.draw.rect(surface, self.track_color, self.rect, border_radius=10)
        
        # Filled portion
        handle_x = self.get_handle_x()
        fill_rect = pygame.Rect(self.rect.x, self.rect.y, handle_x - self.rect.x, self.rect.height)
        pygame.draw.rect(surface, self.fill_color, fill_rect, border_radius=10)
        
        # Handle (draggable circle)
        pygame.draw.circle(surface, self.handle_color, (handle_x, self.rect.centery), self.handle_radius)
        pygame.draw.circle(surface, self.fill_color, (handle_x, self.rect.centery), self.handle_radius - 2)


# ============================================
# BUTTON UI COMPONENT
# ============================================

class Button:
    """
    Simple clickable button
    """
    
    def __init__(self, x, y, width, height, text, color=(80, 150, 240)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = tuple(min(c + 30, 255) for c in color)
        self.hovered = False
    
    def handle_event(self, event):
        """Check if button was clicked"""
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False
    
    def draw(self, surface, font):
        """Draw the button"""
        color = self.hover_color if self.hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, 3, border_radius=10)
        
        # Text centered
        text_surf = font.render(self.text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)




class MusicManager:
    """
    Background music manager with track switching.
    Separate from sound effects for better control.
    """
    
    def __init__(self):
        """Initialize music system"""
        try:
            pygame.mixer.music.set_volume(0.4)
            self.enabled = True
            self.current_volume = 0.4
            print("✓ Music system initialized")
        except:
            self.enabled = False
            self.current_volume = 0.0
            print("✗ Music system disabled")
    
    def play(self, filename, loops=-1):
        """
        Play background music.
        
        ✅ FIX: Re-apply volume AFTER starting playback to ensure pygame respects it
        """
        if not self.enabled:
            return
        
        try:
            pygame.mixer.music.load(path(filename))
            pygame.mixer.music.play(loops)
            
            # ✅ CRITICAL FIX: Re-apply volume AFTER play()
            pygame.mixer.music.set_volume(self.current_volume)
            
            print(f"♪ Playing: {filename} at volume {self.current_volume}")
        except Exception as e:
            print(f"✗ Could not load music: {filename} ({e})")
            
    def stop(self):
        """Stop the current music"""
        if self.enabled:
            pygame.mixer.music.stop()
    
    def pause(self):
        """Pause the current music"""
        if self.enabled:
            pygame.mixer.music.pause()
    
    def unpause(self):
        """Resume paused music"""
        if self.enabled:
            pygame.mixer.music.unpause()
    
    def set_volume(self, volume):
        """
        Set music volume (0.0 to 1.0)
        
        ✅ FIX: Store volume and apply it immediately
        """
        if self.enabled:
            self.current_volume = max(0.0, min(1.0, volume))
            pygame.mixer.music.set_volume(self.current_volume)
            print(f"🔊 Music volume set to: {self.current_volume:.2f}")



# Create global music manager instance
#music_manager = MusicManager()
            



class SoundManager:
    """
    Centralized sound effect manager with graceful error handling.
    
    Features:
    - Automatic sound file loading with fallback
    - Volume control
    - Easy to add new sounds
    - Performance optimized
    """
    
    def __init__(self):
        """Initialize pygame mixer and load all sound effects"""
        
        # Initialize pygame mixer (audio system)
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.enabled = True
            print("✓ Sound system initialized")
        except:
            self.enabled = False
            print("✗ Sound system disabled (pygame.mixer unavailable)")
            return
        
        # Sound effect storage
        self.sounds = {}
        
        # Volume levels (0.0 to 1.0)
        self.master_volume = 0.7
        self.sfx_volume = 0.8
        
        # ========================================
        # 🔊 LOAD SOUND EFFECTS 🔊
        # ========================================
        
        self._load_sound("punch", "punch.mp3", volume=0.6)
        self._load_sound("spark", "spark.mp3", volume=0.5)
        self._load_sound("hit", "hit.mp3", volume=0.7)
        self._load_sound("explosion", "explosion.mp3", volume=0.8)
        self._load_sound("electric_bolt", "electric-shock.mp3", volume=0.6)
        
        # Optional: Additional sound effects you might want
        self._load_sound("pulse", "pulse.mp3", volume=0.6)
        self._load_sound("reload", "reload.wav", volume=0.5)
        self._load_sound("boss_hit", "hit.mp3", volume=0.7)
        self._load_sound("laser", "laser.mp3", volume=0.6)
        
        print(f"✓ Loaded {len(self.sounds)} sound effects")
    
    def _load_sound(self, name, filename, volume=1.0):
        """
        Load a single sound effect with error handling.
        """
        if not self.enabled:
            return
        
        try:
            # Wrap filename with path() so the EXE can find the audio data
            sound = pygame.mixer.Sound(path(filename))
            sound.set_volume(volume * self.sfx_volume * self.master_volume)
            self.sounds[name] = sound
            print(f"  ✓ Loaded: {filename}")
        except Exception as e:
            # Sound file doesn't exist - create silent placeholder
            # Adding {e} helps you see EXACTLY why it failed in the console
            print(f"  ✗ Missing/Error: {filename} ({e})")
            self.sounds[name] = None
            
    def play(self, name):
        """
        Play a sound effect by name.
        
        Args:
            name: The internal name of the sound to play
        """
        if not self.enabled:
            return
        
        if name in self.sounds and self.sounds[name] is not None:
            try:
                self.sounds[name].play()
            except:
                pass  # Silently fail if channel unavailable
    
    def set_master_volume(self, volume):
        """
        Set master volume for all sounds.
        
        Args:
            volume: Volume level (0.0 to 1.0)
        """
        self.master_volume = max(0.0, min(1.0, volume))
        self._update_all_volumes()
    
    def set_sfx_volume(self, volume):
        """
        Set volume for sound effects.
        
        Args:
            volume: Volume level (0.0 to 1.0)
        """
        self.sfx_volume = max(0.0, min(1.0, volume))
        self._update_all_volumes()
    
    def _update_all_volumes(self):
        """Update volume for all loaded sounds"""
        for name, sound in self.sounds.items():
            if sound is not None:
                base_volume = 0.7  # Default base volume
                sound.set_volume(base_volume * self.sfx_volume * self.master_volume)


# ============================================
# GLOBAL SOUND MANAGER INSTANCE
# ============================================

# Create a single global instance
# At the top, after imports
#sound_manager = SoundManager()
cut_scene_manager = CutSceneManager(WIN)
class Player:
    def __init__(self):
        # Position / hitbox
        self.rect = pygame.Rect(500, 350, 40, 60)
        self.speed = 4

        self.dash_cooldown = 0
        self.dash_speed = 15  # How far to dash
        self.dash_duration = 0
        self.is_dashing = False
        self.dash_direction_x = 0
        self.dash_direction_y = 0

        self.dot_effects = []
        self.electrified_timer = 0
        
        # ========================================
        # 🎨 LOAD YOUR ANIMATION FRAMES HERE! 🎨
        # ========================================
        
        # IDLE ANIMATION FRAMES
        self.idle_frames_right = [
            pygame.image.load(path("A-12_character1.png")).convert_alpha(),
        ]
        
        # WALKING ANIMATION FRAMES (moving)
        self.walk_frames_right = [
            pygame.image.load(path("A-12_right_walking1.png")).convert_alpha(),
            pygame.image.load(path("A-12_right_walking2.png")).convert_alpha(),
        ]
        
        # ATTACK ANIMATION FRAMES (optional - when punching/shooting)
        self.attack_frames_right = [
            pygame.image.load(path("A-12_attack1.png")).convert_alpha(),
            pygame.image.load(path("A-12_attack2.png")).convert_alpha(),
        ]
        
        # Scale all frames to desired size
        frame_width, frame_height = 70, 105  # ← ADJUST SIZE HERE
        self.idle_frames_right = [pygame.transform.scale(f, (frame_width, frame_height)) for f in self.idle_frames_right]
        self.walk_frames_right = [pygame.transform.scale(f, (frame_width, frame_height)) for f in self.walk_frames_right]
        self.attack_frames_right = [pygame.transform.scale(f, (frame_width, frame_height)) for f in self.attack_frames_right]
        
        # Create flipped versions for left-facing
        self.idle_frames_left = [pygame.transform.flip(f, True, False) for f in self.idle_frames_right]
        self.walk_frames_left = [pygame.transform.flip(f, True, False) for f in self.walk_frames_right]
        self.attack_frames_left = [pygame.transform.flip(f, True, False) for f in self.attack_frames_right]
        
        # ========================================
        
        # Animation state
        self.animation_frame = 0
        self.animation_speed = 0.15  # ← ADJUST THIS to make animations faster/slower
        self.frame_index = 0  # Which frame in the animation we're on
        self.frame_timer = 0  # Timer to control frame switching
        self.frames_per_image = 8  # ← How many game updates before switching to next frame
        self.is_moving = False
        self.is_attacking = False
        self.direction = 1  # 1 for right, -1 for left
        self.facing = "right"
        
        # Effect timers
        self.attack_flash_timer = 0
        self.damage_flash_timer = 0
        self.pulse_glow_timer = 0
        base_punch_damage = 20
        base_spark_damage = 18
        base_pulse_damage = 6

        # Health and combat (keeping your existing attributes)
        self.punch_damage = DifficultyManager.apply_player_damage(base_punch_damage)
        self.spark_damage = DifficultyManager.apply_player_damage(base_spark_damage)
        self.pulse_damage = DifficultyManager.apply_player_damage(base_pulse_damage)
        self.health = 100
        self.max_health = 100
        self.punch_cd = 0
        self.projectiles = []
        self.SPARK_MAG_SIZE = 10
        self.SPARK_RELOAD_TIME = 60
        self.spark_ammo = self.SPARK_MAG_SIZE
        self.reload_cd = 0
        self.coins = 0
        self.pulse_cd = 0
        self.pulse_radius = 0
        self.score = 0
        self.bound = False
        self.bound_timer = 0

    def update(self, keys):
        # ========================================
        # 🏃 DASH ABILITY UPDATE (MUST BE FIRST!)
        # ========================================
        
        # Cooldown countdown
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1
        
        # Active dash movement
        if self.is_dashing:
            self.dash_duration -= 1
            # Move during dash
            self.rect.x += self.dash_direction_x
            self.rect.y += self.dash_direction_y
            self.rect.clamp_ip(pygame.Rect(0, 0, 1000, 700))
            
            if self.dash_duration <= 0:
                self.is_dashing = False
            return  # Skip normal movement during dash
        
        # Trigger dash with SHIFT key
        if keys[pygame.K_LSHIFT] and self.dash_cooldown == 0 and not self.bound:
            # Determine dash direction based on current movement
            dash_x = 0
            dash_y = 0
            
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                dash_y = -1
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                dash_y = 1
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                dash_x = -1
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                dash_x = 1
            
            # If no direction pressed, dash in facing direction
            if dash_x == 0 and dash_y == 0:
                dash_x = self.direction
            
            # Activate dash
            if dash_x != 0 or dash_y != 0:
                self.is_dashing = True
                self.dash_duration = 8  # Dash lasts 8 frames
                self.dash_direction_x = dash_x * self.dash_speed
                self.dash_direction_y = dash_y * self.dash_speed
                self.dash_cooldown = 90  # 1.5 second cooldown
                sound_manager.play("spark")  # Whoosh sound
                return  # Skip normal movement this frame
        
        # ========================================
        # NORMAL MOVEMENT (after dash logic)
        # ========================================
        
        # Movement detection for animation
        dx = dy = 0
        was_moving = self.is_moving
        self.is_moving = False
        
        if not self.bound:
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                dy = -self.speed
                self.is_moving = True
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                dy = self.speed
                self.is_moving = True
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                dx = -self.speed
                self.direction = -1
                self.facing = "left"
                self.is_moving = True
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                dx = self.speed
                self.direction = 1
                self.facing = "right"
                self.is_moving = True
            
            # Apply movement
            self.rect.x += dx
            self.rect.y += dy
            self.rect.clamp_ip(pygame.Rect(0, 0, 1000, 700))
        
        # ========================================
        # 🎬 FRAME SWITCHING LOGIC - THIS CYCLES THROUGH YOUR IMAGES! 🎬
        # ========================================
        self.frame_timer += 1
        
        # Switch to next frame when timer reaches threshold
        if self.frame_timer >= self.frames_per_image:
            self.frame_timer = 0
            self.frame_index += 1
            
            # Loop back to start based on current animation
            if self.is_attacking and len(self.attack_frames_right) > 0:
                if self.frame_index >= len(self.attack_frames_right):
                    self.frame_index = 0
                    self.is_attacking = False  # Finish attack animation
            elif self.is_moving and len(self.walk_frames_right) > 0:
                if self.frame_index >= len(self.walk_frames_right):
                    self.frame_index = 0
            else:  # Idle
                if self.frame_index >= len(self.idle_frames_right):
                    self.frame_index = 0
        # ========================================
        
        # Cooldowns
        if self.punch_cd > 0:
            self.punch_cd -= 1
        if self.pulse_cd > 0:
            self.pulse_cd -= 1
        if self.reload_cd > 0:
            self.reload_cd -= 1
        if self.attack_flash_timer > 0:
            self.attack_flash_timer -= 1
        if self.damage_flash_timer > 0:
            self.damage_flash_timer -= 1
        if self.pulse_glow_timer > 0:
            self.pulse_glow_timer -= 1
        
        # Bound timer
        if self.bound:
            self.bound_timer -= 1
            if self.bound_timer <= 0:
                self.bound = False
        
        # Update projectiles
        for p in list(self.projectiles):
            p.update()
            if not p.alive:
                try:
                    self.projectiles.remove(p)
                except ValueError:
                    pass
        
        # Finish reload
        if self.reload_cd == 1:
            self.spark_ammo = self.SPARK_MAG_SIZE

        # DOT effects
        for dot in self.dot_effects[:]:
            damage = dot.update()
            if damage > 0:
                self.health -= damage
                self.electrified_timer = 10
            if dot.is_expired():
                self.dot_effects.remove(dot)

        if self.electrified_timer > 0:
            self.electrified_timer -= 1
    
    def get_animated_image(self):
        """
        ========================================
        🖼️ THIS PICKS WHICH OF YOUR IMAGES TO SHOW! 🖼️
        ========================================
        """
        # Choose the correct animation list based on state and direction
        if self.is_attacking:
            # Show attack animation
            if self.facing == "right":
                frames = self.attack_frames_right
            else:
                frames = self.attack_frames_left
        elif self.is_moving:
            # Show walking animation
            if self.facing == "right":
                frames = self.walk_frames_right
            else:
                frames = self.walk_frames_left
        else:
            # Show idle animation
            if self.facing == "right":
                frames = self.idle_frames_right
            else:
                frames = self.idle_frames_left
        
        # Make sure we have frames and index is valid
        if len(frames) == 0:
            # Fallback: create a simple rectangle if no frames loaded
            fallback = pygame.Surface((70, 105), pygame.SRCALPHA)
            fallback.fill((0, 255, 255, 200))
            return fallback.copy(), 0
        
        # Get the current frame
        current_frame = frames[self.frame_index % len(frames)]
        
        return current_frame.copy(), 0  # Return image and y_offset (0 for now)
    
    def draw(self, surface):
        """Draw the animated player with effects"""
        
        # ========================================
        # 🏃 DASH TRAIL EFFECT (Draw BEFORE player)
        # ========================================
        if self.is_dashing:
            trail_length = 3
            for i in range(trail_length):
                alpha = int(100 * ((trail_length - i) / trail_length))
                trail_x = self.rect.x - (self.dash_direction_x * i * 0.3)
                trail_y = self.rect.y - (self.dash_direction_y * i * 0.3)
                trail_surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
                trail_surf.fill((0, 255, 255, alpha))
                surface.blit(trail_surf, (trail_x, trail_y))
        # ========================================
        
        # Get animated image
        current_image, y_offset = self.get_animated_image()
        
        # Apply flash effects
        if self.attack_flash_timer > 0:
            # Yellow flash for attacks
            flash_surface = current_image.copy()
            flash_surface.fill((255, 255, 100, 100), special_flags=pygame.BLEND_ADD)
            current_image = flash_surface
        
        if self.damage_flash_timer > 0:
            # Red flash for taking damage
            flash_surface = current_image.copy()
            flash_surface.fill((255, 50, 50, 150), special_flags=pygame.BLEND_ADD)
            current_image = flash_surface
        
        if self.pulse_glow_timer > 0:
            # Cyan glow for pulse ability
            glow_surface = current_image.copy()
            glow_surface.fill((0, 255, 255, 80), special_flags=pygame.BLEND_ADD)
            current_image = glow_surface
        
        # Draw the character (centered on hitbox with y_offset)
        draw_x = self.rect.centerx - current_image.get_width() // 2
        draw_y = self.rect.centery - current_image.get_height() // 2 + y_offset
        surface.blit(current_image, (draw_x, draw_y))
        
        # Draw shadow (subtle ground indicator)
        shadow_rect = pygame.Rect(self.rect.centerx - 20, self.rect.bottom - 5, 40, 8)
        shadow_surface = pygame.Surface((40, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surface, (0, 0, 0, 80), shadow_surface.get_rect())
        surface.blit(shadow_surface, shadow_rect)

        # Electric sparks when electrified
        if self.electrified_timer > 0:
            for _ in range(3):
                offset_x = random.randint(-15, 15)
                offset_y = random.randint(-15, 15)
                spark_pos = (self.rect.centerx + offset_x, self.rect.centery + offset_y)
                pygame.draw.circle(surface, (100, 200, 255), spark_pos, 2)
                
        # Health bar (existing code)
        HEALTH_BAR_WIDTH = 200
        HEALTH_BAR_HEIGHT = 18
        MARGIN = 10
        HEALTH_BAR_Y = 700 - 550 - MARGIN - HEALTH_BAR_HEIGHT
        HEALTH_BAR_X = MARGIN
        TEXT_X = HEALTH_BAR_X + HEALTH_BAR_WIDTH + MARGIN
        
        pygame.draw.rect(surface, (100, 100, 100), (HEALTH_BAR_X, HEALTH_BAR_Y, HEALTH_BAR_WIDTH, HEALTH_BAR_HEIGHT))
        ratio = max(0, self.health) / self.max_health
        color = (200, 50, 50) if ratio < 0.3 else (0, 255, 255)
        pygame.draw.rect(surface, color, (HEALTH_BAR_X, HEALTH_BAR_Y, int(HEALTH_BAR_WIDTH * ratio), HEALTH_BAR_HEIGHT))
        
        # Ammo bar
        AMMO_BAR_WIDTH = 200
        AMMO_BAR_HEIGHT = 18
        AMMO_BAR_Y = HEALTH_BAR_Y + HEALTH_BAR_HEIGHT + 5
        AMMO_BAR_X = MARGIN
        
        if self.reload_cd > 0:
            pygame.draw.rect(surface, (100, 100, 100), (AMMO_BAR_X, AMMO_BAR_Y, AMMO_BAR_WIDTH, AMMO_BAR_HEIGHT))
            ratio = 1 - (self.reload_cd / self.SPARK_RELOAD_TIME)
            pygame.draw.rect(surface, (80, 200, 255), (AMMO_BAR_X, AMMO_BAR_Y, int(AMMO_BAR_WIDTH * ratio), AMMO_BAR_HEIGHT))
        
        # ========================================
        # 🏃 DASH COOLDOWN INDICATOR
        # ========================================
        DASH_BAR_WIDTH = 200
        DASH_BAR_HEIGHT = 12
        DASH_BAR_X = MARGIN
        DASH_BAR_Y = AMMO_BAR_Y + AMMO_BAR_HEIGHT + 5
        
        # Background
        pygame.draw.rect(surface, (80, 80, 80), 
                        (DASH_BAR_X, DASH_BAR_Y, DASH_BAR_WIDTH, DASH_BAR_HEIGHT))
        
        # Fill based on cooldown
        if self.dash_cooldown == 0:
            # Ready - show full bar in cyan
            pygame.draw.rect(surface, (0, 255, 255), 
                           (DASH_BAR_X, DASH_BAR_Y, DASH_BAR_WIDTH, DASH_BAR_HEIGHT))
            draw_text(surface, "DASH READY (SHIFT)", DASH_BAR_X + DASH_BAR_WIDTH + 10, 
                     DASH_BAR_Y, FONT, (0, 255, 255))
        else:
            # Recharging
            ratio = 1 - (self.dash_cooldown / 90)
            pygame.draw.rect(surface, (100, 200, 255), 
                           (DASH_BAR_X, DASH_BAR_Y, int(DASH_BAR_WIDTH * ratio), DASH_BAR_HEIGHT))
            draw_text(surface, "DASH", DASH_BAR_X + DASH_BAR_WIDTH + 10, 
                     DASH_BAR_Y, FONT, (150, 150, 150))
        # ========================================
        
        # Draw projectiles
        for p in self.projectiles:
            p.draw(surface)
    
    def punch(self):

        if self.punch_cd == 0 and not self.bound:
            self.punch_cd = 20
            sound_manager.play("punch")  # ← SOUND EFFECT ADDED
            self.attack_flash_timer = 8  # Flash for 8 frames
            self.is_attacking = True  # ← START ATTACK ANIMATION
            self.frame_index = 0  # ← RESET TO FIRST ATTACK FRAME
            if self.facing == "right":
                return pygame.Rect(self.rect.right, self.rect.top + 10, 40, 40)
            else:
                return pygame.Rect(self.rect.left - 40, self.rect.top + 10, 40, 40)
        return None

    def fire_spark(self):
        """
        Fire spark without flash effect
        
        ========================================
        🎯 SPARK SPAWN POSITION - CHANGE HERE! 🎯
        ========================================
        """
        if not self.bound and self.spark_ammo > 0 and self.reload_cd == 0:
            from game import Projectile  # Import from your main file
            
            # ← ADJUST THESE VALUES TO CHANGE WHERE THE SPARK SPAWNS:
            spawn_x = self.rect.centerx  # ← Horizontal position (try: self.rect.right or self.rect.left)
            spawn_y = self.rect.centery - 25  # ← Vertical position (try: self.rect.top + 20 for higher)
            
            # Examples:
            # spawn_x = self.rect.right if self.facing == "right" else self.rect.left  # Spawn at sides
            # spawn_y = self.rect.top + 30  # Spawn from upper body/chest
            # spawn_y = self.rect.centery - 10  # Slightly higher than center
            
            proj = Projectile(spawn_x, spawn_y, 10 if self.facing == "right" else -10)
            self.projectiles.append(proj)
            self.spark_ammo -= 1
            sound_manager.play("spark")  # ← SOUND EFFECT ADDED
            # Removed: self.attack_flash_timer = 5
            self.is_attacking = True  # ← START ATTACK ANIMATION
            self.frame_index = 0  # ← RESET TO FIRST ATTACK FRAME
            return True
        return False
    
    def emotion_pulse(self):
        """Trigger pulse with glow effect"""
        if self.pulse_cd == 0 and not self.bound:
            self.pulse_cd = 300
            self.pulse_radius = 1
            self.pulse_glow_timer = 30  # Glow for 30 frames
            return True
        return False
    
    def take_damage(self, amount):
        """Take damage with flash effect"""
        self.health -= amount
        self.damage_flash_timer = 10  # Flash red for 10 frames
    
    def start_reload(self):
        """Start reload"""
        if self.spark_ammo < self.SPARK_MAG_SIZE and self.reload_cd == 0:
            self.reload_cd = self.SPARK_RELOAD_TIME
            return True
        return False
player = Player()
# ---------------------------
# Projectiles
# ---------------------------

class Projectile:
    def __init__(self, x, y, vx):
        self.rect = pygame.Rect(x - 6, y - 6, 12, 12)
        self.vx = vx
        self.alive_timer = 120
        self.alive = True

    def update(self):
        self.rect.x += self.vx
        self.alive_timer -= 1
        if self.alive_timer <= 0 or not pygame.Rect(0, 0, WIDTH, HEIGHT).colliderect(self.rect):
            self.alive = False

    def draw(self, surface):
        pygame.draw.rect(surface, YELLOW, self.rect)

# ---------------------------
# Enemy classes & projectiles
# ---------------------------
class Enemy:
    """
    Base enemy class with animation system and direction detection
    """
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 40, 50)
        
        # ========================================
        # 🎮 BASE STATS (BEFORE DIFFICULTY SCALING)
        # ========================================
        base_health = 30
        self.contact_damage_base = 8  # Base contact damage
        
        # Apply difficulty scaling
        scaled_health, scaled_damage = DifficultyManager.apply_enemy_stats(
            base_health, 
            self.contact_damage_base
        )
        
        self.health = scaled_health
        self.max_health = scaled_health
        self.contact_damage = scaled_damage
        # ========================================
        
        self.speed = 0.9
        self.alive = True
        self.damage_cooldown = 0
        # ========================================
        # 🎨 ANIMATION SYSTEM 🎨
        # ========================================
        
        # Load animation frames (OVERRIDE IN SUBCLASSES)
        self.idle_frames = []
        self.move_frames = []
        self.hit_frames = []
        
        # Create placeholder if no sprites loaded
        self._create_placeholder_sprites()
        
        # Animation state
        self.animation_state = "idle"  # idle, moving, hit
        self.frame_index = 0
        self.frame_timer = 0
        self.frames_per_image = 8
        self.is_moving = False
        
        # Direction tracking
        self.facing = "right"
        self.last_x = x
        
        # Visual effects
        self.hit_flash_timer = 0
        
    def _create_placeholder_sprites(self):
        """Create colored placeholder if sprite files don't exist"""
        if not self.idle_frames:
            surface = pygame.Surface((40, 50), pygame.SRCALPHA)
            pygame.draw.rect(surface, (200, 50, 50), surface.get_rect())
            self.idle_frames = [surface]
            self.move_frames = [surface]
            self.hit_frames = [surface]
            
        # Create flipped versions
        self.idle_frames_left = [pygame.transform.flip(f, True, False) for f in self.idle_frames]
        self.move_frames_left = [pygame.transform.flip(f, True, False) for f in self.move_frames]
        self.hit_frames_left = [pygame.transform.flip(f, True, False) for f in self.hit_frames]

    def update(self, player):
        """Update enemy AI and animation"""
        # Store old position for direction detection
        old_x = self.rect.x
        
        # Basic chase AI
        px, py = player.rect.center
        if self.rect.x < px:
            self.rect.x += self.speed
        else:
            self.rect.x -= self.speed
        if self.rect.y < py:
            self.rect.y += self.speed
        else:
            self.rect.y -= self.speed
            
        # Update damage cooldown
        if self.damage_cooldown > 0:
            self.damage_cooldown -= 1
            
        # Hit flash timer
        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= 1
        
        # ========================================
        # 🔄 DIRECTION DETECTION 🔄
        # ========================================
        if self.rect.x > self.last_x + 1:
            self.facing = "right"
        elif self.rect.x < self.last_x - 1:
            self.facing = "left"
        self.last_x = self.rect.x
        
        # Movement detection
        self.is_moving = (self.rect.x != old_x)
        
        # ========================================
        # 🎬 ANIMATION UPDATE 🎬
        # ========================================
        self.frame_timer += 1
        if self.frame_timer >= self.frames_per_image:
            self.frame_timer = 0
            self.frame_index += 1
            
            current_frames = self._get_current_frames()
            if self.frame_index >= len(current_frames):
                self.frame_index = 0
        
        # Determine animation state
        if self.hit_flash_timer > 0:
            self.animation_state = "hit"
        elif self.is_moving:
            self.animation_state = "moving"
        else:
            self.animation_state = "idle"

    def _get_current_frames(self):
        """Return appropriate frame list based on state and direction"""
        if self.facing == "left":
            if self.animation_state == "hit":
                return self.hit_frames_left
            elif self.animation_state == "moving":
                return self.move_frames_left
            else:
                return self.idle_frames_left
        else:
            if self.animation_state == "hit":
                return self.hit_frames
            elif self.animation_state == "moving":
                return self.move_frames
            else:
                return self.idle_frames

    def take_damage(self, amount):
        """Handle damage with visual feedback"""
        self.health -= amount
        self.hit_flash_timer = 8  # Red flash for 8 frames
        if self.health <= 0:
            self.alive = False

    def draw(self, surface):
        """Draw animated enemy sprite"""
        # Get current frame
        current_frames = self._get_current_frames()
        current_image = current_frames[self.frame_index % len(current_frames)].copy()
        
        # Apply red hit flash
        if self.hit_flash_timer > 0:
            flash_surface = current_image.copy()
            flash_surface.fill((255, 50, 50, 120), special_flags=pygame.BLEND_ADD)
            current_image = flash_surface
        
        # Draw sprite
        surface.blit(current_image, self.rect.topleft)
        
        # Health bar
        pygame.draw.rect(surface, (100, 100, 100), (self.rect.x, self.rect.y - 8, self.rect.width, 6))
        ratio = max(0, self.health) / self.max_health
        pygame.draw.rect(surface, (230, 220, 80), (self.rect.x, self.rect.y - 8, int(self.rect.width * ratio), 6))

class HealthPickup:
    """Health pickup that drops from enemies"""
    
    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 15, y - 15, 30, 30)
        self.alive = True
        self.lifetime = 300  # 5 seconds before disappearing
        self.float_offset = 0
        self.pulse = 0
    
    def update(self):
        """Animate and update lifetime"""
        self.lifetime -= 1
        self.float_offset = math.sin(pygame.time.get_ticks() * 0.005) * 5
        self.pulse = abs(math.sin(pygame.time.get_ticks() * 0.01))
        
        if self.lifetime <= 0:
            self.alive = False
    
    def draw(self, surface):
        """Draw health pickup with glow effect"""
        draw_y = self.rect.y + self.float_offset
        
        # Outer glow
        glow_size = int(40 + (10 * self.pulse))
        glow_color = (0, 255, 100, 100)
        glow_surf = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, glow_color, (glow_size//2, glow_size//2), glow_size//2)
        surface.blit(glow_surf, (self.rect.centerx - glow_size//2, draw_y - glow_size//2 + 15))
        
        # Main cross (health symbol)
        cross_color = (0, 255, 100)
        # Vertical part
        pygame.draw.rect(surface, cross_color, (self.rect.centerx - 4, draw_y, 8, 30))
        # Horizontal part
        pygame.draw.rect(surface, cross_color, (self.rect.centerx - 15, draw_y + 11, 30, 8))
        
        # White border
        pygame.draw.rect(surface, WHITE, (self.rect.centerx - 4, draw_y, 8, 30), 2)
        pygame.draw.rect(surface, WHITE, (self.rect.centerx - 15, draw_y + 11, 30, 8), 2)
        
        # Flash when about to disappear
        if self.lifetime < 60 and pygame.time.get_ticks() % 200 < 100:
            flash_surf = pygame.Surface((40, 40), pygame.SRCALPHA)
            flash_surf.fill((255, 255, 255, 150))
            surface.blit(flash_surf, (self.rect.centerx - 20, draw_y - 5))

class DroneElf(Enemy):
    """
    Fast hovering enemy that chases the player
    """
    def __init__(self, x, y):
        super().__init__(x, y)
        self.speed = 1.3
        self.x=50
        self.y=60

        # ========================================
        # 🎨 LOAD DRONE ELF SPRITES 🎨
        # ========================================
        try:
            self.idle_frames = [
                pygame.image.load(path("elf_drone_idle1.png")).convert_alpha(),
                pygame.image.load(path("elf_drone_idle2.png")).convert_alpha(),
            ]
            self.move_frames = [
                pygame.image.load(path("elf_drone_walking1.png")).convert_alpha(),
                pygame.image.load(path("elf_drone_walking2.png")).convert_alpha(),
            ]
            self.hit_frames = [
                pygame.image.load(path("elf_drone_walking1.png")).convert_alpha(),
            ]
            
            # Scale frames to hitbox size
            self.idle_frames = [pygame.transform.scale(f, (self.x, self.y)) for f in self.idle_frames]
            self.move_frames = [pygame.transform.scale(f, (self.x, self.y)) for f in self.move_frames]
            self.hit_frames = [pygame.transform.scale(f, (self.x, self.y)) for f in self.hit_frames]
            
            # ========================================
            # 🔄 CREATE FLIPPED VERSIONS FOR LEFT-FACING 🔄
            # ========================================
            self.idle_frames_left = [pygame.transform.flip(f, True, False) for f in self.idle_frames]
            self.move_frames_left = [pygame.transform.flip(f, True, False) for f in self.move_frames]
            self.hit_frames_left = [pygame.transform.flip(f, True, False) for f in self.hit_frames]
            # (Adding attack frames placeholder to match your reference if needed)
            self.attack_frames = self.move_frames 
            self.attack_frames_left = [pygame.transform.flip(f, True, False) for f in self.attack_frames]
            
            self.using_sprites = True
        except:
            self.using_sprites = False

        # Animation state tracking
        self.animation_state = "idle"  # idle, moving, attacking, hit
        self.frame_index = 0
        self.frame_timer = 0
        self.frames_per_image = 6
        
        # 👉 DIRECTION TRACKING 👈
        self.facing = "right"
        self.last_x = x

    def update(self, player):
        # Store old X to detect movement
        old_x = self.rect.x
        
        # Use the base class movement (chasing the player)
        super().update(player)

        # Update Direction Tracking
        if self.rect.x > old_x:
            self.facing = "right"
            self.animation_state = "moving"
        elif self.rect.x < old_x:
            self.facing = "left"
            self.animation_state = "moving"
        else:
            self.animation_state = "idle"

        # Handle hit state (if you use the hit_flash_timer from the base class)
        if hasattr(self, 'hit_flash_timer') and self.hit_flash_timer > 0:
            self.animation_state = "hit"

    def draw(self, surface):
        if not self.using_sprites:
            super().draw(surface)
            return

        # 1. Select the correct frame list based on state and direction
        if self.facing == "left":
            if self.animation_state == "hit": current_list = self.hit_frames_left
            elif self.animation_state == "moving": current_list = self.move_frames_left
            else: current_list = self.idle_frames_left
        else:
            if self.animation_state == "hit": current_list = self.hit_frames
            elif self.animation_state == "moving": current_list = self.move_frames
            else: current_list = self.idle_frames

        # 2. Advance animation
        self.frame_timer += 1
        if self.frame_timer >= self.frames_per_image:
            self.frame_timer = 0
            self.frame_index = (self.frame_index + 1) % len(current_list)

        # 3. Draw the sprite
        img = current_list[self.frame_index % len(current_list)]
        surface.blit(img, self.rect)

        # 4. Draw Health Bar (standard UI)
        pygame.draw.rect(surface, (100, 100, 100), (self.rect.x, self.rect.y - 8, self.rect.width, 6))
        ratio = max(0, self.health) / 30
        pygame.draw.rect(surface, (230, 220, 80), (self.rect.x, self.rect.y - 8, int(self.rect.width * ratio), 6))

class GlitchReindeer(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.speed = 0.9
        self.dash_cooldown = 120
        self.dashing = False
        self.dash_timer = 0
        self.vx = 0
        self.vy = 0
        self.x=75
        self.y=75

        # ========================================
        # 🎨 LOAD REINDEER SPRITES 🎨
        # ========================================
        try:
            # 1. Load images using the path helper
            self.idle_frames = [
                pygame.image.load(path("reindeer_idle_side.png")).convert_alpha(),
            ]
            self.move_frames = [
                pygame.image.load(path("reindeer_walking_1.png")).convert_alpha(),
                pygame.image.load(path("reindeer_walking_2.png")).convert_alpha(),
                pygame.image.load(path("reindeer_walking_3.png")).convert_alpha(),
                pygame.image.load(path("reindeer_walking_4.png")).convert_alpha(),
                pygame.image.load(path("reindeer_walking_5.png")).convert_alpha(),
            ]
            self.hit_frames = self.move_frames

            # 2. Scale frames to hitbox size (40x50)
            self.idle_frames = [pygame.transform.scale(f, (self.x, self.y)) for f in self.idle_frames]
            self.move_frames = [pygame.transform.scale(f, (self.x, self.y)) for f in self.move_frames]
            self.hit_frames = [pygame.transform.scale(f, (self.x, self.y)) for f in self.hit_frames]

            # 3. Create Flipped Versions (Left-Facing)
            self.idle_frames_left = [pygame.transform.flip(f, True, False) for f in self.idle_frames]
            self.move_frames_left = [pygame.transform.flip(f, True, False) for f in self.move_frames]
            self.hit_frames_left = [pygame.transform.flip(f, True, False) for f in self.hit_frames]
            
            # 🔍 CRITICAL: Set flag BEFORE print
            self.using_sprites = True
            print(f"✓ GlitchReindeer sprites loaded successfully! using_sprites={self.using_sprites}")
            
        except Exception as e:
            print(f"⚠️ Reindeer images not found: {e}")
            self.using_sprites = False
            self._create_placeholder_sprites()

        # Animation state
        self.animation_state = "idle"
        self.frame_index = 0
        self.frame_timer = 0
        self.frames_per_image = 5
        self.facing = "right"
        
        # 🔍 DEBUG: Verify flag is still True
        print(f"   Final using_sprites value: {self.using_sprites}")
        print(f"   idle_frames count: {len(self.idle_frames)}")
        print(f"   move_frames count: {len(self.move_frames)}")
    
    def _create_placeholder_sprites(self):
        """Create placeholder if sprites fail to load"""
        placeholder = pygame.Surface((40, 50), pygame.SRCALPHA)
        pygame.draw.rect(placeholder, (200, 120, 80), placeholder.get_rect())
        
        self.idle_frames = [placeholder]
        self.move_frames = [placeholder]
        self.hit_frames = [placeholder]
        
        self.idle_frames_left = [placeholder]
        self.move_frames_left = [placeholder]
        self.hit_frames_left = [placeholder]

    def update(self, player):
        old_x = self.rect.x
        
        # Dash Logic
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1
            px, py = player.rect.center
            if self.rect.x < px:
                self.rect.x += self.speed
            else:
                self.rect.x -= self.speed
            if self.rect.y < py:
                self.rect.y += self.speed
            else:
                self.rect.y -= self.speed
        else:
            if not self.dashing:
                self.dashing = True
                self.dash_timer = 25
                dx = player.rect.centerx - self.rect.centerx
                dy = player.rect.centery - self.rect.centery
                dist = math.hypot(dx, dy) or 1
                self.vx = int(round(8 * dx / dist))
                self.vy = int(round(8 * dy / dist))
                
            if self.dash_timer > 0:
                self.rect.x += self.vx
                self.rect.y += self.vy
                self.dash_timer -= 1
            else:
                self.dashing = False
                self.dash_cooldown = random.randint(100, 160)

        # Update direction & animation state
        if self.rect.x > old_x:
            self.facing = "right"
            self.animation_state = "moving"
        elif self.rect.x < old_x:
            self.facing = "left"
            self.animation_state = "moving"
        else:
            self.animation_state = "idle"

    def draw(self, surface):
        # 🔍 DEBUG: Print FIRST THING in draw
        
        if self.using_sprites:
            # 1. Select the correct list
            if self.facing == "left":
                if self.animation_state == "moving": 
                    current = self.move_frames_left
                else: 
                    current = self.idle_frames_left
            else:
                if self.animation_state == "moving": 
                    current = self.move_frames
                else: 
                    current = self.idle_frames
            
            # 2. Animate
            self.frame_timer += 1
            if self.frame_timer >= self.frames_per_image:
                self.frame_timer = 0
                self.frame_index = (self.frame_index + 1) % len(current)
            
            # 3. Get current image
            current_image = current[self.frame_index % len(current)].copy()
            
            # 4. Apply dash glow
            if self.dashing:
                dash_surface = current_image.copy()
                dash_surface.fill((255, 200, 0, 80), special_flags=pygame.BLEND_ADD)
                current_image = dash_surface
            
            # 5. Draw the sprite
            surface.blit(current_image, self.rect)
            
            
            # 6. Health bar
            pygame.draw.rect(surface, (100, 100, 100), (self.rect.x, self.rect.y - 8, self.rect.width, 6))
            ratio = max(0, self.health) / 30
            pygame.draw.rect(surface, (200, 120, 80), (self.rect.x, self.rect.y - 8, int(self.rect.width * ratio), 6))
            
        else:
            print("   → Drawing RECTANGLE (fallback)")
            # Fallback to Orange Rectangle
            pygame.draw.rect(surface, (200, 120, 80), self.rect)
            
            # Health bar
            pygame.draw.rect(surface, (100, 100, 100), (self.rect.x, self.rect.y - 8, self.rect.width, 6))
            ratio = max(0, self.health) / 30
            pygame.draw.rect(surface, (230, 220, 80), (self.rect.x, self.rect.y - 8, int(self.rect.width * ratio), 6))

        
class SecurityBot(Enemy):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.fire_cd = 70
        self.projectiles = []
        self.x=50
        self.y=60
        base_projectile_damage = 8
        _, scaled_projectile_damage = DifficultyManager.apply_enemy_stats(0, base_projectile_damage)
        self.projectile_damage = scaled_projectile_damage
        
        
        # ========================================
        # 🎨 LOAD SECURITY BOT SPRITES 🎨
        # ========================================
        try:
            # 1. Load the images
            self.idle_frames = [
                pygame.image.load(path("security_idle.png")).convert_alpha(),
            ]
            self.move_frames = [
                pygame.image.load(path("security_walking.png")).convert_alpha(),
            ]
            
            # ⚠️ FIX: Define attack_frames BEFORE trying to use it
            self.attack_frames = self.idle_frames  # Reuse idle for attack
            self.hit_frames = self.idle_frames      # Reuse idle for hit

            # 2. Scale frames to hitbox size (40x50)
            self.idle_frames = [pygame.transform.scale(f, (self.x, self.y)) for f in self.idle_frames]
            self.move_frames = [pygame.transform.scale(f, (self.x, self.y)) for f in self.move_frames]
            self.attack_frames = [pygame.transform.scale(f, (self.x, self.y)) for f in self.attack_frames]
            self.hit_frames = [pygame.transform.scale(f, (self.x, self.y)) for f in self.hit_frames]
            
            # 3. Create Flipped Versions (Left-Facing)
            self.idle_frames_left = [pygame.transform.flip(f, True, False) for f in self.idle_frames]
            self.move_frames_left = [pygame.transform.flip(f, True, False) for f in self.move_frames]
            self.attack_frames_left = [pygame.transform.flip(f, True, False) for f in self.attack_frames]
            self.hit_frames_left = [pygame.transform.flip(f, True, False) for f in self.hit_frames]
            
            self.using_sprites = True
            print("✓ SecurityBot sprites loaded successfully!")
            
        except Exception as e:
            # If images are missing, we use this flag to draw rectangles instead
            print(f"⚠️ SecurityBot images not found: {e}")
            self.using_sprites = False
            
            # ⚠️ FIX: Create placeholder frames even if loading fails
            self._create_placeholder_sprites()

        # Animation state
        self.animation_state = "idle"
        self.frame_index = 0
        self.frame_timer = 0
        self.frames_per_image = 6
        
        # Direction Tracking
        self.facing = "right"
    
    def _create_placeholder_sprites(self):
        """Create placeholder if sprites fail to load"""
        placeholder = pygame.Surface((40, 50), pygame.SRCALPHA)
        pygame.draw.rect(placeholder, (160, 80, 220), placeholder.get_rect())
        
        self.idle_frames = [placeholder]
        self.move_frames = [placeholder]
        self.attack_frames = [placeholder]
        self.hit_frames = [placeholder]
        
        self.idle_frames_left = [placeholder]
        self.move_frames_left = [placeholder]
        self.attack_frames_left = [placeholder]
        self.hit_frames_left = [placeholder]

    def update(self, player):
        old_x = self.rect.x
        
        # Logic: Back away if too close, otherwise chase
        dist = math.hypot(player.rect.centerx - self.rect.centerx, player.rect.centery - self.rect.centery)
        
        if dist < 220:
            # Retreating logic
            if player.rect.centerx < self.rect.centerx:
                self.rect.x += self.speed
            else:
                self.rect.x -= self.speed
        else:
            # Base chase logic
            super().update(player)

        # 👉 UPDATE DIRECTION
        if self.rect.x > old_x:
            self.facing = "right"
            self.animation_state = "moving"
        elif self.rect.x < old_x:
            self.facing = "left"
            self.animation_state = "moving"
        else:
            self.animation_state = "idle"

        # Shooting Logic
        if self.fire_cd > 0:
            self.fire_cd -= 1
        else:
            self.fire_cd = random.randint(90, 140)
            self.animation_state = "attack" # Briefly switch to attack state
            dx = player.rect.centerx - self.rect.centerx
            dy = player.rect.centery - self.rect.centery
            dist = math.hypot(dx, dy) or 1
            vx = int(round(6 * dx / dist))
            vy = int(round(6 * dy / dist))
            self.projectiles.append(EnemyProjectile(self.rect.centerx, self.rect.centery, vx, vy))

        # Projectile updates
        for p in list(self.projectiles):
            p.update()
            if not p.alive:
                try: 
                    self.projectiles.remove(p)
                except: 
                    pass

    def draw(self, surface):
        if self.using_sprites:
            # 1. Select the correct list
            if self.facing == "left":
                if self.animation_state == "moving": 
                    current = self.move_frames_left
                elif self.animation_state == "attack": 
                    current = self.attack_frames_left
                else: 
                    current = self.idle_frames_left
            else:
                if self.animation_state == "moving": 
                    current = self.move_frames
                elif self.animation_state == "attack": 
                    current = self.attack_frames
                else: 
                    current = self.idle_frames
            
            # 2. Animate
            self.frame_timer += 1
            if self.frame_timer >= self.frames_per_image:
                self.frame_timer = 0
                self.frame_index = (self.frame_index + 1) % len(current)
            
            # 3. Draw the sprite
            current_image = current[self.frame_index % len(current)]
            surface.blit(current_image, self.rect)
        else:
            # Fallback to Purple Rectangle
            pygame.draw.rect(surface, (160, 80, 220), self.rect)
        
        # Always draw projectiles
        for p in self.projectiles:
            p.draw(surface)

class EnemyProjectile:
    def __init__(self, x, y, vx, vy):
        self.rect = pygame.Rect(x - 6, y - 6, 12, 12)
        self.vx = vx
        self.vy = vy
        self.alive = True
        self.timer = 150

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        self.timer -= 1
        if self.timer <= 0:
            self.alive = False

    def draw(self, surface):
        pygame.draw.rect(surface, BLUE, self.rect)

# ---------------------------
# Midboss (HoloBeast)
# ---------------------------

# ============================================
# NEW: ElectricBolt Projectile Class
# ============================================

class ElectricBolt:
    """
    Electric projectile that applies damage over time on hit.
    
    Attributes:
        rect: Collision rectangle
        vx, vy: Velocity components
        damage: Initial impact damage
        dot_damage: Damage per tick over time
        dot_duration: How long DOT lasts (in frames)
        alive: Whether projectile is active
        lifetime: Max frames before despawn
        particles: Visual effect particles
    """
    
    def __init__(self, x, y, target_x, target_y, damage=5, dot_damage=2, dot_duration=120):
        self.rect = pygame.Rect(x - 8, y - 8, 16, 16)
        
        # Calculate velocity toward target
        dx = target_x - x
        dy = target_y - y
        dist = math.hypot(dx, dy) or 1
        speed = 5
        self.vx = speed * dx / dist
        self.vy = speed * dy / dist
        
        # Damage properties
        self.damage = damage
        self.dot_damage = dot_damage
        self.dot_duration = dot_duration  # 120 frames = 2 seconds at 60 FPS
        
        # State
        self.alive = True
        self.lifetime = 180  # 3 seconds max
        
        # Visual effects
        self.particles = []
        self.color = (100, 200, 255)  # Electric blue
        
    def update(self):
        """Update projectile position and lifetime"""
        self.rect.x += int(self.vx)
        self.rect.y += int(self.vy)
        
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.alive = False
            
        # Bounds check
        if not pygame.Rect(0, 0, 1000, 700).colliderect(self.rect):
            self.alive = False
            
        # Update particles for trail effect
        if random.random() < 0.3:
            self.particles.append({
                'x': self.rect.centerx,
                'y': self.rect.centery,
                'life': 15,
                'offset_x': random.uniform(-2, 2),
                'offset_y': random.uniform(-2, 2)
            })
        
        for particle in self.particles[:]:
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.particles.remove(particle)
    
    def draw(self, surface):
        """Draw the electric bolt with effects"""
        # Draw particle trail
        for particle in self.particles:
            alpha = int(255 * (particle['life'] / 15))
            color = (100, 200, 255, alpha)
            pos = (int(particle['x'] + particle['offset_x']), 
                   int(particle['y'] + particle['offset_y']))
            pygame.draw.circle(surface, self.color, pos, 3)
        
        # Draw main bolt (pulsing effect)
        pulse = 1 + 0.3 * math.sin(pygame.time.get_ticks() * 0.01)
        size = int(8 * pulse)
        
        # Outer glow
        pygame.draw.circle(surface, (150, 220, 255), self.rect.center, size + 2)
        # Inner core
        pygame.draw.circle(surface, (200, 240, 255), self.rect.center, size)
        # Lightning effect lines
        for _ in range(2):
            offset_x = random.randint(-4, 4)
            offset_y = random.randint(-4, 4)
            pygame.draw.line(surface, (255, 255, 255), 
                           self.rect.center,
                           (self.rect.centerx + offset_x, self.rect.centery + offset_y), 1)


# ============================================
# ENHANCED: HoloBeast Class with Electric Attacks AND Animations
# ============================================

class HoloBeast:
    "Mid boss"
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 140, 120)
        self.phase = 1
        self.timer = 0
        self.alive = True
        # Base stats + difficulty scaling
        base_health = 250
        base_contact_damage = 3
        base_bolt_damage = 5
        base_bolt_dot_damage = 2
        
        self.max_health = DifficultyManager.apply_boss_stats(base_health)
        self.health = self.max_health
        
        damage_mult = DifficultyManager.get_multiplier('boss_damage_multiplier')
        self.contact_damage = int(base_contact_damage * damage_mult)
        self.bolt_damage = int(base_bolt_damage * damage_mult)
        self.bolt_dot_damage = int(base_bolt_dot_damage * damage_mult)
        
        # ========================================
        # 🎨 ANIMATION SYSTEM - LOAD YOUR SPRITES HERE 🎨
        # ========================================
        
    # IDLE ANIMATION FRAMES (floating/breathing)
        self.idle_frames = [
            pygame.image.load(path("Holobeast_idle1.png")).convert_alpha(),
            pygame.image.load(path("Holobeast_idle2.png")).convert_alpha(),
        ]
        
        # MOVING/CHASING ANIMATION FRAMES
        self.move_frames = [
            pygame.image.load(path("Holobeast_walking1.png")).convert_alpha(),
            pygame.image.load(path("Holobeast_walking2.png")).convert_alpha(),
            pygame.image.load(path("Holobeast_walking3.png")).convert_alpha(),
            pygame.image.load(path("Holobeast_walking4.png")).convert_alpha(),
            pygame.image.load(path("Holobeast_walking5.png")).convert_alpha(),
            pygame.image.load(path("Holobeast_walking6.png")).convert_alpha(),
        ]
        
        # ATTACK ANIMATION FRAMES (charging/firing)
        self.attack_frames = [
            pygame.image.load(path("Holobeast_attack1.png")).convert_alpha(),
            pygame.image.load(path("Holobeast_attack2.png")).convert_alpha(),
        ]
        
        # HIT REACTION ANIMATION (when taking damage)
        self.hit_frames = [
            pygame.image.load(path("Holobeast_walking4.png")).convert_alpha(),
        ]

        # Scale all frames to desired size
        frame_width, frame_height = 140, 120  # ← ADJUST SIZE HERE
        self.idle_frames = [pygame.transform.scale(f, (frame_width, frame_height)) for f in self.idle_frames]
        self.move_frames = [pygame.transform.scale(f, (frame_width, frame_height)) for f in self.move_frames]
        self.attack_frames = [pygame.transform.scale(f, (frame_width, frame_height)) for f in self.attack_frames]
        self.hit_frames = [pygame.transform.scale(f, (frame_width, frame_height)) for f in self.hit_frames]
        
        # ========================================
        # 🔄 CREATE FLIPPED VERSIONS FOR LEFT-FACING 🔄
        # ========================================
        self.idle_frames_left = [pygame.transform.flip(f, True, False) for f in self.idle_frames]
        self.move_frames_left = [pygame.transform.flip(f, True, False) for f in self.move_frames]
        self.attack_frames_left = [pygame.transform.flip(f, True, False) for f in self.attack_frames]
        self.hit_frames_left = [pygame.transform.flip(f, True, False) for f in self.hit_frames]
        # ========================================
        
        # FALLBACK: If no images exist, create placeholder colored rectangles
        if not self.idle_frames:
            self.idle_frames = [self._create_placeholder_frame((150, 40, 200))]
            self.idle_frames_left = [self._create_placeholder_frame((150, 40, 200))]
        if not self.move_frames:
            self.move_frames = [self._create_placeholder_frame((180, 60, 220))]
            self.move_frames_left = [self._create_placeholder_frame((180, 60, 220))]
        if not self.attack_frames:
            self.attack_frames = [self._create_placeholder_frame((100, 150, 255))]
            self.attack_frames_left = [self._create_placeholder_frame((100, 150, 255))]
        if not self.hit_frames:
            self.hit_frames = [self._create_placeholder_frame((255, 100, 100))]
            self.hit_frames_left = [self._create_placeholder_frame((255, 100, 100))]
        
        # Animation state tracking
        self.animation_state = "idle"  # idle, moving, attacking, hit
        self.frame_index = 0
        self.frame_timer = 0
        self.frames_per_image = 6  # ← Speed of animation (lower = faster)
        self.animation_locked = False  # Lock animation during attacks/hits
        self.animation_lock_timer = 0
        
        # ========================================
        # 👉 DIRECTION TRACKING 👈
        # ========================================
        self.facing = "right"  # Current direction: "right" or "left"
        self.last_x = x  # Track previous X position to detect direction changes
        # ========================================
        
        # Attack system
        self.electric_bolts = []
        self.fire_cooldown = 0
        self.fire_rate = {1: 90, 2: 60, 3: 30}  # Frames between attacks per phase
        
        # Movement
        self.speed = {1: 2, 2: 2, 3: 2}  # Speed per phase
        self.move_pattern = 0
        self.is_moving = False  # Track if actually moving this frame
        
        # Illusions (kept from original)
        self.illusions = []
        self.illusion_cooldown = 0
        
        # Visual effects
        self.charge_effect = 0  # Charging animation before firing
        self.hit_flash_timer = 0  # Flash when taking damage
        
    def _create_placeholder_frame(self, color):
        """Create a colored placeholder if sprite files don't exist"""
        surface = pygame.Surface((140, 120), pygame.SRCALPHA)
        pygame.draw.rect(surface, color, surface.get_rect(), border_radius=15)
        pygame.draw.rect(surface, (255, 255, 255), surface.get_rect(), 3, border_radius=15)
        return surface
        
    def update(self, player):
        """Main update loop with phase-based behavior and animation"""
        self.timer -= 1
        self.fire_cooldown -= 1
        self.illusion_cooldown -= 1
        self.charge_effect = max(0, self.charge_effect - 1)
        self.hit_flash_timer = max(0, self.hit_flash_timer - 1)
        
        # ========================================
        # 🎬 ANIMATION UPDATE SYSTEM 🎬
        # ========================================
        
        # Handle animation locking (for attack/hit animations that must complete)
        if self.animation_locked:
            self.animation_lock_timer -= 1
            if self.animation_lock_timer <= 0:
                self.animation_locked = False
                self.animation_state = "idle"  # Return to idle after locked animation
        
        # Update frame index based on timer
        self.frame_timer += 1
        if self.frame_timer >= self.frames_per_image:
            self.frame_timer = 0
            self.frame_index += 1
            
            # Get current frame list based on state
            current_frames = self._get_current_frames()
            
            # Loop animation
            if self.frame_index >= len(current_frames):
                self.frame_index = 0
                
                # If animation was locked, unlock after one complete cycle
                if self.animation_locked:
                    self.animation_lock_timer = 0
        
        # Track movement for animation (before updating position)
        old_x, old_y = self.rect.x, self.rect.y
        
        # ========================================
        # 🔄 DETECT DIRECTION CHANGE BASED ON X MOVEMENT 🔄
        # ========================================
        # Update facing direction based on X-axis movement
        if self.rect.x > self.last_x + 1:  # Moving right (threshold to avoid jitter)
            self.facing = "right"
        elif self.rect.x < self.last_x - 1:  # Moving left
            self.facing = "left"
        # If movement is less than threshold, keep current facing
        
        # Store current position for next frame's comparison
        self.last_x = self.rect.x
        # ========================================
        
        # Phase transitions
        if self.health < 175 and self.phase == 1:
            self.phase = 2
            self.fire_cooldown = 30  # Quick first attack in new phase
        if self.health < 80 and self.phase == 2:
            self.phase = 3
            self.fire_cooldown = 15
            
        # Phase-specific behavior
        self._update_movement(player)
        self._update_attacks(player)
        self._update_illusions(player)
        
        # ========================================
        # 🎬 DETERMINE ANIMATION STATE 🎬
        # ========================================
        
        if not self.animation_locked:
            # Check if actually moved this frame
            self.is_moving = (self.rect.x != old_x or self.rect.y != old_y)
            
            if self.charge_effect > 0:
                self.animation_state = "attacking"
            elif self.is_moving:
                self.animation_state = "moving"
            else:
                self.animation_state = "idle"
        
        # ========================================
        
        # Update projectiles
        for bolt in self.electric_bolts[:]:
            bolt.update()
            if not bolt.alive:
                self.electric_bolts.remove(bolt)
    
    def _get_current_frames(self):
        """
        Return the appropriate frame list based on current animation state AND facing direction
        
        ========================================
        🔄 DIRECTION-AWARE FRAME SELECTION 🔄
        ========================================
        """
        # Select frame set based on facing direction
        if self.facing == "left":
            if self.animation_state == "attacking":
                return self.attack_frames_left
            elif self.animation_state == "moving":
                return self.move_frames_left
            elif self.animation_state == "hit":
                return self.hit_frames_left
            else:  # idle
                return self.idle_frames_left
        else:  # facing right
            if self.animation_state == "attacking":
                return self.attack_frames
            elif self.animation_state == "moving":
                return self.move_frames
            elif self.animation_state == "hit":
                return self.hit_frames
            else:  # idle
                return self.idle_frames
    
    def _update_movement(self, player):
        """Phase-based movement patterns"""
        current_speed = self.speed[self.phase]
        
        if self.phase == 1:
            # Simple chase
            self.rect.x += (1 if player.rect.centerx > self.rect.centerx else -1) * current_speed
            self.rect.y += (1 if player.rect.centery > self.rect.centery else -1) * current_speed
            
        elif self.phase == 2:
            # Circle strafe while chasing
            if self.timer <= 0:
                self.move_pattern = random.randint(0, 1)
                self.timer = 60
            
            dx = 1 if player.rect.centerx > self.rect.centerx else -1
            dy = 1 if player.rect.centery > self.rect.centery else -1
            
            if self.move_pattern == 0:
                self.rect.x += dx * current_speed
                self.rect.y += -dy * current_speed  # Perpendicular movement
            else:
                self.rect.x += dx * current_speed
                self.rect.y += dy * current_speed
                
        elif self.phase == 3:
            # Aggressive erratic movement
            if self.timer <= 0:
                self.timer = 20
                # Random dash
                angle = random.uniform(0, 2 * math.pi)
                self.rect.x += int(math.cos(angle) * 30)
                self.rect.y += int(math.sin(angle) * 30)
            
            # Still chase player
            self.rect.x += (1 if player.rect.centerx > self.rect.centerx else -1) * current_speed
            self.rect.y += (1 if player.rect.centery > self.rect.centery else -1) * current_speed
        
        # Keep in bounds
        self.rect.clamp_ip(pygame.Rect(0, 50, 1000, 600))
    
    def _update_attacks(self, player):
        """Phase-based attack patterns"""
        if self.fire_cooldown <= 0:
            self.charge_effect = 15  # Visual charging indicator
            
            # ========================================
            # 🎬 TRIGGER ATTACK ANIMATION 🎬
            # ========================================
            self.animation_state = "attacking"
            self.animation_locked = True
            self.animation_lock_timer = len(self.attack_frames) * self.frames_per_image
            self.frame_index = 0
            # ========================================
            
            if self.phase == 1:
                # Single bolt
                self._fire_bolt_at(player.rect.centerx, player.rect.centery)
                self.fire_cooldown = self.fire_rate[1]
                
            elif self.phase == 2:
                # Triple burst
                for i in range(3):
                    angle_offset = (i - 1) * 0.3  # Spread pattern
                    target_x = player.rect.centerx + math.cos(angle_offset) * 50
                    target_y = player.rect.centery + math.sin(angle_offset) * 50
                    self._fire_bolt_at(target_x, target_y, delay=i * 5)
                self.fire_cooldown = self.fire_rate[2]
                
            elif self.phase == 3:
                # Rapid barrage (5 bolts in random spread)
                for i in range(5):
                    spread = 80
                    target_x = player.rect.centerx + random.randint(-spread, spread)
                    target_y = player.rect.centery + random.randint(-spread, spread)
                    self._fire_bolt_at(target_x, target_y, delay=i * 3)
                self.fire_cooldown = self.fire_rate[3]
    
    def _fire_bolt_at(self, target_x, target_y, delay=0):
        """Fire an electric bolt toward target position"""
        if delay == 0:
            bolt = ElectricBolt(
                self.rect.centerx, 
                self.rect.centery,
                target_x,
                target_y,
                damage=5,
                dot_damage=2,
                dot_duration=120  # 2 seconds
            )
            self.electric_bolts.append(bolt)
            sound_manager.play("electric_bolt")
    
    def _update_illusions(self, player):
        """Create illusions in phase 2 and 3"""
        if self.phase >= 2 and self.illusion_cooldown <= 0:
            if len(self.illusions) < 2:
                offset_x = random.randint(-150, 150)
                offset_y = random.randint(-150, 150)
                illusion_rect = pygame.Rect(
                    self.rect.x + offset_x,
                    self.rect.y + offset_y,
                    self.rect.width,
                    self.rect.height
                )
                self.illusions.append(illusion_rect)
                self.illusion_cooldown = 180
        
        # Remove illusions after some time
        if random.random() < 0.01 and self.illusions:
            self.illusions.pop(0)
    
    def take_damage(self, amount):
        """
        Handle damage taken with animation feedback
        
        ========================================
        🎬 TRIGGER HIT ANIMATION 🎬
        ========================================
        """
        self.health -= amount
        self.hit_flash_timer = 8  # Flash for visual feedback
        
        # Trigger hit animation (brief, doesn't lock movement)
        if not self.animation_locked:  # Don't interrupt attack animations
            self.animation_state = "hit"
            self.frame_index = 0
            # Don't lock - let it blend back naturally
        
        if self.health <= 0:
            self.alive = False
            self.health = 0
    
    def draw(self, surface):
        """
        Draw the HoloBeast with animated sprites and effects
        
        ========================================
        🖼️ SPRITE RENDERING SYSTEM 🖼️
        ========================================
        """
        
        # Get current animation frame
        current_frames = self._get_current_frames()
        current_image = current_frames[self.frame_index % len(current_frames)].copy()
        
        # Apply visual effects to the sprite
        
        # 1. Hit flash effect (red tint) - ONLY VISUAL EFFECT NOW
        if self.hit_flash_timer > 0:
            flash_surface = current_image.copy()
            flash_surface.fill((255, 50, 50, 100), special_flags=pygame.BLEND_ADD)
            current_image = flash_surface
        
        # REMOVED: Charging effect (blue glow)
        # REMOVED: Phase-based color tint
        
        # 2. Floating/breathing effect (subtle y-offset)
        if self.animation_state == "idle":
            float_offset = int(math.sin(pygame.time.get_ticks() * 0.003) * 5)
        else:
            float_offset = 0
        
        # Draw the main sprite
        draw_x = self.rect.x
        draw_y = self.rect.y + float_offset
        surface.blit(current_image, (draw_x, draw_y))
        
        # ========================================
        
        # REMOVED: Charging glow ring effect
        
        # Draw illusions (semi-transparent copies)
        for ill in self.illusions:
            # Create a transparent copy of current frame for illusions
            illusion_surface = current_image.copy()
            illusion_surface.set_alpha(100)
            surface.blit(illusion_surface, ill.topleft)
            pygame.draw.rect(surface, (200, 100, 200), ill, 2, border_radius=10)
        
        # Health bar
        bar_width = self.rect.width
        bar_height = 8
        bar_x = self.rect.x
        bar_y = self.rect.y - 12
        
        pygame.draw.rect(surface, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height))
        ratio = max(0, self.health) / self.max_health
        
        # Color based on phase
        if self.phase == 1:
            bar_color = (230, 220, 80)  # Yellow
        elif self.phase == 2:
            bar_color = (255, 150, 50)  # Orange
        else:
            bar_color = (255, 50, 50)  # Red
            
        pygame.draw.rect(surface, bar_color, 
                        (bar_x, bar_y, int(bar_width * ratio), bar_height))
        
        # Phase indicator
        phase_text = f"PHASE {self.phase}"
        font = pygame.font.SysFont("Arial", 14, bold=True)
        text_surf = font.render(phase_text, True, (255, 255, 255))
        surface.blit(text_surf, (bar_x, bar_y - 18))
        
        # Animation state debug (optional - remove in production)
        # debug_text = f"{self.animation_state.upper()} [{self.frame_index}/{len(current_frames)-1}]"
        # debug_surf = font.render(debug_text, True, (255, 255, 0))
        # surface.blit(debug_surf, (bar_x, bar_y + bar_height + 2))
        
        # Draw electric bolts
        for bolt in self.electric_bolts:
            bolt.draw(surface)


# ============================================
# PLAYER DOT STATUS EFFECT TRACKING
# ============================================

class DOTEffect:
    """Handles damage over time"""
    def __init__(self, damage_per_tick, duration):
        self.damage = damage_per_tick
        self.duration = duration
        self.tick_rate = 30  # Every 0.5 seconds
        self.tick_timer = 0
    
    def update(self):
        self.duration -= 1
        self.tick_timer += 1
        if self.tick_timer >= self.tick_rate:
            self.tick_timer = 0
            return self.damage
        return 0
    
    def is_expired(self):
        return self.duration <= 0


# ---------------------------
# Final Boss (Harmonizer)
# ---------------------------

class Harmonizer:
    """
    Final boss with complete animation system and phase mechanics
    """
    
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 180, 220)
        self.phase = 1
        self.timer = 0
        self.alive = True
        self.chain_cd = 300
        self.laser_timer = 0

        base_health = 1200
        base_projectile_damage = 15
        
        self.max_health = DifficultyManager.apply_boss_stats(base_health)
        self.health = self.max_health
        
        damage_mult = DifficultyManager.get_multiplier('boss_damage_multiplier')
        self.projectile_damage = int(base_projectile_damage * damage_mult)
        
        
        # ========================================
        # 🎨 ANIMATION SYSTEM - SPRITE LOADING 🎨
        # ========================================
        
        # IDLE ANIMATION FRAMES (breathing/floating)
        self.idle_frames = []
        try:
            self.idle_frames = [
                pygame.image.load(path("Hormonizer_idle.png")).convert_alpha(),
                pygame.image.load(path("Hormonizer_idle2.png")).convert_alpha(),
            ]
            # Scale all frames to boss size
            self.idle_frames = [pygame.transform.scale(f, (180, 220)) for f in self.idle_frames]
        except Exception as e:
            print(f"Hormonizer Idle load error: {e}")
        
        # ATTACKING ANIMATION FRAMES (charging/releasing energy)
        self.attack_frames = []
        try:
            self.attack_frames = [
                pygame.image.load(path("Hormonizer_attack3.png")).convert_alpha(),
                pygame.image.load(path("Hormonizer_attack2.png")).convert_alpha(),
                pygame.image.load(path("Hormonizer_attack3.png")).convert_alpha(),
            ]
            self.attack_frames = [pygame.transform.scale(f, (180, 220)) for f in self.attack_frames]
        except Exception as e:
            print(f"Hormonizer Attack load error: {e}")
        
        # HIT ANIMATION FRAMES (damage reaction)
        self.hit_frames = []
        try:
            self.hit_frames = [
                pygame.image.load(path("harmonizer_hit_1.png")).convert_alpha(),
                pygame.image.load(path("harmonizer_hit_2.png")).convert_alpha(),
            ]
            self.hit_frames = [pygame.transform.scale(f, (180, 220)) for f in self.hit_frames]
        except Exception as e:
            print(f"Harmonizer Hit load error: {e}")
        
        # SHIELD ANIMATION FRAMES (invulnerable state - Phase 3)
        self.shield_frames = []
        try:
            self.shield_frames = [
                pygame.image.load(path("Hormonizer_idle.png")).convert_alpha(),
            ]
            self.shield_frames = [pygame.transform.scale(f, (180, 220)) for f in self.shield_frames]
        except Exception as e:
            print(f"Harmonizer Shield load error: {e}")
        
        # Create placeholder sprites if none loaded
        self._create_placeholder_sprites()
        
        # ========================================
        # 🎬 ANIMATION STATE MACHINE 🎬
        # ========================================
        
        self.animation_state = "idle"  # Current state: idle, attacking, hit, shield
        self.frame_index = 0           # Which frame we're currently on
        self.frame_timer = 0           # Counter for frame switching
        self.frames_per_image = 8      # ← ADJUST: Lower = faster animation
        
        # Animation locking (prevents interruption during important animations)
        self.animation_locked = False
        self.animation_lock_timer = 0
        
        # Visual effect timers
        self.hit_flash_timer = 0       # Red flash when taking damage
        self.attack_glow_timer = 0     # Glow effect during attacks
        self.shield_active = False     # Whether shield is up (Phase 3)
        self.shield_timer = 0
        
        # Phase transition tracking
        self.previous_phase = 1
        
    def _create_placeholder_sprites(self):
        """
        Create colored placeholder sprites if image files don't exist.
        This ensures the game doesn't crash if sprites are missing.
        """
        
        # IDLE - Cyan rectangle
        if not self.idle_frames:
            idle_surface = pygame.Surface((180, 220), pygame.SRCALPHA)
            pygame.draw.rect(idle_surface, (20, 180, 220), idle_surface.get_rect(), border_radius=20)
            pygame.draw.rect(idle_surface, (100, 220, 255), idle_surface.get_rect(), 4, border_radius=20)
            self.idle_frames = [idle_surface]
        
        # ATTACKING - Bright cyan with glow
        if not self.attack_frames:
            attack_surface = pygame.Surface((180, 220), pygame.SRCALPHA)
            pygame.draw.rect(attack_surface, (50, 220, 255), attack_surface.get_rect(), border_radius=20)
            pygame.draw.rect(attack_surface, (150, 240, 255), attack_surface.get_rect(), 5, border_radius=20)
            self.attack_frames = [attack_surface]
        
        # HIT - Red flash
        if not self.hit_frames:
            hit_surface = pygame.Surface((180, 220), pygame.SRCALPHA)
            pygame.draw.rect(hit_surface, (255, 100, 100), hit_surface.get_rect(), border_radius=20)
            pygame.draw.rect(hit_surface, (255, 150, 150), hit_surface.get_rect(), 4, border_radius=20)
            self.hit_frames = [hit_surface]
        
        # SHIELD - Yellow/gold with hexagon pattern
        if not self.shield_frames:
            shield_surface = pygame.Surface((180, 220), pygame.SRCALPHA)
            pygame.draw.rect(shield_surface, (255, 220, 100), shield_surface.get_rect(), border_radius=20)
            pygame.draw.rect(shield_surface, (255, 255, 150), shield_surface.get_rect(), 5, border_radius=20)
            self.shield_frames = [shield_surface]

    def update(self, player):
        """
        Main update loop with animation system integration
        """
        # Decrement timers
        self.timer -= 1
        self.hit_flash_timer = max(0, self.hit_flash_timer - 1)
        self.attack_glow_timer = max(0, self.attack_glow_timer - 1)
        
        # ========================================
        # 💀 PHASE TRANSITIONS 💀
        # ========================================
        
        # Track phase changes for visual feedback
        old_phase = self.phase
        
        if self.health < 800:  # Was 420, increased for 1200 HP
            self.phase = 2
        if self.health < 400:  # Was 200, increased for 1200 HP
            self.phase = 3
        
        # Phase transition effects
        if self.phase != old_phase:
            self.previous_phase = old_phase
            self._on_phase_change()
        
        # ========================================
        # 🎬 ANIMATION STATE MACHINE UPDATE 🎬
        # ========================================
        
        # Handle animation locking (for attacks that must complete)
        if self.animation_locked:
            self.animation_lock_timer -= 1
            if self.animation_lock_timer <= 0:
                self.animation_locked = False
                self.animation_state = "idle"  # Return to idle after locked animation
        
        # Update frame index based on timer
        self.frame_timer += 1
        if self.frame_timer >= self.frames_per_image:
            self.frame_timer = 0
            self.frame_index += 1
            
            # Get current frame list based on state
            current_frames = self._get_current_frames()
            
            # Loop animation (wrap around to start)
            if self.frame_index >= len(current_frames):
                self.frame_index = 0
                
                # If animation was locked, unlock after one complete cycle
                if self.animation_locked:
                    self.animation_lock_timer = 0
        
        # ========================================
        # ⚔️ PHASE-BASED BEHAVIOR ⚔️
        # ========================================
        
        if self.phase == 1:
            # Phase 1: Basic attacks
            if self.timer <= 0:
                self.timer = 90
                self._trigger_attack_animation()
                
        elif self.phase == 2:
            # Phase 2: Laser attacks
            if self.laser_timer <= 0:
                self.laser_timer = 300
                self._trigger_attack_animation()
            else:
                self.laser_timer -= 1
                
        elif self.phase == 3:
            # Phase 3: Chain bind + shield mechanics
            
            # Shield mechanic
            if self.shield_active:
                self.shield_timer -= 1
                if not self.animation_locked:
                    self.animation_state = "shield"
                if self.shield_timer <= 0:
                    self.shield_active = False
            
            # Chain bind attack
            if self.chain_cd <= 0:
                self.chain_cd = 400
                self._trigger_attack_animation()
                return "bind"
            else:
                self.chain_cd -= 1
        
        return None
    
    def _on_phase_change(self):
        """
        Trigger special effects when phase changes
        """
        # Activate shield on Phase 3 entry
        if self.phase == 3:
            self.shield_active = True
            self.shield_timer = 120  # 2 seconds of invulnerability
            self.animation_state = "shield"
            self.frame_index = 0
    
    def _trigger_attack_animation(self):
        """
        Start the attack animation and lock it until completion
        """
        if not self.animation_locked:
            self.animation_state = "attacking"
            self.animation_locked = True
            self.animation_lock_timer = len(self.attack_frames) * self.frames_per_image
            self.frame_index = 0
            self.attack_glow_timer = 30  # Glow effect during attack
    
    def _get_current_frames(self):
        """
        Return the appropriate frame list based on current animation state
        """
        if self.animation_state == "attacking":
            return self.attack_frames
        elif self.animation_state == "hit":
            return self.hit_frames
        elif self.animation_state == "shield":
            return self.shield_frames
        else:  # idle
            return self.idle_frames
    
    def take_damage(self, amount):
        """
        Handle damage with animation feedback
        
        ========================================
        🎬 TRIGGER HIT ANIMATION 🎬
        ========================================
        """
        # Don't take damage if shield is active (Phase 3 mechanic)
        if self.shield_active:
            return
        
        self.health -= amount
        self.hit_flash_timer = 12  # Flash for visual feedback
        
        # Trigger brief hit animation (doesn't lock, blends back quickly)
        if not self.animation_locked:  # Don't interrupt attack animations
            self.animation_state = "hit"
            self.frame_index = 0
            # Don't lock - let it naturally transition back
        
        if self.health <= 0:
            self.alive = False
            self.health = 0

    def draw(self, surface):
        """
        Draw the Harmonizer boss with animated sprites and all visual effects
        
        ========================================
        🖼️ COMPLETE RENDERING PIPELINE 🖼️
        ========================================
        """
        
        # ========================================
        # 1. GET CURRENT ANIMATION FRAME
        # ========================================
        current_frames = self._get_current_frames()
        current_image = current_frames[self.frame_index % len(current_frames)].copy()
        
        # ========================================
        # 2. APPLY VISUAL EFFECTS TO SPRITE
        # ========================================
        
        # A. Hit flash effect (red tint when damaged)
        if self.hit_flash_timer > 0:
            flash_intensity = int(150 * (self.hit_flash_timer / 12))
            flash_surface = current_image.copy()
            flash_surface.fill((255, 50, 50, flash_intensity), special_flags=pygame.BLEND_ADD)
            current_image = flash_surface
        
        # B. Attack glow effect (cyan glow during attacks)
        if self.attack_glow_timer > 0:
            glow_intensity = int(100 * (self.attack_glow_timer / 30))
            glow_surface = current_image.copy()
            glow_surface.fill((50, 200, 255, glow_intensity), special_flags=pygame.BLEND_ADD)
            current_image = glow_surface
        
        # C. Phase-based color tinting
        if self.phase == 2:
            # Phase 2: Orange warning tint
            phase_tint = current_image.copy()
            phase_tint.fill((255, 150, 0, 40), special_flags=pygame.BLEND_ADD)
            current_image = phase_tint
        elif self.phase == 3:
            # Phase 3: Pulsing red danger tint
            pulse_intensity = int(abs(math.sin(pygame.time.get_ticks() * 0.005)) * 80)
            phase_tint = current_image.copy()
            phase_tint.fill((255, 0, 0, pulse_intensity), special_flags=pygame.BLEND_ADD)
            current_image = phase_tint
        
        # D. Floating/breathing effect (subtle y-offset for idle)
        if self.animation_state == "idle":
            float_offset = int(math.sin(pygame.time.get_ticks() * 0.002) * 8)
        else:
            float_offset = 0
        
        # ========================================
        # 3. DRAW THE MAIN SPRITE
        # ========================================
        draw_x = self.rect.x
        draw_y = self.rect.y + float_offset
        surface.blit(current_image, (draw_x, draw_y))
        
        # ========================================
        # 4. DRAW SHIELD EFFECT (Phase 3)
        # ========================================
        if self.shield_active:
            # Pulsing shield barrier
            shield_pulse = abs(math.sin(pygame.time.get_ticks() * 0.01))
            shield_alpha = int(100 + (100 * shield_pulse))
            shield_size = int(10 + (15 * shield_pulse))
            
            # Create shield surface
            shield_rect = self.rect.inflate(shield_size * 2, shield_size * 2)
            shield_surface = pygame.Surface((shield_rect.width, shield_rect.height), pygame.SRCALPHA)
            
            # Draw hexagonal shield pattern
            pygame.draw.rect(shield_surface, (100, 255, 255, shield_alpha), 
                           shield_surface.get_rect(), 5, border_radius=25)
            
            # Blit shield
            surface.blit(shield_surface, (shield_rect.x, shield_rect.y))
            
            # Shield status text
            font = pygame.font.SysFont("Arial", 16, bold=True)
            shield_text = font.render("⚡ SHIELD ACTIVE ⚡", True, (100, 255, 255))
            text_x = self.rect.centerx - shield_text.get_width() // 2
            text_y = self.rect.top - 40
            
            # Text background
            text_bg = pygame.Rect(text_x - 5, text_y - 2, shield_text.get_width() + 10, 20)
            pygame.draw.rect(surface, (0, 0, 0, 200), text_bg, border_radius=5)
            
            surface.blit(shield_text, (text_x, text_y))
        
        # ========================================
        # 5. DRAW HEALTH BAR
        # ========================================
        bar_width = self.rect.width
        bar_height = 12
        bar_x = self.rect.x
        bar_y = self.rect.y - 18
        
        # Background
        pygame.draw.rect(surface, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        
        # Health fill (color based on phase)
        ratio = max(0, self.health) / self.max_health
        
        if self.phase == 1:
            bar_color = (60, 180, 75)      # Green
        elif self.phase == 2:
            bar_color = (255, 200, 50)     # Orange
        else:  # Phase 3
            bar_color = (255, 50, 50)      # Red
        
        pygame.draw.rect(surface, bar_color, 
                        (bar_x, bar_y, int(bar_width * ratio), bar_height))
        
        # Border
        pygame.draw.rect(surface, (200, 200, 200), (bar_x, bar_y, bar_width, bar_height), 2)
        
        # ========================================
        # 6. DRAW PHASE INDICATOR
        # ========================================
        phase_font = pygame.font.SysFont("Arial", 16, bold=True)
        
        if self.phase == 1:
            phase_text = "PHASE I"
            phase_color = (100, 255, 150)
        elif self.phase == 2:
            phase_text = "PHASE II"
            phase_color = (255, 200, 100)
        else:
            phase_text = "⚠ ENRAGED ⚠"
            phase_color = (255, 100, 100)
        
        text_surf = phase_font.render(phase_text, True, phase_color)
        text_x = bar_x + bar_width // 2 - text_surf.get_width() // 2
        surface.blit(text_surf, (text_x, bar_y - 22))
        
        # ========================================
        # 7. DRAW HP VALUE (Optional - useful for testing)
        # ========================================
        # Uncomment these lines to show exact HP numbers
        # hp_font = pygame.font.SysFont("Arial", 12)
        # hp_text = hp_font.render(f"{self.health}/{self.max_health}", True, (255, 255, 255))
        # surface.blit(hp_text, (bar_x + 5, bar_y + 1))

# ---------------------------
# GiftBomb (falling hazards)
# ---------------------------

# ========================================
# 💣 GIFTBOMB - ULTRA SIMPLE TEST VERSION
# ========================================

class GiftBomb:
    """
    Optimized GiftBomb with explosions - no debug prints!
    
    ⚡ PERFORMANCE OPTIMIZED:
    - Removed all print statements
    - Efficient image caching
    - Clean state logic
    """
    
    gift_img = None
    explosion_img = None
    smoke_img = None

    WIDTH = 60
    HEIGHT = 60

    def __init__(self, x, y):
        # Load images once (class-level cache)
        if GiftBomb.gift_img is None:
            GiftBomb.gift_img = self._prepare_image("Giftbomb.png")
            GiftBomb.smoke_img = self._prepare_image("smoke_cloud.png")

        self.rect = pygame.Rect(x, y, GiftBomb.WIDTH, GiftBomb.HEIGHT)
        self.vy = 3
        self.alive = True
        
        # State
        self.is_exploded = False
        self.explosion_timer = 0
        self.has_damaged_player = False

    def _prepare_image(self, filename):
        """Load and scale image with error handling"""
        try:
            img = pygame.image.load(path(filename)).convert_alpha()
            return pygame.transform.scale(img, (GiftBomb.WIDTH, GiftBomb.HEIGHT))
        except:
            return None  # Silent failure for missing images

    def update(self):
        """Update bomb state"""
        if not self.is_exploded:
            # Falling
            self.rect.y += self.vy
            
            # Hit ground
            if self.rect.y > HEIGHT - 100:
                self.explode()
        
        else:
            # Explosion animation
            self.explosion_timer += 1
            
            # Remove after animation finishes
            if self.explosion_timer > 60:
                self.alive = False

    def explode(self):
        """Trigger explosion"""
        if not self.is_exploded:  # Prevent multiple explosions
            self.is_exploded = True
            self.explosion_timer = 0
            sound_manager.play("explosion")

    def check_collision_with_player(self, player):
        """
        Check collision and deal damage once.
        Returns True if collision occurred.
        """
        # Skip if already exploded or already damaged player
        if self.is_exploded or self.has_damaged_player:
            return False
        
        # Check collision
        if self.rect.colliderect(player.rect):
            # Mark as damaged
            self.has_damaged_player = True
            
            # Deal damage
            base_gift_damage = 5
            _, scaled_gift_damage = DifficultyManager.apply_enemy_stats(0, base_gift_damage)
            player.health -= scaled_gift_damage
            
            # Explode
            self.explode()
            
            return True
        
        return False

    def take_damage(self, amount):
        """Explode when hit by player attacks"""
        if not self.is_exploded:
            self.explode()

    def draw(self, surface):
        """Draw bomb or explosion"""
        if not self.is_exploded:
            # ========================================
            # FALLING - Draw gift bomb
            # ========================================
            if GiftBomb.gift_img:
                surface.blit(GiftBomb.gift_img, self.rect.topleft)
            else:
                # Fallback: yellow rectangle
                pygame.draw.rect(surface, (255, 255, 0), self.rect)
        
        else:
            # ========================================
            # EXPLODING - Draw explosion/smoke
            # ========================================
            
            # Calculate size (grows over time)
            progress = min(self.explosion_timer / 30.0, 1.0)
            size = int(GiftBomb.WIDTH * (1.0 + progress ))  # 1x to 3x
            
            explosion_rect = pygame.Rect(
                self.rect.centerx - size // 2,
                self.rect.centery - size // 2,
                size,
                size
            )
            
            # Calculate alpha (fade out in last third)
            if self.explosion_timer > 10:
                alpha = int(255 * (1 - (self.explosion_timer - 10) / 20.0))
            else:
                alpha = 255
            
            if GiftBomb.smoke_img:
                # Use smoke_cloud.png
                scaled_smoke = pygame.transform.scale(GiftBomb.smoke_img, (size, size))
                scaled_smoke.set_alpha(alpha)
                surface.blit(scaled_smoke, explosion_rect.topleft)
            else:
                # Fallback: Red circle explosion
                if alpha > 0:
                    explosion_surf = pygame.Surface((size, size), pygame.SRCALPHA)
                    pygame.draw.circle(explosion_surf, (255, 0, 0, alpha), 
                                     (size // 2, size // 2), size // 2)
                    surface.blit(explosion_surf, explosion_rect.topleft)
            
            # Orange ring for extra visibility
            if alpha > 50:
                pygame.draw.circle(surface, (255, 100, 0), self.rect.center, size // 2, 5)




# ========================================
# 🎯 UPDATED update_tower() - MINIMAL CHANGES
# ========================================


        
        # ... rest of your existing code ...



# Laser (grid obstacles)
# ---------------------------

class Laser:
    def __init__(self, x, y, width, height, vx=0, vy=0, color=RED, speed=3, vertical=True):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.vx = vx
        self.vy = vy
        self.speed = speed
        self.vertical = vertical
        self.start_pos = (x, y)
        self.boundary_min = 50 if vertical else 0
        self.boundary_max = HEIGHT - 150 if vertical else WIDTH - width

    def update(self):
        if self.vertical:
            self.rect.y += self.speed * self.vy
            if self.rect.top < self.boundary_min or self.rect.bottom > self.boundary_max:
                self.vy *= -1
        else:
            self.rect.x += self.speed * self.vx
            if self.rect.left < self.boundary_min or self.rect.right > self.boundary_max:
                self.vx *= -1

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)

# ---------------------------
# Game Manager (ALL STATES)
# ---------------------------

class Game:
    def __init__(self):
        self.cutscene_manager = CutSceneManager(WIN)
        self.bg_City = pygame.image.load(path("bg_City.jpg")).convert()
        self.bg_Forest = pygame.image.load(path("bg_Forest.jpg")).convert()
        self.bg_Shop=pygame.image.load(path("bg_Shop.jpg")).convert()
        self.bg_Laser=pygame.image.load(path("bg_Laser.jpg")).convert()
        self.bg_Tower=pygame.image.load(path("bg_Tower.jpg")).convert()
        self.panel_bg_img = pygame.image.load(path("panel_bg.jpg")).convert()


        # 2. Scale them using their OWN variables
        self.bg_City = pygame.transform.scale(self.bg_City, (1000, 700))
        self.bg_Forest = pygame.transform.scale(self.bg_Forest, (1000, 700))
        self.bg_Shop = pygame.transform.scale(self.bg_Shop,(1000,700))
        self.bg_Laser=pygame.transform.scale(self.bg_Laser,(1000,700))
        self.bg_Tower=pygame.transform.scale(self.bg_Tower,(1000,700))

        self.game_over_buttons = None
        self.game_over_fade = 0
        self.game_over_pulse = 0

        

         # ========================================
        # 🎮 SETTINGS MENU COMPONENTS 🎮
        # ========================================
        
        # Volume sliders
        self.master_slider = Slider(400, 200, 300, 0.0, 1.0, settings_manager.get('master_volume'))
        self.sfx_slider = Slider(400, 270, 300, 0.0, 1.0, settings_manager.get('sfx_volume'))
        self.music_slider = Slider(400, 340, 300, 0.0, 1.0, settings_manager.get('music_volume'))
        
        # Difficulty buttons
        self.difficulty_buttons = {
            'easy': Button(250, 450, 130, 50, "EASY", (60, 180, 75)),
            'normal': Button(420, 450, 130, 50, "NORMAL", (80, 150, 240)),
            'hard': Button(590, 450, 130, 50, "HARD", (200, 50, 50)),
        }
        
        # Back button
        self.settings_back_button = Button(WIDTH // 2 - 450, 100, 150, 50, "BACK")
        
        # Core
        self.state = STATE_MENU
        self.player = Player()
        self.giftbombs = []
        
        self.laser_exit_rect = None

        self.secret_terminal_rect = pygame.Rect(800, 100, 50, 50)

        # World entities
        self.enemies = []
        self.health_pickups = []
        self.holo_beast = None
        self.harmonizer = None

        # Dialogues and cutscenes
        self.dialog_queue = deque()
        self.cutscene_timer = 0

        # Spawning/timers
        self.zone_spawn_timer = 0
        self.kills = 0
        self.kills_enough = False
        self.needed_kills = 20

        # Workshop puzzle
        self.workshop_solved = False
        self.workshop_pattern = [1, 2, 3, 4]
        self.workshop_input = []
        self.workshop_last_keys = {pygame.K_1: False, pygame.K_2: False, pygame.K_3: False, pygame.K_4: False}
        self.workshop_prompted = False

        # Forest puzzle
        self.forest_emitters = [0, 0, 0]
        self.forest_solved = False

        # Laser grid
        self.lasers = []
        self.laser_grid_timer = 60 * 15
        self.laser_grid_solved = False

        # Wiring puzzle (drag-to-connect)
        self.wiring_solved = False
        self.wire_colors = [RED, YELLOW, CYAN, PURPLE]
        random.shuffle(self.wire_colors)  # Shuffle order
        self.wiring_points = {}  # {(x,y): {"color": color, "matched": False, "side": "L"/"R"}}
        self.current_wire = None
        self.matched_pairs = 0
        self.wiring_failed = False

        # Dragging state for wiring puzzle
        self.dragging = False
        self.drag_color = None
        self.drag_start = None

        # Menu snow for background
        self.menu_snow = []
        for _ in range(70):
            self.menu_snow.append([random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(2, 5)])

        # Mouse last for wiring click detection
        self.mouse_down_last = False

        # Initialize wiring points now
        self.setup_wiring_puzzle()

    # ---------------------------
    # Wiring puzzle initialization & helpers
    # ---------------------------
    def update_settings(self, keys):
        """Update settings menu (called when state is STATE_SETTINGS)"""
        # Mouse is handled in event loop, nothing needed here
        pass    
    
    def handle_settings_event(self, event):
        """
        Handle settings menu events (call from main event loop)
        Returns True if event was handled
        """
        # Update sliders
        if self.master_slider.handle_event(event):
            settings_manager.set('master_volume', self.master_slider.value)
            
            # ✅ FIX: Apply to BOTH sound AND music managers
            settings_manager.apply_to_sound_manager(sound_manager)
            settings_manager.apply_to_music_manager(music_manager)
            return True
        
        if self.sfx_slider.handle_event(event):
            settings_manager.set('sfx_volume', self.sfx_slider.value)
            settings_manager.apply_to_sound_manager(sound_manager)
            # Play test sound
            sound_manager.play("punch")
            return True
        
        if self.music_slider.handle_event(event):
            settings_manager.set('music_volume', self.music_slider.value)
            
            # ✅ FIX: Apply to music manager (includes master volume)
            settings_manager.apply_to_music_manager(music_manager)
            return True
        
        # Check difficulty buttons
        for difficulty, button in self.difficulty_buttons.items():
            if button.handle_event(event):
                settings_manager.set('difficulty', difficulty)
                sound_manager.play("punch")
                return True
        
        # Back button
        if self.settings_back_button.handle_event(event):
            settings_manager.save_settings()
            self.state = STATE_MENU
            sound_manager.play("punch")
            return True
        
        return False
    
    # ========================================
    # 🎮 SETTINGS MENU DRAW METHOD 🎮
    # ========================================
    
    def draw_settings(self, surface):
        """Draw the settings menu"""
        # Background
        self.draw_background(surface,DARK_BG)
        
        # Title
        title_font = pygame.font.SysFont("Arial", 48, bold=True)
        title = title_font.render("SETTINGS", True, (0, 255, 255))
        surface.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))
        
        label_font = pygame.font.SysFont("Arial", 24)
        value_font = pygame.font.SysFont("Arial", 20)
        
        # ========================================
        # VOLUME SECTION
        # ========================================
        
        # Master Volume
        label = label_font.render("Master Volume", True, (255, 255, 255))
        surface.blit(label, (150, 200))
        self.master_slider.draw(surface)
        value_text = value_font.render(f"{int(self.master_slider.value * 100)}%", True, (200, 200, 200))
        surface.blit(value_text, (720, 200))
        
        # SFX Volume
        label = label_font.render("SFX Volume", True, (255, 255, 255))
        surface.blit(label, (150, 270))
        self.sfx_slider.draw(surface)
        value_text = value_font.render(f"{int(self.sfx_slider.value * 100)}%", True, (200, 200, 200))
        surface.blit(value_text, (720, 270))
        
        # Music Volume
        label = label_font.render("Music Volume", True, (255, 255, 255))
        surface.blit(label, (150, 340))
        self.music_slider.draw(surface)
        value_text = value_font.render(f"{int(self.music_slider.value * 100)}%", True, (200, 200, 200))
        surface.blit(value_text, (720, 340))
        
        # ========================================
        # DIFFICULTY SECTION
        # ========================================
        
        difficulty_label = label_font.render("Difficulty", True, (255, 255, 255))
        surface.blit(difficulty_label, (WIDTH // 2 - difficulty_label.get_width() // 2, 410))
        
        current_difficulty = settings_manager.get('difficulty')
        button_font = pygame.font.SysFont("Arial", 20, bold=True)
        
        for difficulty, button in self.difficulty_buttons.items():
            button.draw(surface, button_font)
            
            # Highlight current selection
            if difficulty == current_difficulty:
                pygame.draw.rect(surface, (255, 255, 0), button.rect, 4, border_radius=10)
        
        # ========================================
        # BACK BUTTON
        # ========================================
        
        self.settings_back_button.draw(surface, button_font)
        
        # Hint text
        hint_font = pygame.font.SysFont("Arial", 16)
        hint = hint_font.render("Settings are saved automatically", True, (150, 150, 150))
        surface.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 650))


    def setup_wiring_puzzle(self):
        """
        Initialize wiring puzzle points on left and right sides.
        Left column: self.wire_colors order
        Right column: shuffled copy (so the matches are randomized)
        """
        start_x, end_x = 100, WIDTH - 150
        start_y = 150
        spacing = 100

        left_points = [(start_x, start_y + i * spacing, self.wire_colors[i]) for i in range(4)]
        right_colors = self.wire_colors[:]
        random.shuffle(right_colors)
        right_points = [(end_x, start_y + i * spacing, right_colors[i]) for i in range(4)]

        self.wiring_points = {}
        for x, y, color in left_points:
            self.wiring_points[(x, y)] = {"color": color, "matched": False, "side": "L"}
        for x, y, color in right_points:
            self.wiring_points[(x, y)] = {"color": color, "matched": False, "side": "R"}

        # Reset drag/match counters
        self.current_wire = None
        self.matched_pairs = 0
        self.wiring_failed = False
        self.dragging = False
        self.drag_color = None
        self.drag_start = None

    # ---------------------------
    # Background & snow
    # ---------------------------

    def update_snow(self):
        for drop in self.menu_snow:
            drop[1] += drop[2]
            if drop[1] > HEIGHT:
                drop[1] = -10
                drop[0] = random.randint(0, WIDTH)

    def draw_background(self, surface, background):
        # If background is a color tuple
        if isinstance(background, (tuple, list)):
            surface.fill(background)
        
        # If background is the loaded image surface
        elif isinstance(background, pygame.Surface):
            surface.blit(background, (0, 0))

        # Draw the snow on top
        for drop in self.menu_snow:
            pygame.draw.rect(surface, (100, 200, 255), (drop[0], drop[1], 2, 4))

    # ---------------------------
    # State transitions and start
    # ---------------------------

    def start(self):
        self.dialog_queue.clear()
        self.dialog("Christmas 2060 — Gifts flow through blockchains, trees are holograms.")
        self.dialog("A-12: I will restore real happiness.")
        self.cutscene_timer = 180
        self.state = STATE_WORKSHOP

    def dialog(self, text):
        self.dialog_queue.append(text)

    # ---------------------------
    # State Update Dispatcher
    # ---------------------------
    def pause_game(self):
        """
        Pause menu with Resume and Settings buttons
        """
        is_paused = True
        
        # Pause music
        music_manager.pause()
        
        # Create buttons
        button_width = 300
        button_height = 60
        button_spacing = 20
        center_x = WIDTH // 2
        start_y = HEIGHT // 2 - 50
        
        # Resume button
        resume_button = Button(
            center_x - button_width // 2,
            start_y,
            button_width,
            button_height,
            "RESUME GAME",
            color=(60, 180, 75)  # Green
        )
        
        # Settings button
        settings_button = Button(
            center_x - button_width // 2,
            start_y + button_height + button_spacing,
            button_width,
            button_height,
            "⚙ SETTINGS",
            color=(80, 150, 240)  # Blue
        )
        
        # Quit button (optional)
        quit_button = Button(
            center_x - button_width // 2,
            start_y + (button_height + button_spacing) * 2,
            button_width,
            button_height,
            "QUIT TO MENU",
            color=(200, 50, 50)  # Red
        )
        
        button_font = pygame.font.SysFont("Arial", 24, bold=True)
        
        while is_paused:
            # Draw current game state (frozen)
            self.draw(WIN)
            
            # Draw dark overlay
            pause_overlay = pygame.Surface((WIDTH, HEIGHT))
            pause_overlay.set_alpha(180)
            pause_overlay.fill((0, 0, 0))
            WIN.blit(pause_overlay, (0, 0))
            
            # Draw title
            title_font = pygame.font.SysFont("Arial", 48, bold=True)
            title_text = title_font.render("PAUSED", True, (0, 255, 255))
            WIN.blit(title_text, (center_x - title_text.get_width() // 2, start_y - 100))
            
            # Draw buttons
            resume_button.draw(WIN, button_font)
            settings_button.draw(WIN, button_font)
            quit_button.draw(WIN, button_font)
            
            # Draw hint
            hint_font = pygame.font.SysFont("Arial", 16)
            hint_text = hint_font.render("Press ESC to resume", True, (150, 150, 150))
            WIN.blit(hint_text, (center_x - hint_text.get_width() // 2, HEIGHT - 50))
            
            pygame.display.flip()
            
            # Event handling
            for event in pygame.event.get():
                # Update button hover states
                resume_button.handle_event(event)
                settings_button.handle_event(event)
                quit_button.handle_event(event)
                
                if event.type == pygame.QUIT:
                    is_paused = False
                    pygame.quit()
                    return
                
                elif event.type == pygame.KEYDOWN:
                    # ESC or ENTER to resume
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                        music_manager.unpause()
                        is_paused = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    # Resume button clicked
                    if resume_button.handle_event(event):
                        sound_manager.play("punch")
                        music_manager.unpause()
                        is_paused = False
                    
                    # Settings button clicked
                    elif settings_button.handle_event(event):
                        sound_manager.play("punch")
                        # Enter pause settings menu
                        self.pause_settings_menu()
                    
                    # Quit button clicked
                    elif quit_button.handle_event(event):
                        sound_manager.play("punch")
                        # Confirm quit
                        if self.confirm_quit_dialog():
                            music_manager.stop()
                            # ✅ FIX: Reset game first, THEN force menu state
                            self.reset_game()
                            self.state = STATE_MENU
                            self.dialog_queue.clear()  # Clear any lingering dialogs
                            is_paused = False


    def pause_settings_menu(self):
        """
        Settings menu accessible from pause screen.
        Similar to main settings but returns to pause menu.
        """
        in_settings = True
        
        # Create UI components (reuse from main settings)
        master_slider = Slider(400, 200, 300, 0.0, 1.0, settings_manager.get('master_volume'))
        sfx_slider = Slider(400, 270, 300, 0.0, 1.0, settings_manager.get('sfx_volume'))
        music_slider = Slider(400, 340, 300, 0.0, 1.0, settings_manager.get('music_volume'))
        
        # Back button
        back_button = Button(WIDTH // 2 - 100, HEIGHT - 100, 200, 50, "BACK")
        
        label_font = pygame.font.SysFont("Arial", 24)
        value_font = pygame.font.SysFont("Arial", 20)
        button_font = pygame.font.SysFont("Arial", 20, bold=True)
        
        while in_settings:
            # Draw game background (blurred/darkened)
            self.draw(WIN)
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((10, 10, 10))
            WIN.blit(overlay, (0, 0))
            
            # Draw settings panel
            panel_rect = pygame.Rect(150, 100, WIDTH - 300, HEIGHT - 200)
            pygame.draw.rect(WIN, (20, 20, 40), panel_rect, border_radius=15)
            pygame.draw.rect(WIN, (0, 255, 255), panel_rect, 3, border_radius=15)
            
            # Title
            title_font = pygame.font.SysFont("Arial", 36, bold=True)
            title = title_font.render("SETTINGS", True, (0, 255, 255))
            WIN.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))
            
            # Volume controls
            label = label_font.render("Master Volume", True, (255, 255, 255))
            WIN.blit(label, (200, 200))
            master_slider.draw(WIN)
            value_text = value_font.render(f"{int(master_slider.value * 100)}%", True, (200, 200, 200))
            WIN.blit(value_text, (720, 200))
            
            label = label_font.render("SFX Volume", True, (255, 255, 255))
            WIN.blit(label, (200, 270))
            sfx_slider.draw(WIN)
            value_text = value_font.render(f"{int(sfx_slider.value * 100)}%", True, (200, 200, 200))
            WIN.blit(value_text, (720, 270))
            
            label = label_font.render("Music Volume", True, (255, 255, 255))
            WIN.blit(label, (200, 340))
            music_slider.draw(WIN)
            value_text = value_font.render(f"{int(music_slider.value * 100)}%", True, (200, 200, 200))
            WIN.blit(value_text, (720, 340))
            
            # Back button
            back_button.draw(WIN, button_font)
            
            # Hint
            hint_font = pygame.font.SysFont("Arial", 16)
            hint = hint_font.render("Changes are saved automatically", True, (150, 150, 150))
            WIN.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 130))
            
            pygame.display.flip()
            
            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    in_settings = False
                    return
                
                # Handle sliders
                if master_slider.handle_event(event):
                    settings_manager.set('master_volume', master_slider.value)
                    settings_manager.apply_to_sound_manager(sound_manager)
                    # ✅ ADD THIS LINE:
                    settings_manager.apply_to_music_manager(music_manager)
                
                if sfx_slider.handle_event(event):
                    settings_manager.set('sfx_volume', sfx_slider.value)
                    settings_manager.apply_to_sound_manager(sound_manager)
                    sound_manager.play("punch")  # Test sound
                
                if music_slider.handle_event(event):
                    settings_manager.set('music_volume', music_slider.value)
                    settings_manager.apply_to_music_manager(music_manager)
                
                # Back button
                back_button.handle_event(event)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if back_button.handle_event(event):
                        sound_manager.play("punch")
                        settings_manager.save_settings()
                        in_settings = False
                
                # ESC to go back
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    settings_manager.save_settings()
                    in_settings = False


    def confirm_quit_dialog(self):
        """
        Show confirmation dialog when quitting to menu.
        Returns True if player confirms, False otherwise.
        """
        confirming = True
        
        # Create buttons
        yes_button = Button(WIDTH // 2 - 220, HEIGHT // 2 + 50, 180, 60, "YES", color=(200, 50, 50))
        no_button = Button(WIDTH // 2 + 40, HEIGHT // 2 + 50, 180, 60, "NO", color=(60, 180, 75))
        
        button_font = pygame.font.SysFont("Arial", 24, bold=True)
        
        while confirming:
            # Draw current screen
            self.draw(WIN)
            
            # Dark overlay
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(220)
            overlay.fill((0, 0, 0))
            WIN.blit(overlay, (0, 0))
            
            # Confirmation dialog box
            dialog_rect = pygame.Rect(WIDTH // 2 - 300, HEIGHT // 2 - 150, 600, 300)
            pygame.draw.rect(WIN, (30, 30, 50), dialog_rect, border_radius=20)
            pygame.draw.rect(WIN, (255, 200, 50), dialog_rect, 4, border_radius=20)
            
            # Warning text
            warning_font = pygame.font.SysFont("Arial", 32, bold=True)
            warning_text = warning_font.render("QUIT TO MENU?", True, (255, 200, 50))
            WIN.blit(warning_text, (WIDTH // 2 - warning_text.get_width() // 2, HEIGHT // 2 - 100))
            
            # Subtitle
            subtitle_font = pygame.font.SysFont("Arial", 18)
            subtitle_text = subtitle_font.render("Your progress will be lost!", True, (255, 150, 150))
            WIN.blit(subtitle_text, (WIDTH // 2 - subtitle_text.get_width() // 2, HEIGHT // 2 - 50))
            
            # Draw buttons
            yes_button.draw(WIN, button_font)
            no_button.draw(WIN, button_font)
            
            pygame.display.flip()
            
            # Event handling
            for event in pygame.event.get():
                yes_button.handle_event(event)
                no_button.handle_event(event)
                
                if event.type == pygame.QUIT:
                    return False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if yes_button.handle_event(event):
                        sound_manager.play("explosion")
                        
                        # ✅ FIX: Clear all pending mouse events before returning
                        pygame.event.clear(pygame.MOUSEBUTTONDOWN)
                        pygame.event.clear(pygame.MOUSEBUTTONUP)
                        
                        pygame.time.delay(100)
                        return True
                    elif no_button.handle_event(event):
                        sound_manager.play("punch")
                        # ✅ FIX: Clear mouse events here too
                        pygame.event.clear(pygame.MOUSEBUTTONDOWN)
                        pygame.event.clear(pygame.MOUSEBUTTONUP)
                        return False
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return False
        
        return False


    def reset_game(self):
        """
        Reset game to initial state (for quitting to menu).
        
        ✅ FIX: Explicitly set to menu state after reset
        """
        # Store reference to current player stats if you want to preserve them
        # old_high_score = self.player.score
        
        # Reset everything
        self.__init__()
        
        # ✅ FORCE menu state (in case __init__ doesn't set it)
        self.state = STATE_MENU
        self.dialog_queue.clear()
        self.cutscene_timer = 0
        
        # Optional: Restore high score
        # self.high_score = max(old_high_score, getattr(self, 'high_score', 0))
        
        print("🔄 Game reset to main menu")

    def update(self, keys):
        # Update snow background always
        self.update_snow()

        if self.state == STATE_MENU:
            self.update_menu()
            return
        key= pygame.key.get_pressed()
        if keys[pygame.K_p]:
            self.pause_game()

        if self.cutscene_timer > 0:
            self.cutscene_timer -= 1

        # Dispatch to specific state updates
        if self.state == STATE_WORKSHOP:
            self.update_workshop(keys)
        elif self.state == STATE_CITY:
            self.update_city(keys)
        elif self.state == STATE_FOREST:
            self.update_forest(keys)
        elif self.state == STATE_SHOP:
            self.update_shop(keys)
        elif self.state == STATE_UPGRADE:
            self.update_upgrade_menu(keys)
        elif self.state == STATE_LASER_GRID:
            self.update_laser_grid(keys)
        elif self.state == STATE_WIRING_PUZZLE:
            self.update_wiring_puzzle(keys)
        elif self.state == STATE_TOWER:
            self.update_tower(keys)
        elif self.state == STATE_END:
            pass
        elif self.state == STATE_INTRO:
            self.start()

        # Update player (outside of menu)
        self.player.update(keys)
        for pickup in list(self.health_pickups):
            pickup.update()
            
            if pickup.rect.colliderect(self.player.rect):
                heal_amount = 20
                old_health = self.player.health
                self.player.health = min(self.player.max_health, 
                                        self.player.health + heal_amount)
                actual_heal = self.player.health - old_health
                
                if actual_heal > 0:
                    self.dialog(f"A-12: Health restored! (+{actual_heal} HP)")
                    sound_manager.play("pulse")
                    pickup.alive = False
            
            if not pickup.alive:
                try:
                    self.health_pickups.remove(pickup)
                except ValueError:
                    pass

        # --- NEW: Finish Reload ---
        if self.player.reload_cd == 1:
            self.player.spark_ammo = self.player.SPARK_MAG_SIZE
            self.dialog("A-12: Spark reloaded.")
        # --------------------------

        # Expand pulse radius if active
        if self.player.pulse_radius > 0:
            self.player.pulse_radius += 6
            if self.player.pulse_radius > 220:
                self.player.pulse_radius = 0

    # ---------------------------
    # Menu update
    # ---------------------------

    def update_menu(self):
        mx, my = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()[0]
        button_width, button_height = 240, 80
        button_x, button_y = WIDTH // 2 - button_width // 2, HEIGHT // 2 + 50
        btn_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        if btn_rect.collidepoint((mx, my)) and click:
            self.state = STATE_INTRO

    # ---------------------------
    # Workshop (tutorial) update
    # ---------------------------

    def update_workshop(self, keys):
        if not self.workshop_solved:
            if not self.workshop_prompted:
                self.dialog("Workshop puzzle: replicate the hidden sequence using keys 1-4.")
                self.workshop_prompted = True

            for k in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                pressed = keys[k]
                if pressed and not self.workshop_last_keys[k]:
                    val = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3, pygame.K_4: 4}[k]
                    self.workshop_input.append(val)
                    self.dialog(f"Input: {val}")
                self.workshop_last_keys[k] = pressed

            if len(self.workshop_input) >= 4:
                if self.workshop_input[:4] == self.workshop_pattern:
                    self.workshop_solved = True
                    self.dialog("A-12: Workshop unlocked — found an old Santa OS fragment.")
                    self.dialog("Head to GiftChain City to decode the WishVault.")
                    self.dialog("Go to the city (press ENTER) to continue.")
                else:
                    self.dialog("Sequence incorrect. Try again.")
                    self.workshop_input = []
        else:
            if keys[pygame.K_RETURN]:
                self.dialog_queue.clear()
                self.state = STATE_CITY
                self.dialog("Entering GiftChain City...")
            # Keep reminder visible if they haven't pressed ENTER
            if not any("press ENTER" in d for d in self.dialog_queue):
                self.dialog("Go to the city (press ENTER) to continue.")

    # ---------------------------
    # City update & combat spawns
    # ---------------------------

    def update_city(self, keys):
        if self.kills_enough == False:
            if self.zone_spawn_timer <= 0:
                n = random.randint(1,3)
                for _ in range(n):
                    x = random.choice([50, WIDTH - 90])
                    y = random.randint(80, HEIGHT - 80)
                    t = random.choice([DroneElf, SecurityBot, GlitchReindeer])
                    self.enemies.append(t(x, y))
                self.zone_spawn_timer = 300
            else:
                self.zone_spawn_timer -= 1

            self.handle_combat(keys)

            for e in list(self.enemies):
                e.update(self.player)
                if isinstance(e, SecurityBot):
                    for p in list(e.projectiles):
                        if p.rect.colliderect(self.player.rect):
                                self.player.health -= e.projectile_damage  # Use bot's scaled damage
                                sound_manager.play("hit")
                                p.alive = False
                if e.rect.colliderect(self.player.rect) and getattr(e, "damage_cooldown", 0) == 0:
                    self.player.health -= e.contact_damage
                    e.damage_cooldown = 40
                if not e.alive:
                    try:
                        self.enemies.remove(e)
                        self.player.score += 10
                    except ValueError:
                        pass

            if self.player.score >= 100:
                self.kills_enough = True
        else:
            self.dialog("Proceed to Hologrove Forest (press ENTER).")
            if keys[pygame.K_RETURN]:
                self.dialog_queue.clear()
                self.state = STATE_FOREST
                self.dialog("Entering Hologrove Forest...")

    # ---------------------------
    # Forest update & midboss logic
    # ---------------------------

    def update_forest(self, keys):
        if not self.forest_solved:
            if not hasattr(self, 'forest_target'):
                self.forest_target = [2, 2, 2]
                self.dialog("Align the 3 hologram emitters to bring the real forest back.")
            if not hasattr(self, 'forest_last_keys'):
                self.forest_last_keys = {pygame.K_1: False, pygame.K_2: False, pygame.K_3: False}
            for k in (pygame.K_1, pygame.K_2, pygame.K_3):
                pressed = keys[k]
                if pressed and not self.forest_last_keys[k]:
                    idx = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}[k]
                    self.forest_emitters[idx] = (self.forest_emitters[idx] + 1) % 4
                self.forest_last_keys[k] = pressed

            if self.forest_emitters == self.forest_target:
                self.forest_solved = True
                self.dialog("The holograms flicker — glimpses of real trees appear.")
                self.holo_beast = HoloBeast(WIDTH // 2 - 70, 100)
        else:
            if self.holo_beast and self.holo_beast.alive:
                self.handle_combat(keys, allow_spawn=False, in_area="forest")
                self.holo_beast.update(self.player)

                # ========================================
                # ⚡ ELECTRIC BOLT COLLISION DETECTION ⚡
                # ========================================
                for bolt in list(self.holo_beast.electric_bolts):
                    if bolt.rect.colliderect(self.player.rect):
                        # Apply initial impact damage
                        self.player.health -= self.holo_beast.contact_damage
                        sound_manager.play("hit")  # Impact sound
                        
                        # Apply DOT effect
                        dot = DOTEffect(bolt.dot_damage, bolt.dot_duration)
                        self.player.dot_effects.append(dot)
                        
                        # Visual feedback
                        self.player.electrified_timer = 20
                        
                        # Show warning message (first time only)
                        if not hasattr(self, '_electric_warning_shown'):
                            self.dialog("A-12: Systems compromised! Electric damage over time!")
                            self._electric_warning_shown = True
                        
                        # Remove the bolt
                        bolt.alive = False
                        try:
                            self.holo_beast.electric_bolts.remove(bolt)
                        except ValueError:
                            pass
                # ========================================

                # Punch and spark interactions with the beast
                punch = self.player.punch() if keys[pygame.K_SPACE] and self.player.punch_cd == 0 else None
                for p in list(self.player.projectiles):
                    if p.rect.colliderect(self.holo_beast.rect):
                        self.holo_beast.take_damage(18)
                        sound_manager.play("hit")
                        p.alive = False
                if punch and punch.colliderect(self.holo_beast.rect):
                    self.holo_beast.take_damage(20)
                    sound_manager.play("hit")

                # Pulse interactions: remove illusions and damage
                if self.player.pulse_radius > 0:
                    if self.holo_beast.illusions:
                        new_ills = []
                        for ill in self.holo_beast.illusions:
                            if circle_collide(self.player.rect.centerx, self.player.rect.centery, self.player.pulse_radius, ill):
                                self.player.score += 5
                            else:
                                new_ills.append(ill)
                        self.holo_beast.illusions = new_ills
                    if circle_collide(self.player.rect.centerx, self.player.rect.centery, self.player.pulse_radius, self.holo_beast.rect):
                        self.holo_beast.health -= 1

                if self.holo_beast.rect.colliderect(self.player.rect):
                    self.player.health -= self.holo_beast.contact_damage
                    sound_manager.play("hit")  # ← BONUS: Add sound for contact damage
                if self.holo_beast.health <= 0:
                    self.holo_beast.alive = False
                    self.dialog("Mid-boss defeated. CoreChain Tower is revealed.")
                    self.player.coins += 20
                    self.dialog("Coins earned: +20")

            else:
                self.dialog("Proceed to shop (press ENTER).")
                if keys[pygame.K_RETURN]:
                    self.dialog_queue.clear()
                    self.state = STATE_SHOP
                    self.dialog_queue.clear()
                    self.dialog("Mysterious Engineer: You fought well, A-12.")
                    self.dialog("Upgrade your systems, or continue your mission.")

    def update_shop(self, keys):
        if keys[pygame.K_u]:
            self.state = STATE_UPGRADE

        else:
            # Fix 1: Add setup_laser_grid() on transition to the next level
            if keys[pygame.K_k]:
                self.state = STATE_LASER_GRID
                self.dialog_queue.clear()
                self.dialog("Proceeding to CoreChain Laser Grid.")
                self.setup_laser_grid() # <-- FIX: Initialize the laser level now

    # Fix 2: Remove continuous purchase logic from update()
    def update_upgrade_menu(self, keys):
        # All upgrade logic (purchase and exit) is now handled in the main
        # KEYDOWN event loop to prevent buying continuously.
        pass

    # ---------------------------
    # Laser grid setup and update
    # ---------------------------

    def setup_laser_grid(self):
        self.lasers = []
        self.laser_grid_timer = 60 * 15  # Reset timer to 15 seconds (900 frames)
        self.laser_grid_solved = False
    
        # Place player near start of grid
        self.player.rect.center = (50, HEIGHT - 80)
        
        # Define the target exit area on the right side
        self.laser_exit_rect = pygame.Rect(WIDTH - 150, HEIGHT // 2 - 50, 140, 100)

        # --- Base Lasers (Original) ---
        # 1. Horizontal laser (left/right moving)
        self.lasers.append(Laser(10, 150, 40, 6, vx=1, vy=0, speed=3, vertical=False))
        # 2. Vertical laser (up/down moving)
        self.lasers.append(Laser(WIDTH // 2, 50, 6, 40, vx=0, vy=1, speed=2, vertical=True)) 
        
        # --- NEW LASERS ADDED ---
        # 3. Faster Vertical Laser (Mid-left path)
        self.lasers.append(Laser(250, HEIGHT - 100, 6, 80, vx=0, vy=1, speed=4, color=CYAN, vertical=True))

        # 4. Slower Horizontal Laser (Top-right path)
        self.lasers.append(Laser(WIDTH - 200, 200, 60, 6, vx=-1, vy=0, speed=1, color=YELLOW, vertical=False))
        
        # 5. Fixed Red Laser (Blocking the middle area)
        self.lasers.append(Laser(WIDTH // 2 - 100, HEIGHT // 2, 200, 10, color=RED, vx=0, vy=0, speed=0, vertical=False))

    def update_laser_grid(self, keys):
        if self.laser_grid_solved:
            # Player reached exit, check for progression to Wiring Puzzle
            if keys[pygame.K_RETURN]:
                self.dialog_queue.clear()
                self.state = STATE_WIRING_PUZZLE
                self.dialog("CoreChain Infiltration Level 2: Initiate Wiring Puzzle.")
                self.setup_wiring_puzzle()
            return

        # 1. Timer Countdown
        if self.laser_grid_timer > 0:
            self.laser_grid_timer -= 1
        
        # 2. Laser Movement and Player Collision
        for laser in self.lasers:
            laser.update()
            if self.player.rect.colliderect(laser.rect):
                self.player.health -= 10# Damage on collision
                # Knock back player slightly
                self.player.rect.x -= self.player.direction * 10
                self.player.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        # 3. Win Condition (Exit Reached within time)
        if self.laser_exit_rect and self.player.rect.colliderect(self.laser_exit_rect):
            self.laser_grid_solved = True
            self.dialog("A-12 reached the infiltration exit.")
            self.dialog("Proceed to Wiring Puzzle (press ENTER).")
            return

        # 4. Lose Condition (Time Out)
        if self.laser_grid_timer <= 0:
            self.laser_grid_solved = False # Reset state
            self.player.health -= 10
            self.dialog("WARNING: Time limit exceeded. Laser defense increased! (-20 HP)")
            self.dialog("Restarting level. Move faster!")
            self.setup_laser_grid() # Reset level layout and timer
            return
    # ---------------------------
    # Wiring puzzle update (drag-to-connect)
    # ---------------------------

    def update_wiring_puzzle(self, keys):
        # ---------------------------
        # SOLVED STATE → WAIT FOR ENTER
        # ---------------------------
        if self.wiring_solved:
            if not hasattr(self, "wiring_prompted"):
                self.dialog_queue.clear()
                self.dialog("CoreChain Door unlocked.")
                self.dialog("Press ENTER to access the Tower.")
                self.wiring_prompted = True

            if keys[pygame.K_RETURN]:
                self.dialog_queue.clear()
                self.state = STATE_TOWER
                self.dialog("Entering CoreChain Tower...")
                del self.wiring_prompted
            return

        # ---------------------------
        # ACTIVE PUZZLE INPUT
        # ---------------------------
        mx, my = pygame.mouse.get_pos()
        mouse_down = pygame.mouse.get_pressed()[0]

        # --- Mouse Down: start dragging ---
        if mouse_down and not self.mouse_down_last:
            for (px, py), data in self.wiring_points.items():
                if not data["matched"]:
                    if math.hypot(mx - px, my - py) <= 12:
                        self.dragging = True
                        self.drag_start = (px, py)
                        self.drag_color = data["color"]
                        break

        # --- Mouse Up: attempt connection ---
        if not mouse_down and self.mouse_down_last and self.dragging:
            success = False
            start_data = self.wiring_points[self.drag_start]

            for (px, py), data in self.wiring_points.items():
                if not data["matched"]:
                    if math.hypot(mx - px, my - py) <= 12:
                        if (
                            data["color"] == self.drag_color
                            and data["side"] != start_data["side"]
                        ):
                            data["matched"] = True
                            start_data["matched"] = True
                            self.matched_pairs += 1
                            success = True
                        break

            if not success:
                self.player.health -= e.contact_damage
                self.wiring_failed = True

            self.dragging = False
            self.drag_start = None
            self.drag_color = None

        self.mouse_down_last = mouse_down

        # ---------------------------
        # CHECK FOR COMPLETION
        # ---------------------------
        if self.matched_pairs == 4:
            self.wiring_solved = True
            self.dragging = False
            self.drag_start = None
            self.drag_color = None

    # ---------------------------
    # Tower update & boss fight
    # ---------------------------

    def update_tower(self, keys):
        # ========================================
        # 🎬 UPDATE CUTSCENE (BUT DON'T RETURN YET)
        # ========================================
        if self.cutscene_manager.cut_scene_running:
            self.cutscene_manager.update()
            # Don't update game logic during cutscene, but STILL DRAW
            # So we skip the update logic but continue to draw method
        else:
            # Check if cutscene just finished
            if 'harmonizer_defeat' in self.cutscene_manager.cut_scenes_complete and not self.harmonizer.alive:
                self.dialog("Harmonizer defeated. The Genuine Joy Update uploads.")
                self.state = STATE_END
                return
            
            # ========================================
            # 💀 NORMAL BOSS FIGHT LOGIC (only when NOT in cutscene)
            # ========================================
            
            # Initialize boss if needed
            if not self.harmonizer:
                self.harmonizer = Harmonizer(WIDTH // 2 - 90, 160)
                self.dialog_queue.clear()
                self.dialog("Happiness Harmonizer: 'Why seek harder joy?'")
                self.dialog("A-12: 'Because real joy is meant to be felt.'")

            action = self.harmonizer.update(self.player)
            if action == "bind" and not self.cutscene_manager.cut_scene_running:
                self.player.bound = True
                self.player.bound_timer = 120
                self.harmonizer.chain_cd = 400
                self.dialog("A-12 is bound by cyber-chains! Mash SPACE rapidly to break free.")

            # If bound, let the player mash to escape
            if self.player.bound and keys[pygame.K_SPACE]:
                self.player.bound_timer -= 8
                if self.player.bound_timer <= 0:
                    self.player.bound = False
                    self.dialog("A-12 broke free!")

            # Harmonizer spawns GiftBombs (only when NOT in cutscene)
            if not self.cutscene_manager.cut_scene_running:
                if self.harmonizer.alive and self.harmonizer.timer % 90 == 0:
                    for i in range(10):
                        x = random.randint(2, 1000)
                        self.enemies.append(GiftBomb(x, -20))

            # Combat handling (no spawns)
            self.handle_combat(keys, allow_spawn=False, in_area="tower")

            # Update and remove GiftBombs & others
            for e in list(self.enemies):
                if isinstance(e, GiftBomb):
                    e.update()
                    
                    # Check player collision (bomb handles damage internally)
                    e.check_collision_with_player(self.player)
                    
                    # Remove when dead
                    if not e.alive:
                        print(f"🗑️ Removing bomb from enemies list")
                        try:
                            self.enemies.remove(e)
                        except ValueError:
                            pass
                
                elif not e.alive:
                    try:
                        self.enemies.remove(e)
                    except ValueError:
                        pass

            # Player projectiles damage the harmonizer
            for p in list(self.player.projectiles):
                if self.harmonizer.alive and p.rect.colliderect(self.harmonizer.rect):
                    self.harmonizer.health -= 15
                    sound_manager.play("boss_hit")
                    p.alive = False
                    self.player.score += 25

            punch = None
            if keys[pygame.K_SPACE] and self.player.punch_cd == 0:
                punch = self.player.punch()
            if self.harmonizer.alive and punch and punch.colliderect(self.harmonizer.rect):
                self.harmonizer.health -= 20
                sound_manager.play("hit")

            if self.harmonizer.alive and self.player.pulse_radius > 0:
                if circle_collide(self.player.rect.centerx, self.player.rect.centery, self.player.pulse_radius, self.harmonizer.rect):
                    self.harmonizer.health -= 2

            # ========================================
            # 🎬 TRIGGER CUTSCENE ON DEFEAT
            # ========================================
            if self.harmonizer.health <= 0 and self.harmonizer.alive:
                self.harmonizer.alive = False
                # Start defeat cutscene
                cutscene = HarmonizerDefeatCutscene(self.player, self.harmonizer)
                self.cutscene_manager.start_cut_scene(cutscene)
            # ========================================
        # Secret Level 

    def update_secret(self,keys):
        """ The Main Brain: Updates data but doesn't draw anything """
        
        if self.state == STATE_CITY:
            self.player.update(keys)
            self.update_enemies() # Your existing enemy logic
            
            # Check if A-12 is standing on the secret trigger
            if self.player.rect.colliderect(self.secret_terminal_rect):
                self.state = STATE_SECRET_TERMINAL
                print("MODE: HACKING INITIATED")

        elif self.state == STATE_SECRET_TERMINAL:
            # While in this state, we don't update player movement or enemies!
            # We only check if the puzzle is finished
            if self.terminal_puzzle.is_solved:
                self.trigger_secret_unlock()

    def trigger_secret_unlock(self):
        """ Handles the transition once the player wins the puzzle """
        sound_manager.play("explosion") # Reuse your existing sound
        self.state = STATE_CITY 
        # Move the player to the 'Secret Room' coordinates
        self.player.rect.topleft = (1500, 2000) 
        self.dialog("ACCESS GRANTED: Secret Area Unlocked.")

    # ---------------------------
    # Combat handler (common)
    # ---------------------------
    def draw_boss_health_bar(self, surface, boss, boss_name="BOSS"):
        """Draw large boss health bar at top of screen"""
        if not boss or not boss.alive:
            return
        
        bar_width = 800
        bar_height = 35
        bar_x = (WIDTH - bar_width) // 2
        bar_y = 15
        
        pygame.draw.rect(surface, (20, 20, 20), 
                        (bar_x - 5, bar_y - 5, bar_width + 10, bar_height + 10), border_radius=10)
        pygame.draw.rect(surface, (60, 60, 60), (bar_x, bar_y, bar_width, bar_height), border_radius=8)
        
        ratio = max(0, boss.health) / boss.max_health
        
        if ratio > 0.6:
            bar_color = (255, 215, 0)
        elif ratio > 0.3:
            bar_color = (255, 150, 0)
        else:
            bar_color = (255, 50, 50)
        
        fill_width = int(bar_width * ratio)
        pygame.draw.rect(surface, bar_color, (bar_x, bar_y, fill_width, bar_height), border_radius=8)
        pygame.draw.rect(surface, (200, 200, 200), (bar_x, bar_y, bar_width, bar_height), 3, border_radius=8)
        
        name_font = pygame.font.SysFont("Arial", 24, bold=True)
        name_text = name_font.render(boss_name, True, (255, 255, 255))
        surface.blit(name_text, (bar_x, bar_y - 30))
        
        hp_font = pygame.font.SysFont("Arial", 20, bold=True)
        hp_text = hp_font.render(f"{int(boss.health)} / {boss.max_health}", True, (255, 255, 255))
        hp_rect = hp_text.get_rect(center=(bar_x + bar_width // 2, bar_y + bar_height // 2))
        surface.blit(hp_text, hp_rect)

    def handle_combat(self, keys, allow_spawn=True, in_area=None):
        punch = None

        # Attacks: punch, spark (F), pulse (E)
        if keys[pygame.K_SPACE]:
            punch = self.player.punch()
        if keys[pygame.K_f]:
            if not hasattr(self, 'f_pressed_last') or not self.f_pressed_last:
                self.player.fire_spark()
            self.f_pressed_last = True
        else:
            self.f_pressed_last = False
        if keys[pygame.K_e]:
            if self.player.emotion_pulse():
                self.dialog("Emotion Pulse deployed.")
                sound_manager.play("pulse")

        # For each enemy, check collisions with projectiles and punches
        for e in list(self.enemies):
            for p in list(self.player.projectiles):
                if p.rect.colliderect(e.rect):
                    e.take_damage(self.player.spark_damage)
                    sound_manager.play("hit")
                    p.alive = False
            if punch and e.rect.colliderect(punch):
                e.take_damage(self.player.punch_damage)
                sound_manager.play("hit")
            if self.player.pulse_radius > 0:
                if circle_collide(self.player.rect.centerx, self.player.rect.centery, self.player.pulse_radius, e.rect):
                    e.take_damage(self.player.pulse_damage)
                    sound_manager.play("hit")
            if isinstance(e, GiftBomb) and e.rect.colliderect(self.player.rect):
                base_gift_damage = 10
                _, scaled_gift_damage = DifficultyManager.apply_enemy_stats(0, base_gift_damage)
                self.player.health -= scaled_gift_damage
                sound_manager.play("explosion")
            if not e.alive:
                try:
                    self.enemies.remove(e)
                    self.player.score += 5
                    if random.random() < 0.2:
                        pickup = HealthPickup(e.rect.centerx, e.rect.centery)
                        self.health_pickups.append(pickup)

                    # 💰 Coins
                    coin_reward = 1
                    if isinstance(e, GiftBomb):
                        coin_reward = 2
                    self.player.coins += coin_reward

                    if in_area == "city":
                        self.kills += 1
                except ValueError:
                    pass


    # ---------------------------
    # Drawing methods (per state)
    # ---------------------------
    
    def draw(self, surface):
        self.draw_background(surface,DARK_BG)

        # State-specific draws
        if self.state == STATE_MENU:
            self.draw_menu(surface)
        elif self.state == STATE_SETTINGS:
            self.draw_settings(surface)
        elif self.state == STATE_WORKSHOP:
            self.draw_workshop(surface)
            self.player.draw(surface)
        elif self.state == STATE_CITY:
            self.draw_background(surface,self.bg_City)
            self.draw_city(surface)
            self.player.draw(surface)
        elif self.state == STATE_FOREST:
            self.draw_background(surface,self.bg_Forest)
            self.draw_forest(surface)
            self.player.draw(surface)
        elif self.state == STATE_SHOP:
            try:
                self.draw_background(surface,self.bg_Shop)
            except:
                print("💀 bg_SHOP image was not found")
            self.draw_shop(surface)
        elif self.state == STATE_UPGRADE:
            try:
                self.draw_background(surface,self.bg_Shop)
            except:
                print("💀 bg_SHOP image was not found")
            self.draw_upgrade_menu(surface)
        elif self.state == STATE_LASER_GRID:
            try:
                self.draw_background(surface,self.bg_Laser)
            except:
                print("💀 bg_Laser image was not found ")
            self.draw_laser_grid(surface)
            self.player.draw(surface)
        elif self.state == STATE_WIRING_PUZZLE:
            self.draw_wiring_puzzle(surface)
        elif self.state == STATE_TOWER:
            try:
                self.draw_background(surface,self.bg_Tower)
            except:
                print("💀 bg_Tower image was not found ")
            self.draw_tower(surface)
            self.player.draw(surface)
        elif self.state == STATE_END:
            self.draw_end(surface)

        # HUD / console / common UI
        self.draw_common_ui(surface)

        # Pulse effect
        if self.player.pulse_radius > 0:
            pygame.draw.circle(surface, (180, 255, 220), self.player.rect.center, int(self.player.pulse_radius), 3)

        # Score top-right
        draw_text(surface, f"Score: {self.player.score}", WIDTH - 160, 10, FONT, NEON_GREEN)

    # ---------------------------
    # Draw: Menu
    # ---------------------------

    def draw_menu(self, surface):
        """Draw the main menu with settings button"""
        draw_text(surface, "A-12: CODE XMAS", WIDTH//2, 100, 
                font=TITLEFONT, color=NEON_GREEN, center=True)
        draw_text(surface, "A Christmas Cyberpunk Adventure", WIDTH//2, 150, 
                font=BIGFONT, color=CYAN, center=True)

        # PLAY button
        play_button_width, play_button_height = 240, 80
        play_button_x = WIDTH//2 - play_button_width//2
        play_button_y = HEIGHT//2 + 50
        play_btn_rect = pygame.Rect(play_button_x, play_button_y, play_button_width, play_button_height)
        
        mx, my = pygame.mouse.get_pos()
        play_color = RED if play_btn_rect.collidepoint((mx, my)) else (180, 0, 0)
        
        pygame.draw.rect(surface, play_color, play_btn_rect, border_radius=15)
        pygame.draw.rect(surface, WHITE, play_btn_rect, 3, border_radius=15)
        draw_text(surface, "PLAY", WIDTH//2, play_button_y + play_button_height//2, 
                BIGFONT, WHITE, center=True)

        # ========================================
        # ⚙️ SETTINGS BUTTON (NEW) ⚙️
        # ========================================
        settings_button_width, settings_button_height = 240, 60
        settings_button_x = WIDTH//2 - settings_button_width//2
        settings_button_y = play_button_y + play_button_height + 20
        settings_btn_rect = pygame.Rect(settings_button_x, settings_button_y, 
                                        settings_button_width, settings_button_height)
        
        settings_color = (80, 150, 240) if settings_btn_rect.collidepoint((mx, my)) else (60, 120, 200)
        
        pygame.draw.rect(surface, settings_color, settings_btn_rect, border_radius=15)
        pygame.draw.rect(surface, WHITE, settings_btn_rect, 3, border_radius=15)
        draw_text(surface, "⚙ SETTINGS", WIDTH//2, settings_button_y + settings_button_height//2, 
                FONT, WHITE, center=True)
        
        # Store rect for click detection
        if not hasattr(self, 'menu_settings_button'):
            self.menu_settings_button = settings_btn_rect
        else:
            self.menu_settings_button = settings_btn_rect
        # ========================================

        draw_text(surface, "Created for Algorithmics", WIDTH//2, HEIGHT - 30, 
                FONT, GREY, center=True)
        # ---------------------------
        # Draw: Workshop
        # ---------------------------

    def draw_workshop(self, surface):
        draw_text(surface, "WORKSHOP // TUTORIAL", WIDTH//2, 50, TITLEFONT, NEON_GREEN, center=True)
        draw_text(surface, "Press 1-4 to input sequence (hidden patern:!B#4).", WIDTH//2, 100, FONT, CYAN, center=True)
        if not self.workshop_solved:
            draw_text(surface, f"Input so far: {self.workshop_input}", WIDTH//2, 140, FONT, WHITE, center=True)
        else:
            draw_text(surface, "Workshop solved!", WIDTH//2, 140, FONT, NEON_GREEN, center=True)

        # Mock terminal
        pygame.draw.rect(surface, (20, 20, 40), (50, 200, WIDTH - 100, 380), border_radius=10)
        pygame.draw.rect(surface, CYAN, (50, 200, WIDTH - 100, 380), 2, border_radius=10)
        draw_text(surface, "Old Santa OS Fragment: '...corruption detected in Chain core...'", 70, 230, FONT, NEON_GREEN)

    # ---------------------------
    # Draw: City
    # ---------------------------

    def draw_city(self, surface):
        draw_text(surface, "GIFTCHAIN CITY", WIDTH//2, 50, TITLEFONT,YELLOW , center=True)
        draw_text(surface, "Controls: WASD Move | SPACE Punch | F Spark | E Pulse", WIDTH//2, 90, FONT, NEON_GREEN, center=True)
        draw_text(surface,f"kills:{self.player.score /5}/20",10,140,FONT,YELLOW)

        # Draw enemies
        for e in self.enemies:
            if isinstance(e, SecurityBot):
                e.draw(surface)
            elif isinstance(e, GlitchReindeer):
                e.draw(surface)
            else:
                e.draw(surface)
        for pickup in self.health_pickups:
            pickup.draw(surface)

    # ---------------------------
    # Draw: Forest
    # ---------------------------

    def draw_forest(self, surface):
        draw_text(surface, "HOLOGROVE FOREST", WIDTH//2, 50, TITLEFONT, NEON_GREEN, center=True)
        draw_text(surface, "Rotate emitters 1-3. Target rotation is '2'.", WIDTH//2, 90, FONT, CYAN, center=True)
        for i, rot in enumerate(self.forest_emitters):
            x = 150 + i * 220
            y = 200
            pygame.draw.rect(surface, (40, 100, 40), (x, y, 120, 160))
            pygame.draw.rect(surface, NEON_GREEN, (x, y, 120, 160), 2)
            draw_text(surface, f"Emitter {i+1}", x + 15, y + 10, FONT, NEON_GREEN)
            draw_text(surface, f"ROT: {rot}", x + 30, y + 70, BIGFONT, WHITE)
        if self.holo_beast and self.holo_beast.alive:
            self.draw_boss_health_bar(surface, self.holo_beast, "HOLO-BEAST")
            self.holo_beast.draw(surface)

        for pickup in self.health_pickups:
            pickup.draw(surface)

    def draw_shop(self, surface):
        draw_text(surface, "ENGINEER'S WORKSHOP", WIDTH//2, 100, TITLEFONT, CYAN, center=True)
        draw_text(surface, "U — Upgrade Systems", WIDTH//2, 220, BIGFONT, NEON_GREEN, center=True)
        draw_text(surface, "K — Continue Mission (Laser Grid)", WIDTH//2, 280, BIGFONT, WHITE, center=True)
        draw_text(surface, f"Coins: {self.player.coins}", WIDTH//2, 350, BIGFONT, YELLOW, center=True)


    def draw_upgrade_menu(self, surface):
        draw_text(surface, "UPGRADE SYSTEMS", WIDTH//2, 80, TITLEFONT, NEON_GREEN, center=True)

        draw_text(surface, "1 — Health +10 (10 coins)", WIDTH//2, 200, BIGFONT, CYAN, center=True)
        draw_text(surface, "2 — Punch Damage +2 (8 coins)", WIDTH//2, 260, BIGFONT, WHITE, center=True)
        draw_text(surface, "3 — Spark Damage +2 (8 coins)", WIDTH//2, 320, BIGFONT, WHITE, center=True)
        draw_text(surface, "4 — Pulse Damage +1 (6 coins)", WIDTH//2, 380, BIGFONT, WHITE, center=True)
        draw_text(surface, "5 - Heal (5 coins)", WIDTH//2, 460, BIGFONT, WHITE, center=True)

        draw_text(surface, "K — Back to Shop", WIDTH//2, 490, FONT, DARK_BG, center=True) 
        draw_text(surface, f"Coins: {self.player.coins}", WIDTH//2, 550, BIGFONT, YELLOW, center=True)



    # ---------------------------
    # Draw: Laser Grid
    # ---------------------------

    def draw_laser_grid(self, surface):
        draw_text(surface, "CORECHAIN LASER GRID", WIDTH//2, 50, TITLEFONT, CYAN, center=True)
        draw_text(surface, "Avoid lasers! Survive or short-circuit.", WIDTH//2, 90, FONT, WHITE, center=True)
        
        # --- Draw Exit Label/Area ---
        if self.laser_exit_rect:
            color = NEON_GREEN if self.laser_grid_solved else GREEN
            # Draw the exit area rectangle
            pygame.draw.rect(surface, color, self.laser_exit_rect, 3) 
            # Draw the label inside
            draw_text(surface, "EXIT", self.laser_exit_rect.centerx, self.laser_exit_rect.centery, BIGFONT, color, center=True)

        # Draw lasers
        for laser in self.lasers:
            laser.draw(surface)

        # Draw boundary 
        boundary_rect = pygame.Rect(0, 10, WIDTH, HEIGHT - 100)
        pygame.draw.rect(surface, RED, boundary_rect, 5) 

        # Timer display
        timer_text = f"TIME LEFT: {self.laser_grid_timer // 60:02d}s"
        
        # Flash red when time is low (5 seconds left)
        if self.laser_grid_timer <= 60 * 5: 
            timer_color = RED if pygame.time.get_ticks() % 500 < 250 else YELLOW
        else:
            timer_color = YELLOW
        
        draw_text(surface, timer_text, 150, 90, BIGFONT, timer_color, center=True)

        if self.laser_grid_solved:
            draw_text(surface, "EXIT UNLOCKED! PRESS ENTER.", WIDTH//2, HEIGHT//2, BIGFONT, NEON_GREEN, center=True)

    # ---------------------------
    # Draw: Wiring Puzzle (drag-to-connect)
    # ---------------------------

    def draw_wiring_puzzle(self, surface):
        # Panel background rect
        panel_rect = pygame.Rect(50, 50, WIDTH - 100, HEIGHT - 200)

        # Outer panel
        pygame.draw.rect(surface, GREY, panel_rect, border_radius=15)

        # Inner rect (content area)
        inner_rect = panel_rect.inflate(-10, -10)

        # Scale background image
        bg_img = pygame.transform.smoothscale(
            self.panel_bg_img,
            inner_rect.size
        )

        # Rounded-corner mask
        mask_surf = pygame.Surface(inner_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(
            mask_surf,
            (255, 255, 255, 255),
            mask_surf.get_rect(),
            border_radius=10
        )

        # Apply mask to image (this adds rounded corners)
        bg_img = bg_img.convert_alpha()
        bg_img.blit(mask_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        # Draw image
        surface.blit(bg_img, inner_rect.topleft)

        # Border
        pygame.draw.rect(surface, CYAN, panel_rect, 5, border_radius=15)


        draw_text(surface, "CORECHAIN DOOR: WIRING CONNECTION", WIDTH//2, 80, font=BIGFONT, color=CYAN, center=True)
        draw_text(surface, "Click and drag from an startpoint to the matching colored endpoint on the opposite side.", WIDTH//2, 110, font=FONT, color=ORANGE, center=True)

        # Draw already matched lines (unique pairs)
        drawn_points = set()
        for (p1_x, p1_y), data1 in list(self.wiring_points.items()):
            if data1["matched"] and (p1_x, p1_y) not in drawn_points:
                # Find partner with same color on different side
                match = None
                for (p2_x, p2_y), data2 in list(self.wiring_points.items()):
                    if data2["matched"] and (p2_x, p2_y) != (p1_x, p1_y) and data2["color"] == data1["color"]:
                        # ensure we draw only one line between matched pair
                        if (p2_x, p2_y) not in drawn_points:
                            match = (p2_x, p2_y, data2["color"])
                            break
                if match:
                    pygame.draw.line(surface, data1["color"], (p1_x, p1_y), (match[0], match[1]), 8)
                    drawn_points.add((p1_x, p1_y))
                    drawn_points.add((match[0], match[1]))

        # Draw active dragging line (if dragging)
        if self.dragging and self.drag_start and self.drag_color:
            mx, my = pygame.mouse.get_pos()
            pygame.draw.line(surface, self.drag_color, (self.drag_start[0], self.drag_start[1]), (mx, my), 6)

        # Draw endpoints (circles)
        for (px, py), data in self.wiring_points.items():
            color = data["color"]
            if data["matched"]:
                # Matched endpoints flash neon or are outlined
                if pygame.time.get_ticks() % 500 < 250:
                    pygame.draw.circle(surface, color, (px, py), 12)
                else:
                    pygame.draw.circle(surface, NEON_GREEN, (px, py), 10)
            else:
                pygame.draw.circle(surface, color, (px, py), 10)
                pygame.draw.circle(surface, WHITE, (px, py), 10, 2)

        # Hints / instructions
        draw_text(surface, f"Connections: {self.matched_pairs}/4", WIDTH//2, HEIGHT - 180, font=BIGFONT, color=YELLOW, center=True)
        draw_text(surface, "If you make a wrong connection, the puzzle resets and you take some damage.", WIDTH//2, HEIGHT - 130, font=FONT, color=GREY, center=True)

    # ---------------------------
    # Draw: Tower (boss)
    # ---------------------------

    def draw_tower(self, surface):
        
        # Draw grid lines
        for i in range(0, WIDTH, 40):
            pygame.draw.line(surface, RED, (i, HEIGHT - 100), (i + 10, HEIGHT), 1)
        
        # Draw boss
        if self.harmonizer:
            self.harmonizer.draw(surface)
        # Draw player
        self.player.draw(surface)

        # Draw enemies (gift bombs)
        for e in self.enemies:
            e.draw(surface)
        
        
        
        # Draw bind effect
        if self.player.bound and self.harmonizer:
            pygame.draw.line(surface, PURPLE, self.player.rect.center, 
                        self.harmonizer.rect.midbottom, 4)
            pygame.draw.line(surface, PURPLE, self.player.rect.center, 
                        self.harmonizer.rect.midtop, 4)
            draw_text(surface, f"BOUND! MASH SPACE: {max(0, self.player.bound_timer/120*100):.0f}%", 
                    WIDTH//2, HEIGHT//2 + 100, color=RED, center=True)
        if self.harmonizer and self.harmonizer.alive:
            self.draw_boss_health_bar(surface, self.harmonizer, "⚡ HARMONIZER ⚡")

        for pickup in self.health_pickups:
            pickup.draw(surface)
        
        # ========================================
        # 🎬 DRAW CUTSCENE OVERLAY (ON TOP OF EVERYTHING)
        # ========================================
        self.cutscene_manager.draw()
    # ========================================
    # ---------------------------
    # Draw: End
    # ---------------------------

    def draw_end(self, surface):
        draw_text(surface, "GENUINE JOY RESTORED", WIDTH//2, HEIGHT//2 - 60, TITLEFONT, NEON_GREEN, center=True)
        draw_text(surface, "Families unplug and feel the real snow.", WIDTH//2, HEIGHT//2, BIGFONT, WHITE, center=True)
        draw_text(surface, f"Final Score: {self.player.score}", WIDTH//2, HEIGHT//2 + 80, BIGFONT, CYAN, center=True)
        draw_text(surface, "Press ESC to quit.", WIDTH//2, HEIGHT//2 + 140, FONT, GREY, center=True)

    # ---------------------------
    # Draw: common UI (console, progress)
    # ---------------------------

    def draw_common_ui(self, surface):
        # Console box (bottom)
        box_rect = (100, HEIGHT - 120, WIDTH - 200, 90)
        pygame.draw.rect(surface, (0, 0, 10), box_rect, border_radius=10)
        pygame.draw.rect(surface, CYAN, box_rect, 2, border_radius=10)

        # Dialog text (top of queue)
        if self.dialog_queue:
            top = self.dialog_queue[0]
            draw_text(surface, top, WIDTH // 2, HEIGHT - 75, FONT, WHITE, center=True)
            # Auto-pop dialog occasionally, but keep "press ENTER" prompts
            if pygame.time.get_ticks() % 2000 < 40 and not ("press ENTER" in top and self.state == STATE_WORKSHOP):
                try:
                    self.dialog_queue.popleft()
                except IndexError:
                    pass
        else:
            draw_text(surface, "A-12: System operational.", WIDTH // 2, HEIGHT - 75, FONT, GREY, center=True)

        # Progress indicator numbers right in the console
        self.draw_progress_bar(surface, box_rect)

        # Score & pulse cooldown indicators
        draw_text(surface, f"SCORE: {self.player.score}", WIDTH - 250, HEIGHT - 50, FONT, YELLOW)

        draw_text(surface, f"COINS: {self.player.coins}", 120, HEIGHT - 50, FONT, YELLOW)


        draw_text(surface, f"AMMO: {self.player.spark_ammo}/{self.player.SPARK_MAG_SIZE}", 120, HEIGHT - 75, FONT, YELLOW)


        

        PULSE_CD_WIDTH = 200
        PULSE_CD_HEIGHT = 18
        MARGIN = 10
        CD_Y = HEIGHT - 120 - MARGIN - PULSE_CD_HEIGHT
        CD_X = WIDTH - MARGIN - PULSE_CD_WIDTH

        pygame.draw.rect(surface, GREY, (CD_X, CD_Y, PULSE_CD_WIDTH, PULSE_CD_HEIGHT))
        max_cd = 300
        cd_ratio = 1 - (self.player.pulse_cd / max_cd) if self.player.pulse_cd > 0 else 1
        cd_color = CYAN if self.player.pulse_cd == 0 else PURPLE
        pygame.draw.rect(surface, cd_color, (CD_X, CD_Y, int(PULSE_CD_WIDTH * cd_ratio), PULSE_CD_HEIGHT))
        draw_text(surface, "EMOTION PULSE (E)", CD_X - 10, CD_Y + 1, color=cd_color)

    # ---------------------------
    # Draw: progress indicator in console
    # ---------------------------

    def draw_progress_bar(self, surface, box_rect):
        # Map states to numbers
        level_map = {
            STATE_WORKSHOP: ("1", 1),
            STATE_CITY: ("2", 2),
            STATE_FOREST: ("3", 3),
            STATE_TOWER: ("4", 4)
        }

        current_level_num = level_map.get(self.state, ("?", 0))[1]

        start_x = WIDTH - 205
        y = box_rect[1] + box_rect[3] // 2

        for state, (num_str, num) in level_map.items():
            color = CYAN if num == current_level_num else GREY
            font_size = BIGFONT if num == current_level_num else FONT
            draw_text(surface, num_str, start_x, y, font_size, color, center=True)
            if num < 4:
                pygame.draw.line(surface, GREY, (start_x + 10, y), (start_x + 30, y), 2)
                start_x += 30
            start_x += 20

    # ---------------------------
    # Mouse event handling for wiring (drag-to-connect)
    # ---------------------------

    def handle_mouse_event(self, pos, event_type):
        """
        Mouse handling for wiring puzzle:
         - event_type: "down" or "up"
         - On down: start drag if clicked an unmatched endpoint
         - On up: release; if released near a matching endpoint on opposite side, connect; else failure/reset
        """
        if self.state != STATE_WIRING_PUZZLE:
            return

        mx, my = pos

        if event_type == "down":
            # Start dragging if clicking an unmatched endpoint
            for (x, y), data in self.wiring_points.items():
                if data["matched"]:
                    continue
                if math.hypot(mx - x, my - y) < 18:
                    # Start drag
                    self.dragging = True
                    self.drag_color = data["color"]
                    self.drag_start = (x, y)
                    # Optional: add dialog feedback
                    self.dialog(f"Selected wire color. Drag to match.")
                    return

        elif event_type == "up":
            # If we aren't dragging, ignore
            if not self.dragging or not self.drag_start:
                self.dragging = False
                self.drag_color = None
                self.drag_start = None
                return

            # On release: check endpoints to find a valid match
            matched = False
            for (x, y), data in list(self.wiring_points.items()):
                if data["matched"]:
                    continue
                # If we release within radius of an endpoint
                if math.hypot(mx - x, my - y) < 18:
                    # Only match if color equal and the clicked endpoint is on opposite side
                    start_side = self.wiring_points[self.drag_start]["side"]
                    target_side = data["side"]
                    if data["color"] == self.drag_color and target_side != start_side and (x, y) != self.drag_start:
                        # Success: mark both matched
                        self.wiring_points[(x, y)]["matched"] = True
                        self.wiring_points[(self.drag_start[0], self.drag_start[1])]["matched"] = True
                        self.matched_pairs += 1
                        matched = True
                        self.dialog(f"Connection established: {self.matched_pairs}/4.")
                        break
                    else:
                        matched = False
                        break

            # If matched all pairs -> solved
            if self.matched_pairs == 4:
                self.wiring_solved = True
                self.dialog("Wiring puzzle complete.")

            # Wrong match or not matched: reset or penalize
            if not matched:
                # Penalize player and reset puzzle
                self.wiring_failed = True
                self.player.health -= 5
                # Reset is handled in update_wiring_puzzle next frame

            # Reset dragging state
            self.dragging = False
            self.drag_color = None
            self.drag_start = None

    # ---------------------------
    # Utility: reset whole game (optional)
    # ---------------------------
    def reset_game(self):
            """
            Reset game to initial state (for quitting to menu).
            
            ✅ FIX: Don't recreate audio managers - reuse globals!
            """
            # ❌ DON'T call self.__init__() - it recreates audio managers!
            
            # ✅ Instead, manually reset game state:
            
            # Reset player
            self.player = Player()
            
            # Clear world entities
            self.enemies = []
            self.giftbombs = []
            self.holo_beast = None
            self.harmonizer = None
            self.lasers = []
            
            # Reset state
            self.state = STATE_MENU
            self.dialog_queue.clear()
            self.cutscene_timer = 0
            
            # Reset progress
            self.kills = 0
            self.kills_enough = False
            self.zone_spawn_timer = 0
            
            # Reset puzzles
            self.workshop_solved = False
            self.workshop_input = []
            self.workshop_prompted = False
            self.forest_solved = False
            self.forest_emitters = [0, 0, 0]
            self.laser_grid_solved = False
            self.laser_grid_timer = 60 * 15
            self.wiring_solved = False
            self.matched_pairs = 0
            self.wiring_failed = False
            
            # Reset wiring puzzle
            self.setup_wiring_puzzle()
            
            # ✅ DON'T recreate audio managers - keep using globals!
            # music_manager and sound_manager stay intact with their settings
            
            print("🔄 Game reset - Audio systems preserved")
            music_manager.play("backgroundmusic.mp3")

    def setup_game_over(self):
        """Initialize game over screen UI"""
        music_manager.stop()
        sound_manager.play("explosion")
        
        button_width = 300
        button_height = 60
        button_spacing = 20
        center_x = WIDTH // 2
        start_y = HEIGHT // 2 + 20
        
        self.game_over_buttons = {
            'restart': Button(
                center_x - button_width // 2,
                start_y,
                button_width,
                button_height,
                "RESTART",
                color=(60, 180, 75)
            ),
            'quit': Button(
                center_x - button_width // 2,
                start_y + button_height + button_spacing,
                button_width,
                button_height,
                "QUIT TO MENU",
                color=(200, 50, 50)
            )
        }
        
        self.game_over_fade = 0
        self.game_over_pulse = 0
    
    def update_game_over(self, keys):
        """Update game over screen animation"""
        self.game_over_fade = min(self.game_over_fade + 5, 200)
        self.game_over_pulse = (self.game_over_pulse + 0.05) % (2 * math.pi)
        
        # ESC to quit
        if keys[pygame.K_ESCAPE]:
            self.handle_game_over_action('quit')
        
        # Enter to restart
        if keys[pygame.K_RETURN]:
            self.handle_game_over_action('restart')
    
    def handle_game_over_event(self, event):
        """Handle game over screen events"""
        if not self.game_over_buttons:
            return
        
        for action, button in self.game_over_buttons.items():
            button.handle_event(event)
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button.handle_event(event):
                    sound_manager.play("punch")
                    self.handle_game_over_action(action)
    
    def handle_game_over_action(self, action):
        """Execute game over action"""
        pygame.event.clear()  # Clear phantom clicks
        
        if action == 'restart':
            self.reset_game()
            self.state = STATE_WORKSHOP  # Or STATE_INTRO
            music_manager.play("backgroundmusic.mp3")
            self.dialog("A-12 systems rebooting...")
            
        elif action == 'quit':
            self.reset_game()
            self.state = STATE_MENU
            music_manager.play("backgroundmusic.mp3")
    
    def draw_game_over(self, surface):
        """Draw game over screen"""
        # Draw frozen game state in background
        self.draw_background(surface, DARK_BG)
        
        # Dark overlay with fade-in
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(self.game_over_fade)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Red vignette
        vignette = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(vignette, (100, 0, 0, 50), vignette.get_rect())
        surface.blit(vignette, (0, 0))
        
        # Pulsing title
        pulse_scale = 1 + 0.1 * math.sin(self.game_over_pulse)
        title_font = pygame.font.SysFont("Arial", 60, bold=True)
        title_text = title_font.render("SYSTEM FAILURE", True, (255, 50, 50))
        
        title_width = int(title_text.get_width() * pulse_scale)
        title_height = int(title_text.get_height() * pulse_scale)
        scaled_title = pygame.transform.scale(title_text, (title_width, title_height))
        
        title_x = WIDTH // 2 - title_width // 2
        title_y = HEIGHT // 2 - 150
        
        # Glow effect
        glow_surf = pygame.Surface((title_width + 20, title_height + 20), pygame.SRCALPHA)
        glow_surf.fill((255, 0, 0, 50))
        surface.blit(glow_surf, (title_x - 10, title_y - 10))
        surface.blit(scaled_title, (title_x, title_y))
        
        # Stats
        stats_font = pygame.font.SysFont("Arial", 24)
        stats_y = HEIGHT // 2 - 60
        
        score_text = stats_font.render(f"Final Score: {self.player.score}", True, (255, 255, 255))
        surface.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, stats_y))
        
        coins_text = stats_font.render(f"Coins Collected: {self.player.coins}", True, (255, 215, 0))
        surface.blit(coins_text, (WIDTH // 2 - coins_text.get_width() // 2, stats_y + 30))
        
        # Draw buttons
        button_font = pygame.font.SysFont("Arial", 24, bold=True)
        for button in self.game_over_buttons.values():
            button.draw(surface, button_font)
        
        # Hint
        hint_font = pygame.font.SysFont("Arial", 16)
        hint_text = hint_font.render("Press ESC to quit to menu | ENTER to restart", True, (150, 150, 150))
        surface.blit(hint_text, (WIDTH // 2 - hint_text.get_width() // 2, HEIGHT - 50))


def initialize_audio_systems():
    """Initialize audio systems with settings applied"""
    global music_manager, sound_manager
    
    print("\n========================================")
    print("🎵 Initializing Audio Systems...")
    print("========================================")
    
    # Create managers
    music_manager = MusicManager()
    sound_manager = SoundManager()
    
    # Apply saved settings
    print(f"📝 Music Volume Setting: {settings_manager.get('music_volume')}")
    settings_manager.apply_to_music_manager(music_manager)
    settings_manager.apply_to_sound_manager(sound_manager)
    
    print("✅ Audio initialized with correct volume")
    print("========================================\n")
    
    return music_manager, sound_manager




# ---------------------------
# Main loop
def main():
    """Main game loop with state-based game over"""
    # Initialize audio systems ONCE
    global music_manager, sound_manager
    music_manager, sound_manager = initialize_audio_systems()
    
    # Start music
    music_manager.play("backgroundmusic.mp3")
    
    # Create game instance
    game = Game()
    running = True
    
    # Show instructions
    game.dialog("Press F to fire spark, SPACE punch, E for pulse.")
    game.dialog("Press ENTER when prompted to progress between zones.")

    while running:
        CLOCK.tick(FPS)
        keys = pygame.key.get_pressed()
        
        # ========================================
        # 💀 CHECK FOR DEATH (Transition to game over state)
        # ========================================
        if game.player.health <= 0 and game.state != STATE_MENU and game.state != STATE_GAME_OVER:
            game.state = STATE_GAME_OVER
            game.setup_game_over()
        # ========================================
        
        # Event processing
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            
            # ========================================
            # 💀 GAME OVER EVENT HANDLING
            # ========================================
            elif game.state == STATE_GAME_OVER:
                game.handle_game_over_event(ev)
            # ========================================
            
            # Settings menu event handling
            elif game.state == STATE_SETTINGS:
                game.handle_settings_event(ev)
            
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                # Menu click handling
                if game.state == STATE_MENU:
                    mx, my = ev.pos
                    
                    # Play button
                    button_width, button_height = 240, 80
                    button_x, button_y = WIDTH // 2 - button_width // 2, HEIGHT // 2 + 50
                    btn_rect = pygame.Rect(button_x, button_y, button_width, button_height)
                    
                    if btn_rect.collidepoint((mx, my)):
                        game.state = STATE_INTRO
                    
                    # Settings button
                    elif hasattr(game, 'menu_settings_button') and game.menu_settings_button.collidepoint((mx, my)):
                        game.state = STATE_SETTINGS
                        sound_manager.play("punch")

            elif ev.type == pygame.KEYDOWN:
                # Quick debug: restart wiring puzzle
                if ev.key == pygame.K_r:
                    if game.state == STATE_WIRING_PUZZLE:
                        game.setup_wiring_puzzle()
                        game.dialog("Wiring puzzle restarted.")
                
                # Exit
                if ev.key == pygame.K_ESCAPE:
                    running = False

                # Upgrade shop logic
                if game.state == STATE_UPGRADE:
                    if ev.key == pygame.K_1:
                        cost = 10
                        if game.player.coins >= cost:
                            game.player.max_health += 10
                            game.player.health += 10
                            game.player.coins -= cost
                            game.dialog("Health Upgrade purchased! (+10 Max HP)")
                        else:
                            game.dialog("Insufficient coins for Health Upgrade.")
                    elif ev.key == pygame.K_2:
                        cost = 8
                        if game.player.coins >= cost:
                            game.player.punch_damage += 2
                            game.player.coins -= cost
                            game.dialog("Punch Damage Upgrade purchased! (+2 DMG)")
                        else:
                            game.dialog("Insufficient coins for Punch Damage Upgrade.")
                    elif ev.key == pygame.K_3:
                        cost = 8
                        if game.player.coins >= cost:
                            game.player.spark_damage += 2
                            game.player.coins -= cost
                            game.dialog("Spark Damage Upgrade purchased! (+2 DMG)")
                        else:
                            game.dialog("Insufficient coins for Spark Damage Upgrade.")
                    elif ev.key == pygame.K_4:
                        cost = 6
                        if game.player.coins >= cost:
                            game.player.pulse_damage += 1
                            game.player.coins -= cost
                            game.dialog("Pulse Damage Upgrade purchased! (+1 DMG)")
                        else:
                            game.dialog("Insufficient coins for Pulse Damage Upgrade.")
                    elif ev.key == pygame.K_5:
                        cost = 5
                        if game.player.coins >= cost:
                            healing_amount = game.player.max_health - game.player.health
                            
                            if healing_amount > 0:
                                game.player.health = game.player.max_health
                                game.player.coins -= cost
                                game.dialog(f"A-12: Systems restored! (+{healing_amount} HP)")
                            else:
                                game.dialog("A-12: Already at maximum health.")
                        else:
                            game.dialog("Insufficient coins for Full Heal.")
                    elif ev.key == pygame.K_k:
                        game.state = STATE_SHOP

                # Other state transitions
                if game.state == STATE_MENU and ev.key == pygame.K_RETURN:
                    game.state = STATE_INTRO
                if game.state == STATE_WORKSHOP and ev.key == pygame.K_RETURN and game.workshop_solved:
                    game.dialog_queue.clear()
                    game.state = STATE_CITY
                    game.dialog("Entering GiftChain City...")
                
                if ev.key == pygame.K_SPACE:
                    pass
                if ev.key == pygame.K_f:
                    if not hasattr(game, 'f_pressed_last') or not game.f_pressed_last:
                        game.player.fire_spark()
                        game.f_pressed_last = True
                if ev.key == pygame.K_r:
                    if game.player.start_reload():
                        game.dialog("Reloading...")
                    elif game.player.spark_ammo == game.player.SPARK_MAG_SIZE:
                        game.dialog("Spark ammo already full.")
                    elif game.player.reload_cd > 0:
                        game.dialog("Already reloading")
                
            elif ev.type == pygame.KEYUP:
                if ev.key == pygame.K_f:
                    game.f_pressed_last = False

            elif ev.type == pygame.MOUSEBUTTONDOWN:
                game.handle_mouse_event(ev.pos, "down")

            elif ev.type == pygame.MOUSEBUTTONUP:
                game.handle_mouse_event(ev.pos, "up")

        # ========================================
        # UPDATE (Different logic for game over)
        # ========================================
        if game.state == STATE_GAME_OVER:
            game.update_game_over(keys)
        else:
            game.update(keys)
        # ========================================

        # ========================================
        # DRAW (Different draw for game over)
        # ========================================
        if game.state == STATE_GAME_OVER:
            game.draw_game_over(WIN)
        else:
            game.draw(WIN)
        # ========================================
        
        pygame.display.flip()

    pygame.quit()


# ---------------------------
# Run game
# ---------------------------

if __name__ == "__main__":
    main()