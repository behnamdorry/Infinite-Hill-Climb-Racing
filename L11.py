import pygame
import sys
import random
import math

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1000, 600
FPS = 60
GRAVITY = 0.2
ENGINE_POWER = 0.4  # Increased engine power for steep slopes
BRAKE_POWER = 0.15  # Reduced brake power to prevent over-braking
ROTATION_SPEED = 2
TERRAIN_AHEAD_BUFFER = 500

# Crash parameters
MAX_CAR_ANGLE_ON_IMPACT = 80
MAX_VERTICAL_SPEED_ON_IMPACT = 15
MAX_HORIZONTAL_SPEED_ON_IMPACT = 10

# AI parameters
AI_LOOK_AHEAD_DISTANCE = 200  # Look further ahead
AI_LOOK_AHEAD_STEPS = 4
AI_SAFE_ANGLE = 80
AI_SAFE_DROP = 80
AI_OSCILLATION_SPEED = 0.3  # Slower oscillation for more consistent power

# Terrain generation limits
MAX_TERRAIN_SLOPE = 75
MAX_HEIGHT_CHANGE_PER_SEGMENT = 15

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
DARK_RED = (200, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
BROWN = (139, 69, 19)
SKY_BLUE = (135, 206, 235)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)

# Set up the display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Infinite Hill Climb Racing - Circular Arc Terrain")
clock = pygame.time.Clock()

class InfiniteTerrain:
    def __init__(self):
        self.segments = []
        self.segment_width = 8
        self.current_x = 0
        
        # Random terrain parameters - different each game
        self.base_height = HEIGHT - 200
        
        # Circular arc parameters for terrain generation
        self.arcs = []
        self.current_arc = None
        
        # Random seed for reproducible randomness (change each run)
        self.terrain_seed = random.randint(1, 10000)
        random.seed(self.terrain_seed)
        
        # Generate initial terrain
        self._generate_initial_terrain()
    
    def _generate_circular_arc(self, start_x, start_y, direction="up"):
        """Generate a circular arc for terrain generation"""
        # Random arc parameters
        arc_length = random.randint(100, 300)
        
        # Determine arc direction and properties
        if direction == "up":
            # Create an upward arc (hill)
            radius = random.randint(150, 400)
            center_x = start_x
            center_y = start_y + radius
            start_angle = -math.pi/2  # Starting from bottom
            angle_range = random.uniform(math.pi/6, math.pi/3)  # 30-60 degrees
        else:
            # Create a downward arc (valley)
            radius = random.randint(150, 400)
            center_x = start_x
            center_y = start_y - radius
            start_angle = math.pi/2  # Starting from top
            angle_range = random.uniform(math.pi/6, math.pi/3)  # 30-60 degrees
        
        return {
            'center_x': center_x,
            'center_y': center_y,
            'radius': radius,
            'start_angle': start_angle,
            'angle_range': angle_range,
            'length': arc_length,
            'direction': direction
        }
    
    def _get_slope_between_points(self, x1, y1, x2, y2):
        """Calculate slope between two points in degrees"""
        dx = x2 - x1
        dy = y2 - y1
        if dx == 0:
            return 90  # Vertical slope
        return math.degrees(math.atan2(dy, dx))
    
    def _generate_initial_terrain(self):
        """Generate starting flat platform and circular arc terrain"""
        # Start with random length flat platform
        flat_length = random.randint(30, 50)
        for i in range(flat_length):
            y = self.base_height
            self.segments.append((self.current_x, y))
            self.current_x += self.segment_width
        
        # Generate circular arc terrain
        initial_terrain_length = random.randint(400, 600)
        while self.current_x < initial_terrain_length:
            self._add_circular_arc_segment()
    
    def _add_circular_arc_segment(self):
        """Add terrain segments based on circular arcs"""
        # If we don't have a current arc or it's finished, create a new one
        if self.current_arc is None or self.current_x >= self.current_arc['start_x'] + self.current_arc['length']:
            # Determine next arc direction (alternate between up and down)
            if not self.arcs:
                direction = "up" if random.random() > 0.5 else "down"
            else:
                direction = "down" if self.arcs[-1]['direction'] == "up" else "up"
            
            # Create new arc
            start_x = self.current_x
            start_y = self.segments[-1][1] if self.segments else self.base_height
            self.current_arc = self._generate_circular_arc(start_x, start_y, direction)
            self.current_arc['start_x'] = start_x
            self.arcs.append(self.current_arc)
        
        # Generate points along the current arc
        arc = self.current_arc
        progress = (self.current_x - arc['start_x']) / arc['length']
        angle = arc['start_angle'] + progress * arc['angle_range']
        
        # Calculate point on circle
        x = arc['center_x'] + arc['radius'] * math.cos(angle)
        y = arc['center_y'] + arc['radius'] * math.sin(angle)
        
        # Apply slope constraints
        if len(self.segments) >= 2:
            prev_x, prev_y = self.segments[-1]
            prev_prev_x, prev_prev_y = self.segments[-2] if len(self.segments) >= 2 else (prev_x, prev_y)
            
            # Calculate current slope
            current_slope = self._get_slope_between_points(prev_x, prev_y, x, y)
            
            # If slope is too steep, adjust the point
            if abs(current_slope) > MAX_TERRAIN_SLOPE:
                # Calculate maximum allowed height change
                max_height_change = math.tan(math.radians(MAX_TERRAIN_SLOPE)) * self.segment_width
                
                # Adjust y to stay within slope limits
                if current_slope > 0:  # Uphill
                    y = min(y, prev_y + max_height_change)
                else:  # Downhill
                    y = max(y, prev_y - max_height_change)
            
            # Also limit sudden height changes
            height_diff = abs(y - prev_y)
            if height_diff > MAX_HEIGHT_CHANGE_PER_SEGMENT:
                if y > prev_y:
                    y = prev_y + MAX_HEIGHT_CHANGE_PER_SEGMENT
                else:
                    y = prev_y - MAX_HEIGHT_CHANGE_PER_SEGMENT
        
        # Ensure terrain stays within reasonable bounds
        min_height = HEIGHT // 3
        max_height = HEIGHT - 80
        y = max(min_height, min(max_height, y))
        
        # Add the point
        self.segments.append((self.current_x, y))
        self.current_x += self.segment_width
    
    def ensure_terrain_ahead(self, car_x):
        """Ensure terrain is generated ahead of the car position"""
        target_x = car_x + TERRAIN_AHEAD_BUFFER
        while self.current_x < target_x:
            self._add_circular_arc_segment()
    
    def get_terrain_points(self, camera_x):
        """Get visible terrain points based on camera position"""
        start_idx = max(0, int(camera_x // self.segment_width) - 5)
        end_idx = min(len(self.segments), start_idx + (WIDTH // self.segment_width) + 20)
        
        visible_points = []
        for i in range(start_idx, end_idx):
            x, y = self.segments[i]
            visible_points.append((x - camera_x, y))
        
        return visible_points
    
    def find_ground_height(self, x):
        """Find the height of the ground at absolute position x"""
        terrain_x = x
        self.ensure_terrain_ahead(x)
        
        segment_index = int(terrain_x // self.segment_width)
        
        if segment_index < 0:
            return self.segments[0][1]
        if segment_index >= len(self.segments) - 1:
            return self.segments[-1][1]
        
        x1, y1 = self.segments[segment_index]
        x2, y2 = self.segments[segment_index + 1]
        
        t = (terrain_x - x1) / (x2 - x1)
        return y1 + t * (y2 - y1)
    
    def find_ground_angle(self, x):
        """Find the angle of the ground at absolute position x in degrees"""
        terrain_x = x
        self.ensure_terrain_ahead(x)
        
        segment_index = int(terrain_x // self.segment_width)
        
        if segment_index < 1 or segment_index >= len(self.segments) - 2:
            return 0
        
        x1, y1 = self.segments[segment_index - 1]
        x2, y2 = self.segments[segment_index + 1]
        
        dx = x2 - x1
        dy = y2 - y1
        
        angle = math.degrees(math.atan2(dy, dx))
        return max(-MAX_TERRAIN_SLOPE, min(MAX_TERRAIN_SLOPE, angle))
    
    def get_terrain_info(self):
        """Get information about the generated terrain"""
        return {
            'seed': self.terrain_seed,
            'num_arcs': len(self.arcs),
            'generation_method': 'Circular Arcs'
        }

class Car:
    def __init__(self, x, y, terrain):
        self.x = x
        self.y = y
        self.width = 60
        self.height = 30
        self.wheel_radius = 12
        self.wheel_base = 40
        self.terrain = terrain
        
        # Physics properties
        self.vel_x = 0
        self.vel_y = 0
        self.angle = 0
        self.ground_angle = 0
        
        # Car state
        self.on_ground = False
        self.was_in_air = False
        self.engine_force = 0
        self.brake_force = 0
        self.crashed = False
        self.crash_reason = ""
        
        # For impact detection
        self.last_airborne_angle = 0
        self.last_airborne_vel_y = 0
        self.last_airborne_vel_x = 0

    def check_impact_crash(self):
        """Check for crash only when car impacts the ground after being airborne"""
        if self.was_in_air and self.on_ground:
            if abs(self.last_airborne_angle) > MAX_CAR_ANGLE_ON_IMPACT:
                self.crashed = True
                self.crash_reason = f"BAD LANDING ANGLE: {abs(self.last_airborne_angle):.1f}°"
                return True
            
            if abs(self.last_airborne_vel_y) > MAX_VERTICAL_SPEED_ON_IMPACT:
                self.crashed = True
                self.crash_reason = f"HARD LANDING: {abs(self.last_airborne_vel_y):.1f} m/s"
                return True
            
            if (abs(self.last_airborne_vel_x) > MAX_HORIZONTAL_SPEED_ON_IMPACT and 
                abs(self.last_airborne_angle) > 30):
                self.crashed = True
                self.crash_reason = f"SPEED + ANGLE: {abs(self.last_airborne_vel_x):.1f} m/s"
                return True
            
            if abs(self.last_airborne_angle) > 80:
                self.crashed = True
                self.crash_reason = "COMPLETELY FLIPPED!"
                return True
                
        return False

    def check_boundary_crash(self):
        """Check for boundary violations (always active)"""
        if self.y < -100:
            self.crashed = True
            self.crash_reason = "FLYING TOO HIGH!"
            return True
            
        if self.y > HEIGHT + 100:
            self.crashed = True
            self.crash_reason = "FELL OFF THE WORLD!"
            return True
            
        return False

    def update(self):
        if self.crashed:
            return
            
        self.terrain.ensure_terrain_ahead(self.x)
        
        # Get ground information
        self.ground_angle = self.terrain.find_ground_angle(self.x)
        ground_height = self.terrain.find_ground_height(self.x)
        
        # Check if car is on ground using wheel positions
        wheel_base = self.wheel_base
        front_wheel_x = self.x + wheel_base // 2 * math.cos(math.radians(self.ground_angle))
        rear_wheel_x = self.x - wheel_base // 2 * math.cos(math.radians(self.ground_angle))
        
        front_wheel_height = self.terrain.find_ground_height(front_wheel_x)
        rear_wheel_height = self.terrain.find_ground_height(rear_wheel_x)
        
        avg_ground_height = (front_wheel_height + rear_wheel_height) / 2
        car_bottom = self.y + self.height // 2
        
        # Track transition from air to ground
        was_on_ground = self.on_ground
        self.on_ground = car_bottom >= avg_ground_height - 5
        
        # Store airborne state for impact detection
        if not self.on_ground:
            self.was_in_air = True
            self.last_airborne_angle = self.angle
            self.last_airborne_vel_y = self.vel_y
            self.last_airborne_vel_x = self.vel_x
        elif self.was_in_air and self.on_ground:
            self.check_impact_crash()
            self.was_in_air = False
        
        # Apply physics
        if self.on_ground:
            gravity_x = GRAVITY * math.sin(math.radians(self.ground_angle))
            gravity_y = GRAVITY * math.cos(math.radians(self.ground_angle))
            
            total_force_x = self.engine_force - self.brake_force * math.copysign(1, self.vel_x)
            total_force_x += gravity_x
            
            self.vel_x += total_force_x
            self.vel_y = gravity_y
            
            if self.engine_force == 0 and self.brake_force == 0:
                self.vel_x *= 0.95
            
            self.y = avg_ground_height - self.height // 2 - 5
            
            target_angle = self.ground_angle
            angle_diff = target_angle - self.angle
            self.angle += angle_diff * 0.1
            
        else:
            self.vel_y += GRAVITY
            self.vel_x *= 0.99
            self.angle += self.vel_x * 0.3
        
        # Update position
        self.x += self.vel_x
        self.y += self.vel_y
        
        if self.x < 50:
            self.x = 50
            self.vel_x = max(0, self.vel_x)
        
        # Reset controls
        self.engine_force = 0
        self.brake_force = 0
        
        self.check_boundary_crash()

    def apply_control(self, keys):
        if self.crashed:
            return
            
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.engine_force = ENGINE_POWER
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.engine_force = -ENGINE_POWER
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.brake_force = BRAKE_POWER

    def draw(self, surface, camera_x):
        # Create car surface
        car_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Change color based on state
        if self.crashed:
            car_color = (100, 100, 100)
            outline_color = (50, 50, 50)
        elif self.was_in_air:
            car_color = (255, 200, 100)
            outline_color = (200, 150, 50)
        else:
            car_color = RED
            outline_color = DARK_RED
        
        # Draw car body
        body_rect = pygame.Rect(0, 0, self.width, self.height)
        pygame.draw.rect(car_surface, car_color, body_rect, border_radius=8)
        pygame.draw.rect(car_surface, outline_color, body_rect, 3, border_radius=8)
        
        if not self.crashed:
            pygame.draw.circle(car_surface, (255, 200, 150), (self.width // 2, self.height // 3), 8)
        else:
            pygame.draw.line(car_surface, RED, (10, 10), (self.width-10, self.height-10), 3)
            pygame.draw.line(car_surface, RED, (self.width-10, 10), (10, self.height-10), 3)
        
        # Rotate the car surface
        rotated_car = pygame.transform.rotate(car_surface, -self.angle)
        rot_rect = rotated_car.get_rect(center=(self.x - camera_x, self.y))
        
        # Draw wheels
        wheel_offset = self.height // 2 + 5
        
        # Front wheel
        front_wheel_x = self.x + (self.wheel_base // 2) * math.cos(math.radians(self.angle))
        front_wheel_y = self.y + (self.wheel_base // 2) * math.sin(math.radians(self.angle))
        wheel_color = BLACK if not self.crashed else (50, 50, 50)
        pygame.draw.circle(surface, wheel_color, (int(front_wheel_x - camera_x), int(front_wheel_y + wheel_offset)), self.wheel_radius)
        pygame.draw.circle(surface, WHITE, (int(front_wheel_x - camera_x), int(front_wheel_y + wheel_offset)), self.wheel_radius - 4)
        
        # Rear wheel
        rear_wheel_x = self.x - (self.wheel_base // 2) * math.cos(math.radians(self.angle))
        rear_wheel_y = self.y - (self.wheel_base // 2) * math.sin(math.radians(self.angle))
        pygame.draw.circle(surface, wheel_color, (int(rear_wheel_x - camera_x), int(rear_wheel_y + wheel_offset)), self.wheel_radius)
        pygame.draw.circle(surface, WHITE, (int(rear_wheel_x - camera_x), int(rear_wheel_y + wheel_offset)), self.wheel_radius - 4)
        
        # Draw the rotated car body
        surface.blit(rotated_car, rot_rect.topleft)

class AggressiveAI:
    def __init__(self, car, terrain):
        self.car = car
        self.terrain = terrain
        self.current_action = "ACCELERATE"
        self.analysis_points = []
        self.oscillation_timer = 0
        self.stuck_timer = 0
        self.last_x_position = car.x
        
    def analyze_terrain_ahead(self):
        """Analyze the terrain ahead of the car and return decision"""
        self.analysis_points = []
        
        current_height = self.terrain.find_ground_height(self.car.x)
        current_angle = self.terrain.find_ground_angle(self.car.x)
        
        # Look ahead at multiple points
        max_slope_ahead = 0
        min_slope_ahead = 0
        max_drop_ahead = 0
        has_steep_climb = False
        has_steep_drop = False
        upcoming_terrain = []
        
        for i in range(AI_LOOK_AHEAD_STEPS):
            look_ahead_x = self.car.x + (i + 1) * (AI_LOOK_AHEAD_DISTANCE / AI_LOOK_AHEAD_STEPS)
            look_ahead_height = self.terrain.find_ground_height(look_ahead_x)
            look_ahead_angle = self.terrain.find_ground_angle(look_ahead_x)
            
            self.analysis_points.append((look_ahead_x, look_ahead_height))
            upcoming_terrain.append({
                'x': look_ahead_x,
                'height': look_ahead_height,
                'angle': look_ahead_angle
            })
            
            # Check for steep climbs
            if look_ahead_angle > 30:
                has_steep_climb = True
                max_slope_ahead = max(max_slope_ahead, look_ahead_angle)
            
            # Check for steep descents
            if look_ahead_angle < -30:
                min_slope_ahead = min(min_slope_ahead, look_ahead_angle)
            
            # Check for steep drops
            height_diff = current_height - look_ahead_height
            if height_diff > 50:
                has_steep_drop = True
                max_drop_ahead = max(max_drop_ahead, height_diff)
        
        return {
            'current_angle': current_angle,
            'max_slope_ahead': max_slope_ahead,
            'min_slope_ahead': min_slope_ahead,
            'max_drop_ahead': max_drop_ahead,
            'has_steep_climb': has_steep_climb,
            'has_steep_drop': has_steep_drop,
            'is_airborne': not self.car.on_ground,
            'current_speed': abs(self.car.vel_x),
            'upcoming_terrain': upcoming_terrain
        }
    
    def check_if_stuck(self):
        """Check if car is stuck (not moving forward)"""
        if abs(self.car.x - self.last_x_position) < 0.5 and self.car.on_ground:
            self.stuck_timer += 1
        else:
            self.stuck_timer = 0
        
        self.last_x_position = self.car.x
        return self.stuck_timer > 60  # Stuck for 1 second
    
    def make_decision(self, analysis):
        """Aggressive AI decision making for steep slopes"""
        
        # If stuck, use aggressive strategy
        if self.check_if_stuck():
            return "AGGRESSIVE_ACCELERATE"
        
        # Rule 1: If airborne, minimal control
        if analysis['is_airborne']:
            if abs(self.car.angle) > 45:
                return "BRAKE"  # Gentle brake to rotate
            else:
                return "COAST"
        
        current_speed = analysis['current_speed']
        current_angle = analysis['current_angle']
        
        # Rule 2: On very steep climbs (>60°), full power with occasional brake pulses
        if current_angle > 60:
            self.oscillation_timer += 0.1
            if math.sin(self.oscillation_timer) > 0.8:  # Short brake pulses
                return "BRAKE"
            else:
                return "ACCELERATE"
        
        # Rule 3: On steep climbs (45°-60°), mostly accelerate with rare brakes
        if current_angle > 45:
            if current_speed < 2.0:  # Too slow, need more power
                return "ACCELERATE"
            elif current_speed > 8.0:  # Too fast, gentle brake
                return "BRAKE"
            else:
                return "ACCELERATE"  # Default to accelerate on steep hills
        
        # Rule 4: On moderate climbs (20°-45°), balance speed
        if current_angle > 20:
            if current_speed < 3.0:
                return "ACCELERATE"
            elif current_speed > 6.0:
                return "BRAKE"
            else:
                return "ACCELERATE"
        
        # Rule 5: On flat or gentle terrain, maintain good speed
        if abs(current_angle) < 20:
            if current_speed < 4.0:
                return "ACCELERATE"
            elif current_speed > 7.0:
                return "BRAKE"
            else:
                return "COAST"
        
        # Rule 6: On descents, control speed but don't over-brake
        if current_angle < -20:
            if current_speed < 3.0:
                return "ACCELERATE"  # Need some speed even downhill
            elif current_speed > 8.0:
                return "BRAKE"
            else:
                return "COAST"
        
        # Rule 7: If approaching a steep drop, prepare but don't stop
        if analysis['has_steep_drop']:
            if current_speed > 10.0:
                return "BRAKE"
            elif current_speed < 4.0:
                return "ACCELERATE"  # Need speed to clear gaps
            else:
                return "COAST"
        
        # Default: Keep moving forward
        return "ACCELERATE"
    
    def update(self):
        """Update AI decision and apply controls"""
        analysis = self.analyze_terrain_ahead()
        decision = self.make_decision(analysis)
        self.current_action = decision
        
        # Apply aggressive controls
        if decision == "AGGRESSIVE_ACCELERATE":
            self.car.engine_force = ENGINE_POWER * 1.5  # Extra power when stuck
            self.car.brake_force = 0
        elif decision == "ACCELERATE":
            self.car.engine_force = ENGINE_POWER
            self.car.brake_force = 0
        elif decision == "BRAKE":
            self.car.engine_force = 0
            self.car.brake_force = BRAKE_POWER * 0.5  # Gentle braking
        elif decision == "COAST":
            self.car.engine_force = 0
            self.car.brake_force = 0
    
    def draw_debug_info(self, surface, camera_x):
        """Draw AI analysis information for debugging"""
        for i, (x, y) in enumerate(self.analysis_points):
            angle = self.terrain.find_ground_angle(x)
            if angle > 60:
                color = RED
            elif angle > 45:
                color = ORANGE
            elif angle > 20:
                color = YELLOW
            else:
                color = GREEN
            
            pygame.draw.circle(surface, color, (int(x - camera_x), int(y)), 8)
            pygame.draw.circle(surface, WHITE, (int(x - camera_x), int(y)), 4)
        
        font = pygame.font.Font(None, 24)
        decision_text = font.render(f"AI: {self.current_action}", True, PURPLE)
        speed_text = font.render(f"Speed: {abs(self.car.vel_x):.1f}", True, BLUE)
        slope_text = font.render(f"Slope: {self.terrain.find_ground_angle(self.car.x):.1f}°", True, BLACK)
        stuck_text = font.render(f"Stuck: {self.stuck_timer}", True, RED if self.stuck_timer > 0 else BLACK)
        
        surface.blit(decision_text, (WIDTH - 180, HEIGHT - 90))
        surface.blit(speed_text, (WIDTH - 180, HEIGHT - 70))
        surface.blit(slope_text, (WIDTH - 180, HEIGHT - 50))
        surface.blit(stuck_text, (WIDTH - 180, HEIGHT - 30))

# Create infinite terrain with circular arc generation
terrain = InfiniteTerrain()
car_start_x = 100
car_start_y = terrain.find_ground_height(car_start_x) - 50
car = Car(car_start_x, car_start_y, terrain)

# Create Aggressive AI
ai = AggressiveAI(car, terrain)

# Camera offset for scrolling
camera_x = 0
game_over = False
best_distance = 0
ai_enabled = True

# Get terrain info for display
terrain_info = terrain.get_terrain_info()

# Main game loop
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_r:
                # Generate completely new random terrain
                terrain = InfiniteTerrain()
                car_start_x = 100
                car_start_y = terrain.find_ground_height(car_start_x) - 50
                car = Car(car_start_x, car_start_y, terrain)
                ai = AggressiveAI(car, terrain)
                game_over = False
                terrain_info = terrain.get_terrain_info()
            elif event.key == pygame.K_SPACE and game_over:
                # Restart with same terrain
                car = Car(car_start_x, car_start_y, terrain)
                ai = AggressiveAI(car, terrain)
                game_over = False
            elif event.key == pygame.K_t:
                ai_enabled = not ai_enabled
            elif event.key == pygame.K_n:
                # Generate new random terrain without resetting position
                terrain = InfiniteTerrain()
                terrain_info = terrain.get_terrain_info()

    if not game_over:
        keys = pygame.key.get_pressed()
        
        if ai_enabled:
            ai.update()
        else:
            car.apply_control(keys)
        
        car.update()
        
        best_distance = max(best_distance, car.x)
        
        if car.crashed:
            game_over = True
        
        target_camera_x = car.x - WIDTH // 3
        camera_x += (target_camera_x - camera_x) * 0.1
        camera_x = max(0, camera_x)
        
        terrain.ensure_terrain_ahead(car.x)
    
    # Drawing
    screen.fill(SKY_BLUE)
    
    # Draw terrain
    visible_terrain = terrain.get_terrain_points(camera_x)
    if len(visible_terrain) > 1:
        pygame.draw.lines(screen, BROWN, False, visible_terrain, 5)
        fill_points = visible_terrain + [(visible_terrain[-1][0], HEIGHT), (visible_terrain[0][0], HEIGHT)]
        pygame.draw.polygon(screen, GREEN, fill_points)
    
    # Draw car
    car.draw(screen, camera_x)
    
    # Draw AI debug info if AI is enabled
    if ai_enabled and not game_over:
        ai.draw_debug_info(screen, camera_x)
    
    # Draw HUD with physics info
    font = pygame.font.Font(None, 36)
    speed_text = font.render(f"Speed: {abs(car.vel_x):.1f}", True, BLACK)
    current_angle = terrain.find_ground_angle(car.x)
    angle_text = font.render(f"Slope: {current_angle:.1f}°", True, BLACK)
    state_text = font.render("GROUND" if car.on_ground else "AIRBORNE", True, BLACK)
    distance_text = font.render(f"Distance: {int(car.x)}m", True, BLACK)
    best_text = font.render(f"Best: {int(best_distance)}m", True, BLACK)
    
    screen.blit(speed_text, (10, 10))
    screen.blit(angle_text, (10, 50))
    screen.blit(state_text, (10, 90))
    screen.blit(distance_text, (10, 130))
    screen.blit(best_text, (10, 170))
    
    # Draw AI status
    ai_status = "AI: ON" if ai_enabled else "AI: OFF"
    ai_color = GREEN if ai_enabled else RED
    ai_text = font.render(ai_status, True, ai_color)
    screen.blit(ai_text, (10, 210))
    
    # Draw terrain generation info
    seed_text = font.render(f"Seed: {terrain_info['seed']}", True, PURPLE)
    method_text = font.render(f"Method: {terrain_info['generation_method']}", True, PURPLE)
    screen.blit(seed_text, (10, 250))
    screen.blit(method_text, (10, 290))
    
    # Draw AI strategy info
    strategy_text = font.render("AI: Aggressive Slope Climbing", True, BLUE)
    screen.blit(strategy_text, (10, 330))
    
    # Draw slope warning
    if abs(current_angle) > 60:
        warning_font = pygame.font.Font(None, 32)
        warning_text = warning_font.render("EXTREME SLOPE!", True, RED)
        screen.blit(warning_text, (WIDTH // 2 - 100, 30))
    
    # Draw impact warnings
    if not car.crashed and car.was_in_air:
        warning_font = pygame.font.Font(None, 24)
        
        if abs(car.angle) > MAX_CAR_ANGLE_ON_IMPACT * 0.8:
            warning_text = warning_font.render("WARNING: BAD LANDING ANGLE!", True, ORANGE)
            screen.blit(warning_text, (WIDTH // 2 - 150, 60))
        
        if abs(car.vel_y) > MAX_VERTICAL_SPEED_ON_IMPACT * 0.8:
            warning_text = warning_font.render("WARNING: HARD LANDING!", True, ORANGE)
            screen.blit(warning_text, (WIDTH // 2 - 150, 90))
    
    # Draw crash screen
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        screen.blit(overlay, (0, 0))
        
        crash_font = pygame.font.Font(None, 72)
        crash_text = crash_font.render("CRASH!", True, RED)
        reason_font = pygame.font.Font(None, 48)
        reason_text = reason_font.render(car.crash_reason, True, YELLOW)
        restart_font = pygame.font.Font(None, 36)
        restart_text = restart_font.render("Press SPACE to restart or R for new terrain", True, WHITE)
        
        screen.blit(crash_text, (WIDTH // 2 - crash_text.get_width() // 2, HEIGHT // 2 - 60))
        screen.blit(reason_text, (WIDTH // 2 - reason_text.get_width() // 2, HEIGHT // 2))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 60))
    
    # Draw controls help
    controls_font = pygame.font.Font(None, 24)
    controls = [
        "CONTROLS:",
        "T: Toggle AI",
        "R: New Random Terrain",
        "N: New Terrain (Keep Position)",
        "ESC: Quit"
    ]
    
    for i, text in enumerate(controls):
        control_text = controls_font.render(text, True, BLACK)
        screen.blit(control_text, (WIDTH - 200, 10 + i * 25))
    
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()