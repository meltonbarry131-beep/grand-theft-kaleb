#!/usr/bin/env python3
"""
BLOODBATH RPG - EXPANDED EDITION
Arrow keys or WASD to move, click to shoot, space to melee/interact
V to enter/exit vehicles, E to enter buildings, TAB for map, M for missions
"""

import pygame
import sys
import random
import math
import json
import os

pygame.init()

SCREEN_W, SCREEN_H = 1280, 720
TILE = 64
MAP_W, MAP_H = 100, 100
FPS = 60

# Enhanced color palette
C = {
    'bg': (20, 20, 35),
    'blood': (180, 0, 0),
    'blood_dark': (120, 0, 0),
    'purple': (120, 0, 200),
    'purple_dark': (80, 0, 140),
    'pink': (255, 50, 150),
    'red': (220, 20, 20),
    'gray': (45, 45, 55),
    'gray_light': (70, 70, 85),
    'neon': (0, 255, 255),
    'neon_dim': (0, 180, 180),
    'gold': (255, 215, 0),
    'gold_dark': (180, 150, 0),
    'white': (255, 255, 255),
    'yellow': (255, 255, 0),
    'green': (0, 255, 100),
    'green_dark': (0, 180, 70),
    'cop': (20, 20, 200),
    'swat': (10, 10, 80),
    'fbi': (50, 50, 50),
    'gang_red': (200, 50, 50),
    'gang_blue': (50, 50, 200),
    'gang_green': (50, 200, 50),
    'table': (100, 60, 20),
    'civilian': (200, 180, 160),
    'road': (40, 40, 50),
    'road_line': (200, 200, 50),
    'car_red': (200, 40, 40),
    'car_blue': (40, 40, 200),
    'car_black': (30, 30, 35),
    'car_white': (220, 220, 230),
    'hospital': (200, 200, 220),
    'casino': (255, 200, 0),
    'night': (10, 10, 30),
    'day': (80, 120, 180),
}

F = {
    'main': pygame.font.SysFont("arial", 28, bold=True),
    'big': pygame.font.SysFont("arial", 72, bold=True),
    'medium': pygame.font.SysFont("arial", 36, bold=True),
    'small': pygame.font.SysFont("arial", 20),
    'tiny': pygame.font.SysFont("arial", 16),
    'micro': pygame.font.SysFont("arial", 12),
}

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("BLOODBATH RPG - EXPANDED EDITION")
clock = pygame.time.Clock()


# ═══════════════════════════════════════════════════════════════════
# WEAPON DEFINITIONS
# ═══════════════════════════════════════════════════════════════════

WEAPONS = {
    'fists': {'damage': 20, 'range': 70, 'cooldown': 20, 'ammo_per_shot': 0, 'spread': 0, 'shots': 1, 'price': 0, 'bullet_speed': 0},
    'knife': {'damage': 40, 'range': 90, 'cooldown': 15, 'ammo_per_shot': 0, 'spread': 0, 'shots': 1, 'price': 100, 'bullet_speed': 0},
    'bat': {'damage': 50, 'range': 100, 'cooldown': 25, 'ammo_per_shot': 0, 'spread': 0, 'shots': 1, 'price': 150, 'bullet_speed': 0},
    'pistol': {'damage': 25, 'range': 500, 'cooldown': 12, 'ammo_per_shot': 1, 'spread': 0.08, 'shots': 1, 'price': 200, 'bullet_speed': 22},
    'revolver': {'damage': 45, 'range': 600, 'cooldown': 25, 'ammo_per_shot': 1, 'spread': 0.05, 'shots': 1, 'price': 400, 'bullet_speed': 28},
    'uzi': {'damage': 15, 'range': 400, 'cooldown': 4, 'ammo_per_shot': 1, 'spread': 0.18, 'shots': 1, 'price': 600, 'bullet_speed': 20},
    'shotgun': {'damage': 20, 'range': 300, 'cooldown': 35, 'ammo_per_shot': 1, 'spread': 0.25, 'shots': 6, 'price': 800, 'bullet_speed': 18},
    'ak47': {'damage': 30, 'range': 700, 'cooldown': 6, 'ammo_per_shot': 1, 'spread': 0.12, 'shots': 1, 'price': 1500, 'bullet_speed': 26},
    'sniper': {'damage': 100, 'range': 1200, 'cooldown': 60, 'ammo_per_shot': 1, 'spread': 0.02, 'shots': 1, 'price': 2500, 'bullet_speed': 40},
    'rpg': {'damage': 150, 'range': 800, 'cooldown': 120, 'ammo_per_shot': 1, 'spread': 0.05, 'shots': 1, 'price': 5000, 'bullet_speed': 15, 'explosive': True},
    'molotov': {'damage': 80, 'range': 400, 'cooldown': 90, 'ammo_per_shot': 1, 'spread': 0, 'shots': 1, 'price': 100, 'bullet_speed': 12, 'fire': True},
}

MELEE_WEAPONS = ['fists', 'knife', 'bat']


# ═══════════════════════════════════════════════════════════════════
# DRUG SYSTEM
# ═══════════════════════════════════════════════════════════════════

DRUGS = {
    'weed': {'base_price': 20, 'variance': 0.3, 'heat': 0.1},
    'coke': {'base_price': 100, 'variance': 0.4, 'heat': 0.3},
    'crack': {'base_price': 150, 'variance': 0.5, 'heat': 0.4},
    'meth': {'base_price': 200, 'variance': 0.6, 'heat': 0.5},
    'heroin': {'base_price': 300, 'variance': 0.5, 'heat': 0.6},
}


# ═══════════════════════════════════════════════════════════════════
# MISSION DEFINITIONS
# ═══════════════════════════════════════════════════════════════════

MISSION_TEMPLATES = [
    {'type': 'kill_cops', 'desc': 'Eliminate {count} cops', 'count': (3, 8), 'reward': (500, 2000), 'heat': 2},
    {'type': 'kill_gang', 'desc': 'Take out {count} {gang} gang members', 'count': (3, 6), 'reward': (400, 1500), 'heat': 1},
    {'type': 'delivery', 'desc': 'Deliver package to marked location', 'count': (1, 1), 'reward': (300, 800), 'heat': 0},
    {'type': 'collect', 'desc': 'Collect {count} drops around the city', 'count': (3, 5), 'reward': (400, 1200), 'heat': 0},
    {'type': 'survive', 'desc': 'Survive {count} seconds at 5 stars', 'count': (30, 60), 'reward': (1000, 3000), 'heat': 5},
    {'type': 'race', 'desc': 'Reach destination in {count} seconds', 'count': (30, 60), 'reward': (500, 1500), 'heat': 0},
    {'type': 'steal_car', 'desc': 'Steal a {car_type} and bring it to the garage', 'count': (1, 1), 'reward': (600, 1500), 'heat': 1},
    {'type': 'protection', 'desc': 'Protect the target for {count} seconds', 'count': (30, 60), 'reward': (800, 2000), 'heat': 2},
]


# ═══════════════════════════════════════════════════════════════════
# SKILL TREE
# ═══════════════════════════════════════════════════════════════════

SKILLS = {
    'vitality': {'name': 'Vitality', 'desc': '+20 Max HP per level', 'max': 10, 'cost': 1},
    'speed': {'name': 'Speed', 'desc': '+0.5 Move Speed per level', 'max': 8, 'cost': 1},
    'accuracy': {'name': 'Accuracy', 'desc': '-10% Spread per level', 'max': 5, 'cost': 2},
    'reload': {'name': 'Quick Hands', 'desc': '-10% Shoot Cooldown per level', 'max': 5, 'cost': 2},
    'haggle': {'name': 'Haggle', 'desc': '-5% Shop Prices per level', 'max': 5, 'cost': 1},
    'income': {'name': 'Business Sense', 'desc': '+$5 Passive Income per level', 'max': 10, 'cost': 1},
    'intimidation': {'name': 'Intimidation', 'desc': 'Civilians drop +$10 per level', 'max': 5, 'cost': 1},
    'stealth': {'name': 'Stealth', 'desc': 'Wanted decays 10% faster per level', 'max': 5, 'cost': 2},
    'armor': {'name': 'Thick Skin', 'desc': '-5% Damage Taken per level', 'max': 5, 'cost': 2},
    'driving': {'name': 'Driving', 'desc': '+10% Vehicle Speed per level', 'max': 5, 'cost': 1},
}


# ═══════════════════════════════════════════════════════════════════
# PLAYER CLASS
# ═══════════════════════════════════════════════════════════════════

class Player:
    def __init__(self):
        self.x, self.y = 800, 800
        self.w, self.h = 40, 60
        self.base_speed = 7
        self.health = 100
        self.max_health = 100
        self.armor = 0
        self.max_armor = 100
        self.cash = 1500
        self.wanted = 0
        self.alive = True
        self.respawn_timer = 0
        self.shoot_cooldown = 0
        
        # Weapons
        self.weapons = ['fists', 'pistol']
        self.current_weapon = 1
        self.ammo = {'pistol': 50, 'revolver': 0, 'uzi': 0, 'shotgun': 0, 'ak47': 0, 'sniper': 0, 'rpg': 0, 'molotov': 0}
        
        # Drugs
        self.drugs = {name: 0 for name in DRUGS}
        
        # Skills & XP
        self.level = 1
        self.xp = 0
        self.xp_to_level = 100
        self.skill_points = 3
        self.skills = {name: 0 for name in SKILLS}
        
        # Stats
        self.kills = {'cops': 0, 'civilians': 0, 'gang': 0}
        self.total_earnings = 0
        self.time_played = 0
        
        # Building state
        self.inside = False
        self.building_type = None
        self.building_data = None
        self.entry_pos = (800, 800)
        
        # Vehicle
        self.in_vehicle = False
        self.vehicle = None
        
        # Cooking minigame
        self.cooking = False
        self.cook_stage = 0
        self.cook_bar = 0.0
        self.cook_target = 0.5
        self.cook_zone = 0.15
        self.cook_speed = 0.012
        
        # Strip club
        self.mash_count = 0
        self.mash_target = 20
        
        # Gambling
        self.bet_amount = 100
        self.gambling_result = None
        self.gambling_timer = 0
        
        # Effects
        self.screen_shake = 0
        self.damage_flash = 0
        self.speed_boost = 0
        self.damage_boost = 0
        
        # Hoes (workers)
        self.hoes = 2
    
    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)
    
    @property
    def center(self):
        return (self.x + self.w//2, self.y + self.h//2)
    
    @property
    def speed(self):
        base = self.base_speed + self.skills['speed'] * 0.5
        if self.speed_boost > 0:
            base *= 1.5
        return base
    
    @property
    def weapon(self):
        if 0 <= self.current_weapon < len(self.weapons):
            return self.weapons[self.current_weapon]
        return 'fists'
    
    def get_weapon_data(self):
        return WEAPONS.get(self.weapon, WEAPONS['fists'])
    
    def add_xp(self, amount):
        self.xp += amount
        while self.xp >= self.xp_to_level:
            self.xp -= self.xp_to_level
            self.level += 1
            self.skill_points += 2
            self.xp_to_level = int(self.xp_to_level * 1.5)
    
    def take_damage(self, amount):
        # Apply armor skill
        reduction = self.skills['armor'] * 0.05
        amount = int(amount * (1 - reduction))
        
        # Armor absorbs first
        if self.armor > 0:
            absorbed = min(self.armor, amount)
            self.armor -= absorbed
            amount -= absorbed
        
        self.health -= amount
        self.damage_flash = 10
        
        if self.health <= 0:
            self.alive = False
            self.respawn_timer = 180
            return True
        return False


# ═══════════════════════════════════════════════════════════════════
# NPC CLASSES
# ═══════════════════════════════════════════════════════════════════

class Cop:
    def __init__(self, x, y, cop_type='cop'):
        self.x, self.y = x, y
        self.w, self.h = 40, 60
        self.cop_type = cop_type
        
        if cop_type == 'cop':
            self.health = self.max_health = 80
            self.damage = 15
            self.speed = 3.0
            self.accuracy = 0.12
            self.shoot_rate = 70
            self.color = C['cop']
        elif cop_type == 'swat':
            self.health = self.max_health = 150
            self.damage = 25
            self.speed = 3.5
            self.accuracy = 0.08
            self.shoot_rate = 45
            self.color = C['swat']
        elif cop_type == 'fbi':
            self.health = self.max_health = 200
            self.damage = 35
            self.speed = 4.0
            self.accuracy = 0.05
            self.shoot_rate = 35
            self.color = C['fbi']
        
        self.shoot_timer = 0
        self.angle = random.random() * 6.28
        self.alert = False
        self.target_x = x
        self.target_y = y
        self.patrol_timer = 0
    
    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)
    
    @property
    def center(self):
        return (self.x + self.w//2, self.y + self.h//2)


class GangMember:
    def __init__(self, x, y, gang):
        self.x, self.y = x, y
        self.w, self.h = 38, 58
        self.gang = gang
        self.health = self.max_health = 70
        self.damage = 20
        self.speed = 3.2
        self.shoot_timer = 0
        self.angle = random.random() * 6.28
        self.alert = False
        self.hostile_to_player = False
        
        if gang == 'red':
            self.color = C['gang_red']
        elif gang == 'blue':
            self.color = C['gang_blue']
        else:
            self.color = C['gang_green']
    
    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)
    
    @property
    def center(self):
        return (self.x + self.w//2, self.y + self.h//2)


class Civilian:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.w, self.h = 35, 55
        self.angle = random.random() * 6.28
        self.move_timer = random.randint(60, 180)
        self.color = (
            random.randint(150, 220),
            random.randint(130, 200),
            random.randint(120, 180)
        )
        self.cash = random.randint(5, 50)
        self.scared = False
        self.scared_timer = 0
    
    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)
    
    @property
    def center(self):
        return (self.x + self.w//2, self.y + self.h//2)


class Hoe:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.w, self.h = 30, 50
        self.color = (
            random.randint(200, 255),
            random.randint(50, 150),
            random.randint(150, 255)
        )
        self.income_timer = 0
        self.level = 1
    
    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)


# ═══════════════════════════════════════════════════════════════════
# VEHICLE CLASS
# ═══════════════════════════════════════════════════════════════════

class Vehicle:
    def __init__(self, x, y, car_type='sedan'):
        self.x, self.y = x, y
        self.angle = random.random() * 6.28
        self.speed = 0
        self.car_type = car_type
        
        if car_type == 'sedan':
            self.w, self.h = 50, 100
            self.max_speed = 12
            self.acceleration = 0.3
            self.handling = 0.06
            self.health = self.max_health = 200
            self.color = random.choice([C['car_red'], C['car_blue'], C['car_black'], C['car_white']])
        elif car_type == 'sports':
            self.w, self.h = 45, 90
            self.max_speed = 18
            self.acceleration = 0.5
            self.handling = 0.08
            self.health = self.max_health = 150
            self.color = C['car_red']
        elif car_type == 'truck':
            self.w, self.h = 60, 120
            self.max_speed = 8
            self.acceleration = 0.2
            self.handling = 0.03
            self.health = self.max_health = 400
            self.color = C['car_black']
        elif car_type == 'police':
            self.w, self.h = 50, 100
            self.max_speed = 14
            self.acceleration = 0.4
            self.handling = 0.07
            self.health = self.max_health = 250
            self.color = C['cop']
        
        self.occupied = False
    
    @property
    def rect(self):
        return pygame.Rect(self.x - self.w//2, self.y - self.h//2, self.w, self.h)
    
    @property
    def center(self):
        return (self.x, self.y)


# ═══════════════════════════════════════════════════════════════════
# PROJECTILES AND EFFECTS
# ═══════════════════════════════════════════════════════════════════

class Bullet:
    def __init__(self, x, y, angle, owner='player', damage=25, speed=22, explosive=False, fire=False):
        self.x, self.y = x, y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.owner = owner
        self.damage = damage
        self.life = 60
        self.explosive = explosive
        self.fire = fire
    
    @property
    def center(self):
        return (self.x, self.y)


class Explosion:
    def __init__(self, x, y, radius=100, damage=100):
        self.x, self.y = x, y
        self.radius = radius
        self.damage = damage
        self.life = 30
        self.max_life = 30


class Fire:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.life = 180
        self.damage = 5
        self.damage_timer = 0


class Particle:
    def __init__(self, x, y, color, size=5, life=30, vx=0, vy=0):
        self.x, self.y = x, y
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.vx = vx + random.uniform(-2, 2)
        self.vy = vy + random.uniform(-2, 2)


# ═══════════════════════════════════════════════════════════════════
# MISSION CLASS
# ═══════════════════════════════════════════════════════════════════

class Mission:
    def __init__(self, template):
        self.type = template['type']
        self.count = random.randint(template['count'][0], template['count'][1])
        self.progress = 0
        self.reward = random.randint(template['reward'][0], template['reward'][1])
        self.heat = template['heat']
        self.active = False
        self.completed = False
        self.failed = False
        self.timer = 0
        self.target_pos = None
        self.car_type = random.choice(['sedan', 'sports', 'truck'])
        self.gang = random.choice(['red', 'blue', 'green'])
        
        # Generate description
        desc = template['desc']
        desc = desc.replace('{count}', str(self.count))
        desc = desc.replace('{gang}', self.gang.upper())
        desc = desc.replace('{car_type}', self.car_type.upper())
        self.desc = desc


# ═══════════════════════════════════════════════════════════════════
# MAIN GAME CLASS
# ═══════════════════════════════════════════════════════════════════

class Game:
    def __init__(self):
        self.player = Player()
        self.cops = []
        self.gang_members = []
        self.civilians = []
        self.hoes = []
        self.vehicles = []
        self.bullets = []
        self.explosions = []
        self.fires = []
        self.particles = []
        self.blood = []
        self.buildings = []
        self.crack_dens = []
        self.strip_clubs = []
        self.gunstores = []
        self.hospitals = []
        self.casinos = []
        self.safehouses = []
        self.drug_dealers = []
        self.garages = []
        self.roads_h = []
        self.roads_v = []
        self.camera = [0, 0]
        
        # Time system
        self.game_time = 12.0  # Hours (0-24)
        self.time_speed = 0.0005  # How fast time passes
        
        # Mission system
        self.missions = []
        self.active_mission = None
        self.mission_cooldown = 0
        
        # Drug prices (fluctuate)
        self.drug_prices = {}
        self.update_drug_prices()
        
        # UI state
        self.show_map = False
        self.show_missions = False
        self.show_skills = False
        self.show_shop_menu = 0  # 0=none, 1=weapons, 2=ammo, 3=items
        self.selected_skill = 0
        self.notification_queue = []
        self.notification_timer = 0
        
        self.generate_world()
        self.spawn_npcs()
        self.spawn_vehicles()
        
        # Spawn starting hoes near player
        for i in range(self.player.hoes):
            self.hoes.append(Hoe(self.player.x + random.randint(-100, 100), 
                                 self.player.y + random.randint(-100, 100)))
        
        # Generate initial missions
        self.generate_missions()
    
    def generate_world(self):
        random.seed(42)
        
        # Create road grid
        for i in range(5, MAP_W - 5, 15):
            self.roads_v.append(i)
        for i in range(5, MAP_H - 5, 15):
            self.roads_h.append(i)
        
        # Generate buildings
        for x in range(MAP_W):
            for y in range(MAP_H):
                # Skip road tiles
                is_road = False
                for rv in self.roads_v:
                    if abs(x - rv) <= 1:
                        is_road = True
                        break
                for rh in self.roads_h:
                    if abs(y - rh) <= 1:
                        is_road = True
                        break
                
                if is_road:
                    continue
                
                if random.random() < 0.05:
                    t = random.randint(1, 10)
                    rect = pygame.Rect(x*TILE, y*TILE, TILE, TILE)
                    self.buildings.append(rect)
                    center = (x*TILE + TILE//2, y*TILE + TILE//2)
                    
                    if t == 2:
                        self.crack_dens.append((rect, center))
                    elif t == 3:
                        self.strip_clubs.append((rect, center))
                    elif t == 4:
                        self.gunstores.append((rect, center))
                    elif t == 5:
                        self.hospitals.append((rect, center))
                    elif t == 6:
                        self.casinos.append((rect, center))
                    elif t == 7:
                        self.drug_dealers.append((rect, center, random.choice(['red', 'blue', 'green'])))
                    elif t == 8:
                        self.safehouses.append((rect, center))
                    elif t == 9:
                        self.garages.append((rect, center))
        
        random.seed()
    
    def spawn_npcs(self):
        # Spawn cops
        for _ in range(12):
            self.spawn_cop('cop')
        
        # Spawn gang members
        for gang in ['red', 'blue', 'green']:
            for _ in range(8):
                self.spawn_gang_member(gang)
        
        # Spawn civilians
        for _ in range(40):
            for _ in range(50):
                x = random.randint(100, MAP_W*TILE - 100)
                y = random.randint(100, MAP_H*TILE - 100)
                if not self.collides(x, y, 35, 55):
                    self.civilians.append(Civilian(x, y))
                    break
    
    def spawn_vehicles(self):
        for _ in range(30):
            for _ in range(50):
                x = random.randint(100, MAP_W*TILE - 100)
                y = random.randint(100, MAP_H*TILE - 100)
                car_type = random.choice(['sedan', 'sedan', 'sedan', 'sports', 'truck', 'police'])
                if not self.collides(x - 30, y - 50, 60, 100):
                    self.vehicles.append(Vehicle(x, y, car_type))
                    break
    
    def spawn_cop(self, cop_type='cop'):
        for _ in range(50):
            x = random.randint(100, MAP_W*TILE - 100)
            y = random.randint(100, MAP_H*TILE - 100)
            if not self.collides(x, y, 40, 60):
                self.cops.append(Cop(x, y, cop_type))
                return True
        return False
    
    def spawn_cop_near_player(self, cop_type='cop'):
        p = self.player
        for _ in range(50):
            angle = random.random() * 6.28
            dist = random.randint(700, 1000)
            x = p.x + math.cos(angle) * dist
            y = p.y + math.sin(angle) * dist
            x = max(100, min(MAP_W*TILE - 100, x))
            y = max(100, min(MAP_H*TILE - 100, y))
            if not self.collides(x, y, 40, 60):
                cop = Cop(x, y, cop_type)
                cop.alert = True
                self.cops.append(cop)
                return True
        return False
    
    def spawn_gang_member(self, gang):
        for _ in range(50):
            x = random.randint(100, MAP_W*TILE - 100)
            y = random.randint(100, MAP_H*TILE - 100)
            if not self.collides(x, y, 38, 58):
                self.gang_members.append(GangMember(x, y, gang))
                return True
        return False
    
    def collides(self, x, y, w, h):
        rect = pygame.Rect(x, y, w, h)
        for b in self.buildings:
            if rect.colliderect(b):
                return True
        return False
    
    def spawn_blood(self, x, y, n=15):
        for _ in range(n):
            self.blood.append({
                'x': x + random.randint(-25, 25),
                'y': y + random.randint(-25, 25),
                'size': random.randint(4, 12),
                'life': 300
            })
    
    def spawn_particles(self, x, y, color, count=10, size=5, life=20):
        for _ in range(count):
            self.particles.append(Particle(x, y, color, size, life,
                                           random.uniform(-5, 5), random.uniform(-5, 5)))
    
    def add_notification(self, text, color=C['white']):
        self.notification_queue.append({'text': text, 'color': color, 'timer': 180})
    
    def update_drug_prices(self):
        for name, data in DRUGS.items():
            variance = data['variance']
            self.drug_prices[name] = int(data['base_price'] * random.uniform(1 - variance, 1 + variance))
    
    def generate_missions(self):
        self.missions = []
        for _ in range(3):
            template = random.choice(MISSION_TEMPLATES)
            self.missions.append(Mission(template))
    
    def shoot(self, angle):
        p = self.player
        if p.shoot_cooldown > 0 or p.inside:
            return
        
        weapon_data = p.get_weapon_data()
        weapon_name = p.weapon
        
        # Melee weapons
        if weapon_name in MELEE_WEAPONS:
            self.melee_attack()
            p.shoot_cooldown = weapon_data['cooldown']
            return
        
        # Check ammo
        if p.ammo.get(weapon_name, 0) <= 0:
            return
        
        # Apply skill bonuses
        spread = weapon_data['spread'] * (1 - p.skills['accuracy'] * 0.1)
        cooldown = int(weapon_data['cooldown'] * (1 - p.skills['reload'] * 0.1))
        damage = weapon_data['damage']
        if p.damage_boost > 0:
            damage = int(damage * 1.5)
        
        for _ in range(weapon_data['shots']):
            a = angle + random.uniform(-spread, spread)
            bullet = Bullet(
                p.x + p.w//2, p.y + p.h//2, a, 'player',
                damage, weapon_data['bullet_speed'],
                weapon_data.get('explosive', False),
                weapon_data.get('fire', False)
            )
            self.bullets.append(bullet)
        
        p.ammo[weapon_name] -= weapon_data['ammo_per_shot']
        p.shoot_cooldown = cooldown
        p.wanted = min(5, p.wanted + 0.15)
        p.screen_shake = 5
        
        # Muzzle flash particles
        self.spawn_particles(p.x + p.w//2, p.y + p.h//2, C['yellow'], 5, 4, 8)
    
    def melee_attack(self):
        p = self.player
        if p.inside:
            return
        
        weapon_data = p.get_weapon_data()
        damage = weapon_data['damage']
        range_val = weapon_data['range']
        
        hit_something = False
        
        # Hit cops
        for cop in self.cops[:]:
            dist = math.hypot(cop.x - p.x, cop.y - p.y)
            if dist < range_val:
                cop.health -= damage
                self.spawn_blood(cop.center[0], cop.center[1], 12)
                self.spawn_particles(cop.center[0], cop.center[1], C['blood'], 8)
                cop.alert = True
                hit_something = True
                if cop.health <= 0:
                    self.cops.remove(cop)
                    self.spawn_blood(cop.center[0], cop.center[1], 30)
                    p.wanted = min(5, p.wanted + 1)
                    p.kills['cops'] += 1
                    p.add_xp(50)
                    self.check_mission_progress('kill_cops')
        
        # Hit gang members
        for gang in self.gang_members[:]:
            dist = math.hypot(gang.x - p.x, gang.y - p.y)
            if dist < range_val:
                gang.health -= damage
                self.spawn_blood(gang.center[0], gang.center[1], 12)
                gang.hostile_to_player = True
                hit_something = True
                if gang.health <= 0:
                    self.gang_members.remove(gang)
                    self.spawn_blood(gang.center[0], gang.center[1], 25)
                    p.wanted = min(5, p.wanted + 0.3)
                    p.kills['gang'] += 1
                    p.add_xp(30)
                    p.cash += random.randint(20, 80)
                    self.check_mission_progress('kill_gang', gang.gang)
        
        # Hit civilians
        for civ in self.civilians[:]:
            dist = math.hypot(civ.x - p.x, civ.y - p.y)
            if dist < range_val:
                self.civilians.remove(civ)
                self.spawn_blood(civ.center[0], civ.center[1], 25)
                p.wanted = min(5, p.wanted + 0.5)
                cash = civ.cash + p.skills['intimidation'] * 10
                p.cash += cash
                p.kills['civilians'] += 1
                p.add_xp(10)
                hit_something = True
        
        if hit_something:
            p.wanted = min(5, p.wanted + 0.2)
    
    def enter_vehicle(self):
        p = self.player
        if p.in_vehicle:
            return
        
        for v in self.vehicles:
            if v.occupied:
                continue
            dist = math.hypot(p.center[0] - v.x, p.center[1] - v.y)
            if dist < 80:
                p.in_vehicle = True
                p.vehicle = v
                v.occupied = True
                if v.car_type == 'police':
                    p.wanted = min(5, p.wanted + 1)
                return
    
    def exit_vehicle(self):
        p = self.player
        if not p.in_vehicle:
            return
        
        v = p.vehicle
        p.x = v.x - p.w//2
        p.y = v.y - p.h//2
        p.in_vehicle = False
        v.occupied = False
        v.speed = 0
        p.vehicle = None
    
    def enter_building(self):
        p = self.player
        if p.inside or p.in_vehicle:
            return
        
        px, py = p.center
        
        for rect, center in self.crack_dens:
            if math.hypot(px - center[0], py - center[1]) < 80:
                p.inside = True
                p.building_type = 'crack'
                p.entry_pos = (p.x, p.y)
                p.cooking = False
                return
        
        for rect, center in self.strip_clubs:
            if math.hypot(px - center[0], py - center[1]) < 80:
                p.inside = True
                p.building_type = 'strip'
                p.entry_pos = (p.x, p.y)
                p.mash_count = 0
                p.mash_target = random.randint(15, 30)
                return
        
        for rect, center in self.gunstores:
            if math.hypot(px - center[0], py - center[1]) < 80:
                p.inside = True
                p.building_type = 'gun'
                p.building_data = {'menu': 0, 'selected': 0}
                p.entry_pos = (p.x, p.y)
                return
        
        for rect, center in self.hospitals:
            if math.hypot(px - center[0], py - center[1]) < 80:
                p.inside = True
                p.building_type = 'hospital'
                p.entry_pos = (p.x, p.y)
                return
        
        for rect, center in self.casinos:
            if math.hypot(px - center[0], py - center[1]) < 80:
                p.inside = True
                p.building_type = 'casino'
                p.bet_amount = min(100, p.cash)
                p.gambling_result = None
                p.entry_pos = (p.x, p.y)
                return
        
        for rect, center, gang in self.drug_dealers:
            if math.hypot(px - center[0], py - center[1]) < 80:
                p.inside = True
                p.building_type = 'dealer'
                p.building_data = {'gang': gang, 'selected': 0, 'mode': 'buy'}
                p.entry_pos = (p.x, p.y)
                return
        
        for rect, center in self.safehouses:
            if math.hypot(px - center[0], py - center[1]) < 80:
                p.inside = True
                p.building_type = 'safehouse'
                p.entry_pos = (p.x, p.y)
                return
    
    def exit_building(self):
        p = self.player
        if not p.inside:
            return
        p.inside = False
        p.building_type = None
        p.building_data = None
        p.cooking = False
        p.x, p.y = p.entry_pos
    
    def interact(self):
        p = self.player
        if not p.inside:
            return
        
        if p.building_type == 'crack':
            if not p.cooking:
                p.cooking = True
                p.cook_stage = 0
                p.cook_bar = 0.0
                p.cook_target = random.uniform(0.3, 0.7)
                p.cook_zone = 0.18
                p.cook_speed = 0.010
            else:
                if abs(p.cook_bar - p.cook_target) < p.cook_zone / 2:
                    p.cook_stage += 1
                    self.spawn_particles(SCREEN_W//2, SCREEN_H//2, C['neon'], 20)
                    if p.cook_stage >= 3:
                        reward = 300 + random.randint(0, 100)
                        p.cash += reward
                        p.add_xp(40)
                        self.add_notification(f"+${reward} from cooking!", C['green'])
                        p.cooking = False
                        self.exit_building()
                    else:
                        p.cook_bar = 0.0
                        p.cook_target = random.uniform(0.2, 0.8)
                        p.cook_zone = max(0.08, p.cook_zone - 0.03)
                        p.cook_speed += 0.005
                else:
                    p.cook_stage = max(0, p.cook_stage - 1)
                    p.cook_bar = 0.0
                    p.cook_zone = 0.18
                    p.cook_speed = 0.010
                    p.cook_target = random.uniform(0.3, 0.7)
                    self.add_notification("Failed! Try again...", C['red'])
        
        elif p.building_type == 'strip':
            p.mash_count += 1
            if p.mash_count >= p.mash_target:
                hoe = Hoe(p.entry_pos[0] + random.randint(-50, 50),
                         p.entry_pos[1] + random.randint(-50, 50))
                self.hoes.append(hoe)
                p.cash += 50
                p.add_xp(25)
                self.add_notification("New worker recruited!", C['pink'])
                p.mash_count = 0
                p.mash_target = random.randint(15, 30)
        
        elif p.building_type == 'hospital':
            cost = (p.max_health - p.health) * 2
            if p.cash >= cost:
                p.cash -= cost
                p.health = p.max_health
                p.armor = min(p.armor + 50, p.max_armor)
                self.add_notification(f"Healed! -${cost}", C['green'])
                self.exit_building()
        
        elif p.building_type == 'safehouse':
            # Save game and restore wanted level
            p.wanted = max(0, p.wanted - 2)
            p.health = min(p.health + 30, p.max_health)
            self.add_notification("Rested. Wanted level reduced.", C['neon'])
            self.exit_building()
    
    def check_mission_progress(self, mission_type, extra=None):
        if not self.active_mission:
            return
        
        m = self.active_mission
        if m.type == mission_type:
            if mission_type == 'kill_gang' and extra != m.gang:
                return
            m.progress += 1
            if m.progress >= m.count:
                self.complete_mission()
    
    def start_mission(self, mission):
        self.active_mission = mission
        mission.active = True
        
        if mission.type in ['delivery', 'race']:
            mission.target_pos = (
                random.randint(200, MAP_W*TILE - 200),
                random.randint(200, MAP_H*TILE - 200)
            )
        
        if mission.type == 'survive':
            self.player.wanted = 5
        
        self.add_notification(f"Mission started: {mission.desc}", C['gold'])
    
    def complete_mission(self):
        m = self.active_mission
        self.player.cash += m.reward
        self.player.add_xp(100)
        self.add_notification(f"Mission complete! +${m.reward}", C['gold'])
        m.completed = True
        self.active_mission = None
        self.mission_cooldown = 300
        self.generate_missions()
    
    def fail_mission(self, reason=""):
        if self.active_mission:
            self.add_notification(f"Mission failed! {reason}", C['red'])
            self.active_mission.failed = True
            self.active_mission = None
            self.mission_cooldown = 180
    
    def update(self, dt):
        p = self.player
        p.time_played += dt
        
        # Update time
        self.game_time += self.time_speed * 60
        if self.game_time >= 24:
            self.game_time -= 24
            self.update_drug_prices()
        
        # Update notifications
        for notif in self.notification_queue[:]:
            notif['timer'] -= 1
            if notif['timer'] <= 0:
                self.notification_queue.remove(notif)
        
        # Mission cooldown
        if self.mission_cooldown > 0:
            self.mission_cooldown -= 1
        
        # Update active mission
        if self.active_mission:
            m = self.active_mission
            if m.type == 'survive':
                if p.wanted >= 5:
                    m.timer += 1
                    if m.timer >= m.count * 60:
                        self.complete_mission()
            elif m.type == 'race':
                m.timer += 1
                if m.timer >= m.count * 60:
                    self.fail_mission("Time's up!")
                elif m.target_pos:
                    dist = math.hypot(p.x - m.target_pos[0], p.y - m.target_pos[1])
                    if dist < 100:
                        self.complete_mission()
        
        if not p.alive:
            p.respawn_timer -= 1
            if p.respawn_timer <= 0:
                p.alive = True
                p.health = p.max_health
                p.x, p.y = 800, 800
                p.wanted = 0
                p.inside = False
                p.in_vehicle = False
                if p.vehicle:
                    p.vehicle.occupied = False
                    p.vehicle = None
                p.cash = max(0, p.cash - 500)
                self.fail_mission("You died!")
            return
        
        # Timers and effects
        p.shoot_cooldown = max(0, p.shoot_cooldown - 1)
        p.wanted = max(0, p.wanted - 0.001 * (1 + p.skills['stealth'] * 0.1))
        p.screen_shake = max(0, p.screen_shake - 0.5)
        p.damage_flash = max(0, p.damage_flash - 1)
        p.speed_boost = max(0, p.speed_boost - 1)
        p.damage_boost = max(0, p.damage_boost - 1)
        
        # Cooking bar
        if p.cooking:
            p.cook_bar += p.cook_speed
            if p.cook_bar > 1.0:
                p.cook_bar = 0.0
        
        # Gambling timer
        if p.gambling_timer > 0:
            p.gambling_timer -= 1
        
        # Hoe income
        base_income = 15 + p.skills['income'] * 5
        for hoe in self.hoes:
            hoe.income_timer += 1
            if hoe.income_timer >= 300:
                income = base_income * hoe.level
                p.cash += income
                p.total_earnings += income
                hoe.income_timer = 0
        
        # Update hoes - follow player
        for hoe in self.hoes:
            if p.in_vehicle:
                continue
            dx = p.x - hoe.x
            dy = p.y - hoe.y
            dist = math.hypot(dx, dy)
            if dist > 100:
                hoe.x += dx / dist * 4
                hoe.y += dy / dist * 4
        
        if p.inside:
            return
        
        # Vehicle controls
        if p.in_vehicle and p.vehicle:
            v = p.vehicle
            keys = pygame.key.get_pressed()
            
            # Acceleration
            accel = (keys[pygame.K_w] or keys[pygame.K_UP]) - (keys[pygame.K_s] or keys[pygame.K_DOWN])
            max_spd = v.max_speed * (1 + p.skills['driving'] * 0.1)
            v.speed += accel * v.acceleration
            v.speed = max(-max_spd * 0.5, min(max_spd, v.speed))
            v.speed *= 0.98  # Friction
            
            # Steering
            turn = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            if abs(v.speed) > 0.5:
                v.angle += turn * v.handling * (1 if v.speed > 0 else -1)
            
            # Move vehicle
            nx = v.x + math.sin(v.angle) * v.speed
            ny = v.y - math.cos(v.angle) * v.speed
            
            # Collision
            if not self.collides(nx - v.w//2, ny - v.h//2, v.w, v.h):
                v.x, v.y = nx, ny
            else:
                v.speed *= -0.3
                v.health -= abs(v.speed) * 2
            
            # World bounds
            v.x = max(v.w, min(MAP_W*TILE - v.w, v.x))
            v.y = max(v.h, min(MAP_H*TILE - v.h, v.y))
            
            p.x = v.x - p.w//2
            p.y = v.y - p.h//2
            
            # Hit NPCs with vehicle
            if abs(v.speed) > 5:
                v_rect = pygame.Rect(v.x - v.w//2, v.y - v.h//2, v.w, v.h)
                
                for cop in self.cops[:]:
                    if v_rect.colliderect(cop.rect):
                        cop.health -= abs(v.speed) * 5
                        self.spawn_blood(cop.center[0], cop.center[1], 20)
                        p.wanted = min(5, p.wanted + 0.5)
                        if cop.health <= 0:
                            self.cops.remove(cop)
                            p.wanted = min(5, p.wanted + 1)
                            p.kills['cops'] += 1
                            p.add_xp(50)
                
                for civ in self.civilians[:]:
                    if v_rect.colliderect(civ.rect):
                        self.civilians.remove(civ)
                        self.spawn_blood(civ.center[0], civ.center[1], 25)
                        p.wanted = min(5, p.wanted + 0.3)
                        p.kills['civilians'] += 1
            
            # Vehicle damage check
            if v.health <= 0:
                self.explosions.append(Explosion(v.x, v.y, 150, 100))
                p.take_damage(50)
                self.exit_vehicle()
                self.vehicles.remove(v)
        
        # Update cops
        for cop in self.cops:
            dist = math.hypot(p.x - cop.x, p.y - cop.y)
            
            # Alert conditions
            wanted_threshold = 1 if cop.cop_type == 'cop' else (3 if cop.cop_type == 'swat' else 4)
            if p.wanted >= wanted_threshold or dist < 250:
                cop.alert = True
            
            if cop.alert and dist < 700:
                dx = p.x - cop.x
                dy = p.y - cop.y
                d = dist + 0.1
                
                nx = cop.x + dx/d * cop.speed
                ny = cop.y + dy/d * cop.speed
                
                if not self.collides(nx, cop.y, cop.w, cop.h):
                    cop.x = nx
                if not self.collides(cop.x, ny, cop.w, cop.h):
                    cop.y = ny
                
                # Shoot at player
                cop.shoot_timer += 1
                if cop.shoot_timer > cop.shoot_rate and dist < 450:
                    a = math.atan2(dy, dx) + random.uniform(-cop.accuracy, cop.accuracy)
                    self.bullets.append(Bullet(cop.x + cop.w//2, cop.y + cop.h//2, a, 'cop', cop.damage))
                    cop.shoot_timer = 0
            else:
                # Patrol
                cop.patrol_timer -= 1
                if cop.patrol_timer <= 0:
                    cop.angle = random.random() * 6.28
                    cop.patrol_timer = random.randint(60, 180)
                
                nx = cop.x + math.cos(cop.angle) * 1.2
                ny = cop.y + math.sin(cop.angle) * 1.2
                if not self.collides(nx, ny, cop.w, cop.h):
                    cop.x, cop.y = nx, ny
        
        # Update gang members
        for gang in self.gang_members:
            dist = math.hypot(p.x - gang.x, p.y - gang.y)
            
            if gang.hostile_to_player and dist < 500:
                dx = p.x - gang.x
                dy = p.y - gang.y
                d = dist + 0.1
                
                nx = gang.x + dx/d * gang.speed
                ny = gang.y + dy/d * gang.speed
                
                if not self.collides(nx, gang.y, gang.w, gang.h):
                    gang.x = nx
                if not self.collides(gang.x, ny, gang.w, gang.h):
                    gang.y = ny
                
                gang.shoot_timer += 1
                if gang.shoot_timer > 50 and dist < 350:
                    a = math.atan2(dy, dx) + random.uniform(-0.15, 0.15)
                    self.bullets.append(Bullet(gang.x + gang.w//2, gang.y + gang.h//2, a, 'gang', gang.damage))
                    gang.shoot_timer = 0
            else:
                # Wander
                gang.angle += random.uniform(-0.1, 0.1)
                nx = gang.x + math.cos(gang.angle) * 0.8
                ny = gang.y + math.sin(gang.angle) * 0.8
                if not self.collides(nx, ny, gang.w, gang.h):
                    gang.x, gang.y = nx, ny
        
        # Update civilians
        for civ in self.civilians:
            dist = math.hypot(p.x - civ.x, p.y - civ.y)
            
            if p.wanted >= 1 and dist < 300:
                civ.scared = True
                civ.scared_timer = 180
            
            if civ.scared and civ.scared_timer > 0:
                civ.scared_timer -= 1
                dx = civ.x - p.x
                dy = civ.y - p.y
                d = dist + 0.1
                nx = civ.x + dx/d * 4
                ny = civ.y + dy/d * 4
                if not self.collides(nx, ny, civ.w, civ.h):
                    civ.x, civ.y = nx, ny
            else:
                civ.scared = False
                civ.move_timer -= 1
                if civ.move_timer <= 0:
                    civ.angle = random.random() * 6.28
                    civ.move_timer = random.randint(60, 180)
                
                nx = civ.x + math.cos(civ.angle) * 0.8
                ny = civ.y + math.sin(civ.angle) * 0.8
                if not self.collides(nx, ny, civ.w, civ.h):
                    civ.x, civ.y = nx, ny
        
        # Update bullets
        for b in self.bullets[:]:
            b.x += b.vx
            b.y += b.vy
            b.life -= 1
            
            if b.life <= 0 or self.collides(b.x - 4, b.y - 4, 8, 8):
                if b.explosive:
                    self.explosions.append(Explosion(b.x, b.y, 120, b.damage))
                elif b.fire:
                    for _ in range(5):
                        self.fires.append(Fire(b.x + random.randint(-30, 30), b.y + random.randint(-30, 30)))
                self.bullets.remove(b)
                continue
            
            # Hit player
            if b.owner in ['cop', 'gang']:
                if not p.in_vehicle:
                    if abs(b.x - p.center[0]) < 25 and abs(b.y - p.center[1]) < 35:
                        if p.take_damage(b.damage):
                            self.spawn_blood(p.center[0], p.center[1], 50)
                        else:
                            self.spawn_blood(b.x, b.y, 10)
                        self.bullets.remove(b)
                        continue
            
            # Player bullets hit things
            if b.owner == 'player':
                # Hit cops
                for cop in self.cops[:]:
                    if abs(b.x - cop.center[0]) < 25 and abs(b.y - cop.center[1]) < 35:
                        cop.health -= b.damage
                        cop.alert = True
                        self.spawn_blood(b.x, b.y, 12)
                        if b in self.bullets:
                            self.bullets.remove(b)
                        if cop.health <= 0:
                            self.cops.remove(cop)
                            self.spawn_blood(cop.center[0], cop.center[1], 35)
                            p.wanted = min(5, p.wanted + 1)
                            p.kills['cops'] += 1
                            p.add_xp(50)
                            p.cash += random.randint(20, 60)
                            self.check_mission_progress('kill_cops')
                        break
                
                # Hit gang members
                for gang in self.gang_members[:]:
                    if abs(b.x - gang.center[0]) < 22 and abs(b.y - gang.center[1]) < 32:
                        gang.health -= b.damage
                        gang.hostile_to_player = True
                        self.spawn_blood(b.x, b.y, 12)
                        if b in self.bullets:
                            self.bullets.remove(b)
                        if gang.health <= 0:
                            self.gang_members.remove(gang)
                            self.spawn_blood(gang.center[0], gang.center[1], 30)
                            p.wanted = min(5, p.wanted + 0.3)
                            p.kills['gang'] += 1
                            p.add_xp(30)
                            p.cash += random.randint(30, 100)
                            self.check_mission_progress('kill_gang', gang.gang)
                        break
                
                # Hit civilians
                for civ in self.civilians[:]:
                    if abs(b.x - civ.center[0]) < 20 and abs(b.y - civ.center[1]) < 30:
                        self.civilians.remove(civ)
                        self.spawn_blood(b.x, b.y, 20)
                        if b in self.bullets:
                            self.bullets.remove(b)
                        p.wanted = min(5, p.wanted + 0.5)
                        cash = civ.cash + p.skills['intimidation'] * 10
                        p.cash += cash
                        p.kills['civilians'] += 1
                        p.add_xp(10)
                        for c in self.civilians:
                            if math.hypot(c.x - civ.x, c.y - civ.y) < 200:
                                c.scared = True
                                c.scared_timer = 180
                        break
                
                # Hit vehicles
                for v in self.vehicles[:]:
                    if not v.occupied and v.rect.collidepoint(b.x, b.y):
                        v.health -= b.damage
                        if b in self.bullets:
                            self.bullets.remove(b)
                        if v.health <= 0:
                            self.explosions.append(Explosion(v.x, v.y, 120, 80))
                            self.vehicles.remove(v)
                        break
        
        # Update explosions
        for exp in self.explosions[:]:
            exp.life -= 1
            
            # Damage on first frame
            if exp.life == exp.max_life - 1:
                p.screen_shake = 15
                self.spawn_particles(exp.x, exp.y, C['yellow'], 30, 8, 40)
                self.spawn_particles(exp.x, exp.y, C['red'], 20, 6, 30)
                
                # Damage nearby
                for cop in self.cops[:]:
                    dist = math.hypot(cop.center[0] - exp.x, cop.center[1] - exp.y)
                    if dist < exp.radius:
                        dmg = int(exp.damage * (1 - dist / exp.radius))
                        cop.health -= dmg
                        if cop.health <= 0:
                            self.cops.remove(cop)
                            self.spawn_blood(cop.center[0], cop.center[1], 30)
                            p.kills['cops'] += 1
                
                for gang in self.gang_members[:]:
                    dist = math.hypot(gang.center[0] - exp.x, gang.center[1] - exp.y)
                    if dist < exp.radius:
                        dmg = int(exp.damage * (1 - dist / exp.radius))
                        gang.health -= dmg
                        if gang.health <= 0:
                            self.gang_members.remove(gang)
                            p.kills['gang'] += 1
                
                for civ in self.civilians[:]:
                    dist = math.hypot(civ.center[0] - exp.x, civ.center[1] - exp.y)
                    if dist < exp.radius:
                        self.civilians.remove(civ)
                        p.kills['civilians'] += 1
                
                if not p.in_vehicle:
                    dist = math.hypot(p.center[0] - exp.x, p.center[1] - exp.y)
                    if dist < exp.radius:
                        dmg = int(exp.damage * (1 - dist / exp.radius))
                        p.take_damage(dmg)
            
            if exp.life <= 0:
                self.explosions.remove(exp)
        
        # Update fires
        for fire in self.fires[:]:
            fire.life -= 1
            fire.damage_timer += 1
            
            if fire.damage_timer >= 30:
                fire.damage_timer = 0
                if not p.in_vehicle:
                    dist = math.hypot(p.center[0] - fire.x, p.center[1] - fire.y)
                    if dist < 40:
                        p.take_damage(fire.damage)
                
                for cop in self.cops[:]:
                    dist = math.hypot(cop.center[0] - fire.x, cop.center[1] - fire.y)
                    if dist < 40:
                        cop.health -= fire.damage
                        if cop.health <= 0:
                            self.cops.remove(cop)
                            p.kills['cops'] += 1
            
            if fire.life <= 0:
                self.fires.remove(fire)
        
        # Update particles
        for part in self.particles[:]:
            part.x += part.vx
            part.y += part.vy
            part.vy += 0.2  # Gravity
            part.life -= 1
            if part.life <= 0:
                self.particles.remove(part)
        
        # Decay blood
        for b in self.blood[:]:
            b['life'] -= 1
            if b['life'] <= 0:
                self.blood.remove(b)
        
        # Spawn cops based on wanted level
        target_cops = 5 + int(p.wanted * 3)
        if len(self.cops) < target_cops:
            if p.wanted >= 4:
                self.spawn_cop_near_player('fbi')
            elif p.wanted >= 3:
                self.spawn_cop_near_player('swat')
            else:
                self.spawn_cop_near_player('cop')
        
        # Respawn civilians
        if len(self.civilians) < 30:
            for _ in range(50):
                x = random.randint(100, MAP_W*TILE - 100)
                y = random.randint(100, MAP_H*TILE - 100)
                if not self.collides(x, y, 35, 55) and math.hypot(x - p.x, y - p.y) > 600:
                    self.civilians.append(Civilian(x, y))
                    break
        
        # Respawn gang members
        for gang_color in ['red', 'blue', 'green']:
            count = sum(1 for g in self.gang_members if g.gang == gang_color)
            if count < 6:
                self.spawn_gang_member(gang_color)
    
    def draw_world(self):
        p = self.player
        cam = self.camera
        
        # Apply screen shake
        shake_x = random.uniform(-p.screen_shake, p.screen_shake)
        shake_y = random.uniform(-p.screen_shake, p.screen_shake)
        cam = [cam[0] + shake_x, cam[1] + shake_y]
        
        # Day/night tint
        if self.game_time < 6 or self.game_time > 20:
            darkness = 0.4
        elif self.game_time < 8:
            darkness = 0.4 - (self.game_time - 6) * 0.2
        elif self.game_time > 18:
            darkness = (self.game_time - 18) * 0.2
        else:
            darkness = 0
        
        # Ground tiles
        for ty in range(max(0, int(cam[1]//TILE) - 1), min(MAP_H, int((cam[1]+SCREEN_H)//TILE) + 2)):
            for tx in range(max(0, int(cam[0]//TILE) - 1), min(MAP_W, int((cam[0]+SCREEN_W)//TILE) + 2)):
                # Check if road
                is_road = False
                for rv in self.roads_v:
                    if abs(tx - rv) <= 1:
                        is_road = True
                        break
                for rh in self.roads_h:
                    if abs(ty - rh) <= 1:
                        is_road = True
                        break
                
                if is_road:
                    col = C['road']
                    # Road markings
                    pygame.draw.rect(screen, col, (tx*TILE - cam[0], ty*TILE - cam[1], TILE, TILE))
                    if (tx + ty) % 4 == 0:
                        pygame.draw.rect(screen, C['road_line'], 
                                        (tx*TILE - cam[0] + TILE//2 - 2, ty*TILE - cam[1] + 5, 4, TILE - 10))
                else:
                    col = (22, 22, 32) if (tx + ty) % 2 == 0 else (28, 28, 38)
                    pygame.draw.rect(screen, col, (tx*TILE - cam[0], ty*TILE - cam[1], TILE, TILE))
        
        # Building type rects for quick lookup
        crack_rects = [r for r, c in self.crack_dens]
        strip_rects = [r for r, c in self.strip_clubs]
        gun_rects = [r for r, c in self.gunstores]
        hospital_rects = [r for r, c in self.hospitals]
        casino_rects = [r for r, c in self.casinos]
        dealer_rects = [r for r, c, g in self.drug_dealers]
        safehouse_rects = [r for r, c in self.safehouses]
        garage_rects = [r for r, c in self.garages]
        
        # Buildings
        for b in self.buildings:
            bx, by = b.x - cam[0], b.y - cam[1]
            if bx < -TILE or bx > SCREEN_W or by < -TILE or by > SCREEN_H:
                continue
            
            if b in crack_rects:
                pygame.draw.rect(screen, C['purple'], (bx, by, TILE, TILE))
                pygame.draw.rect(screen, C['purple_dark'], (bx, by, TILE, TILE), 3)
                screen.blit(F['tiny'].render("CRACK", True, C['neon']), (bx + 6, by + 24))
            elif b in strip_rects:
                pygame.draw.rect(screen, (150, 0, 100), (bx, by, TILE, TILE))
                pygame.draw.rect(screen, (100, 0, 70), (bx, by, TILE, TILE), 3)
                screen.blit(F['tiny'].render("XXX", True, C['pink']), (bx + 16, by + 24))
            elif b in gun_rects:
                pygame.draw.rect(screen, (180, 150, 50), (bx, by, TILE, TILE))
                pygame.draw.rect(screen, (120, 100, 30), (bx, by, TILE, TILE), 3)
                screen.blit(F['tiny'].render("GUN", True, (40, 30, 0)), (bx + 16, by + 24))
            elif b in hospital_rects:
                pygame.draw.rect(screen, C['hospital'], (bx, by, TILE, TILE))
                pygame.draw.rect(screen, C['red'], (bx + 20, by + 15, 24, 8))
                pygame.draw.rect(screen, C['red'], (bx + 28, by + 7, 8, 24))
            elif b in casino_rects:
                pygame.draw.rect(screen, C['casino'], (bx, by, TILE, TILE))
                pygame.draw.rect(screen, C['gold_dark'], (bx, by, TILE, TILE), 3)
                screen.blit(F['tiny'].render("$$$", True, C['white']), (bx + 14, by + 24))
            elif b in dealer_rects:
                idx = dealer_rects.index(b)
                gang = self.drug_dealers[idx][2]
                col = C[f'gang_{gang}']
                pygame.draw.rect(screen, col, (bx, by, TILE, TILE))
                screen.blit(F['tiny'].render("DEAL", True, C['white']), (bx + 12, by + 24))
            elif b in safehouse_rects:
                pygame.draw.rect(screen, C['green_dark'], (bx, by, TILE, TILE))
                screen.blit(F['tiny'].render("SAFE", True, C['white']), (bx + 12, by + 24))
            elif b in garage_rects:
                pygame.draw.rect(screen, (100, 100, 120), (bx, by, TILE, TILE))
                screen.blit(F['tiny'].render("GARAGE", True, C['white']), (bx + 4, by + 24))
            else:
                pygame.draw.rect(screen, C['gray'], (bx, by, TILE, TILE))
                pygame.draw.rect(screen, C['gray_light'], (bx, by, TILE, TILE), 2)
        
        # Blood
        for b in self.blood:
            bx, by = b['x'] - cam[0], b['y'] - cam[1]
            alpha = min(255, b['life'] * 2)
            size = b['size']
            pygame.draw.circle(screen, C['blood'], (int(bx), int(by)), size)
        
        # Fires
        for fire in self.fires:
            fx, fy = fire.x - cam[0], fire.y - cam[1]
            size = 10 + random.randint(-3, 3)
            col = random.choice([C['yellow'], C['red'], (255, 150, 0)])
            pygame.draw.circle(screen, col, (int(fx), int(fy)), size)
        
        # Vehicles
        for v in self.vehicles:
            vx, vy = v.x - cam[0], v.y - cam[1]
            if vx < -100 or vx > SCREEN_W + 100 or vy < -100 or vy > SCREEN_H + 100:
                continue
            
            # Create rotated rect
            surf = pygame.Surface((v.w, v.h), pygame.SRCALPHA)
            pygame.draw.rect(surf, v.color, (0, 0, v.w, v.h), border_radius=8)
            pygame.draw.rect(surf, (0, 0, 0), (0, 0, v.w, v.h), 2, border_radius=8)
            # Windshield
            pygame.draw.rect(surf, (100, 150, 200), (v.w//4, 5, v.w//2, v.h//4), border_radius=3)
            
            rotated = pygame.transform.rotate(surf, -math.degrees(v.angle))
            rect = rotated.get_rect(center=(vx, vy))
            screen.blit(rotated, rect)
            
            # Health bar if damaged
            if v.health < v.max_health:
                bar_w = v.w
                pygame.draw.rect(screen, (60, 0, 0), (vx - bar_w//2, vy - v.h//2 - 15, bar_w, 6))
                hw = int(bar_w * v.health / v.max_health)
                pygame.draw.rect(screen, C['red'], (vx - bar_w//2, vy - v.h//2 - 15, hw, 6))
        
        # Hoes
        for hoe in self.hoes:
            hx, hy = hoe.x - cam[0], hoe.y - cam[1]
            pygame.draw.ellipse(screen, (20, 20, 30), (hx + 3, hy + 45, 24, 8))
            pygame.draw.ellipse(screen, hoe.color, (hx, hy, hoe.w, hoe.h))
            pygame.draw.ellipse(screen, (0, 0, 0), (hx, hy, hoe.w, hoe.h), 2)
            if hoe.level > 1:
                screen.blit(F['micro'].render(f"Lv{hoe.level}", True, C['gold']), (hx, hy - 12))
        
        # Civilians
        for civ in self.civilians:
            cx, cy = civ.x - cam[0], civ.y - cam[1]
            if cx < -50 or cx > SCREEN_W + 50 or cy < -50 or cy > SCREEN_H + 50:
                continue
            pygame.draw.ellipse(screen, (20, 20, 30), (cx + 3, cy + 50, 28, 8))
            pygame.draw.rect(screen, civ.color, (cx, cy, civ.w, civ.h), border_radius=5)
            pygame.draw.rect(screen, (0, 0, 0), (cx, cy, civ.w, civ.h), 2, border_radius=5)
            pygame.draw.circle(screen, (255, 220, 180), (int(cx + civ.w//2), int(cy + 12)), 8)
            if civ.scared:
                screen.blit(F['tiny'].render("!", True, C['red']), (cx + civ.w//2 - 3, cy - 18))
        
        # Gang members
        for gang in self.gang_members:
            gx, gy = gang.x - cam[0], gang.y - cam[1]
            if gx < -50 or gx > SCREEN_W + 50 or gy < -50 or gy > SCREEN_H + 50:
                continue
            pygame.draw.ellipse(screen, (20, 20, 30), (gx + 3, gy + 53, 30, 8))
            pygame.draw.rect(screen, gang.color, (gx, gy, gang.w, gang.h), border_radius=5)
            pygame.draw.rect(screen, (0, 0, 0), (gx, gy, gang.w, gang.h), 2, border_radius=5)
            pygame.draw.circle(screen, (200, 180, 160), (int(gx + gang.w//2), int(gy + 12)), 8)
            # Health bar if damaged
            if gang.health < gang.max_health:
                pygame.draw.rect(screen, (60, 0, 0), (gx, gy - 10, 38, 6))
                pygame.draw.rect(screen, gang.color, (gx, gy - 10, 38 * gang.health // gang.max_health, 6))
            if gang.hostile_to_player:
                screen.blit(F['tiny'].render("!", True, C['red']), (gx + gang.w//2 - 3, gy - 20))
        
        # Cops
        for cop in self.cops:
            cx, cy = cop.x - cam[0], cop.y - cam[1]
            if cx < -50 or cx > SCREEN_W + 50 or cy < -50 or cy > SCREEN_H + 50:
                continue
            pygame.draw.ellipse(screen, (20, 20, 30), (cx + 3, cy + 55, 32, 8))
            pygame.draw.rect(screen, cop.color, (cx, cy, cop.w, cop.h), border_radius=5)
            pygame.draw.rect(screen, (0, 0, 0), (cx, cy, cop.w, cop.h), 2, border_radius=5)
            pygame.draw.circle(screen, (255, 220, 180), (int(cx + cop.w//2), int(cy + 12)), 9)
            
            # Type indicator
            if cop.cop_type == 'swat':
                pygame.draw.rect(screen, (50, 50, 50), (cx + 10, cy + 5, 20, 12))  # Helmet
            elif cop.cop_type == 'fbi':
                pygame.draw.rect(screen, C['gold'], (cx + 5, cy + 25, 30, 5))  # Badge
            
            # Health bar
            if cop.health < cop.max_health:
                pygame.draw.rect(screen, (60, 0, 0), (cx, cy - 10, 40, 6))
                pygame.draw.rect(screen, C['red'], (cx, cy - 10, 40 * cop.health // cop.max_health, 6))
            if cop.alert:
                screen.blit(F['tiny'].render("!", True, C['red']), (cx + cop.w//2 - 3, cy - 22))
        
        # Player (not in vehicle)
        if p.alive and not p.inside and not p.in_vehicle:
            px, py = p.x - cam[0], p.y - cam[1]
            
            # Damage flash
            if p.damage_flash > 0:
                flash = pygame.Surface((p.w + 10, p.h + 10), pygame.SRCALPHA)
                flash.fill((255, 0, 0, 100))
                screen.blit(flash, (px - 5, py - 5))
            
            pygame.draw.ellipse(screen, (20, 20, 30), (px + 3, py + 55, 32, 10))
            pygame.draw.rect(screen, C['purple'], (px, py, p.w, p.h), border_radius=6)
            pygame.draw.rect(screen, (0, 0, 0), (px, py, p.w, p.h), 3, border_radius=6)
            pygame.draw.circle(screen, (255, 230, 200), (int(px + p.w//2), int(py + 14)), 10)
            pygame.draw.rect(screen, C['gold'], (px - 2, py - 2, p.w + 4, p.h + 4), 2, border_radius=8)
        
        # Explosions
        for exp in self.explosions:
            ex, ey = exp.x - cam[0], exp.y - cam[1]
            progress = 1 - (exp.life / exp.max_life)
            radius = int(exp.radius * progress)
            alpha = int(255 * (exp.life / exp.max_life))
            
            # Outer ring
            pygame.draw.circle(screen, C['yellow'], (int(ex), int(ey)), radius, 5)
            pygame.draw.circle(screen, C['red'], (int(ex), int(ey)), int(radius * 0.7), 3)
        
        # Bullets
        for b in self.bullets:
            bx, by = b.x - cam[0], b.y - cam[1]
            if b.owner == 'player':
                col = C['yellow']
            elif b.owner == 'gang':
                col = C['pink']
            else:
                col = C['red']
            
            if b.explosive:
                pygame.draw.circle(screen, (150, 100, 50), (int(bx), int(by)), 8)
                pygame.draw.circle(screen, C['red'], (int(bx), int(by)), 5)
            elif b.fire:
                pygame.draw.circle(screen, C['red'], (int(bx), int(by)), 7)
                pygame.draw.circle(screen, C['yellow'], (int(bx), int(by)), 4)
            else:
                pygame.draw.circle(screen, col, (int(bx), int(by)), 5)
                pygame.draw.circle(screen, C['white'], (int(bx), int(by)), 3)
        
        # Particles
        for part in self.particles:
            px, py = part.x - cam[0], part.y - cam[1]
            alpha = part.life / part.max_life
            size = int(part.size * alpha)
            if size > 0:
                pygame.draw.circle(screen, part.color, (int(px), int(py)), size)
        
        # Mission marker
        if self.active_mission and self.active_mission.target_pos:
            mx, my = self.active_mission.target_pos
            mx -= cam[0]
            my -= cam[1]
            pygame.draw.circle(screen, C['gold'], (int(mx), int(my)), 30, 4)
            pygame.draw.circle(screen, C['gold'], (int(mx), int(my)), 20, 2)
        
        # Night overlay
        if darkness > 0:
            overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            overlay.fill((0, 0, 30, int(darkness * 150)))
            screen.blit(overlay, (0, 0))
    
    def draw_interior(self):
        p = self.player
        
        if p.building_type == 'crack':
            screen.fill((40, 0, 60))
            pygame.draw.rect(screen, C['table'], (SCREEN_W//2 - 100, SCREEN_H//2 - 40, 200, 100))
            pygame.draw.rect(screen, C['gold'], (SCREEN_W//2 - 100, SCREEN_H//2 - 40, 200, 100), 4)
            
            title = F['big'].render("CRACK DEN", True, C['purple'])
            screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 60))
            
            if not p.cooking:
                hint = F['main'].render("Press SPACE to cook", True, C['neon'])
                screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, SCREEN_H - 120))
            else:
                stage = F['main'].render(f"Stage {p.cook_stage + 1}/3", True, C['gold'])
                screen.blit(stage, (SCREEN_W//2 - stage.get_width()//2, 150))
                
                bar_rect = pygame.Rect(200, 420, 880, 50)
                pygame.draw.rect(screen, (50, 50, 70), bar_rect)
                
                zone_x = 200 + int((p.cook_target - p.cook_zone/2) * 880)
                zone_w = int(p.cook_zone * 880)
                pygame.draw.rect(screen, C['green'], (zone_x, 420, zone_w, 50))
                
                ind_x = 200 + int(p.cook_bar * 880)
                pygame.draw.rect(screen, C['neon'], (ind_x - 3, 415, 6, 60))
                pygame.draw.rect(screen, C['white'], bar_rect, 3)
                
                hint = F['main'].render("Press SPACE in the GREEN zone!", True, C['white'])
                screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, 520))
        
        elif p.building_type == 'strip':
            screen.fill((60, 0, 50))
            title = F['big'].render("STRIP CLUB", True, C['pink'])
            screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 60))
            
            bar_rect = pygame.Rect(300, 320, 680, 50)
            pygame.draw.rect(screen, (80, 40, 60), bar_rect)
            progress = min(1.0, p.mash_count / p.mash_target)
            pygame.draw.rect(screen, C['pink'], (300, 320, int(680 * progress), 50))
            pygame.draw.rect(screen, C['white'], bar_rect, 3)
            
            counter = F['big'].render(f"{p.mash_count}/{p.mash_target}", True, C['gold'])
            screen.blit(counter, (SCREEN_W//2 - counter.get_width()//2, 220))
            
            hint = F['main'].render("MASH SPACE to recruit!", True, C['white'])
            screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, 420))
            
            hoes_txt = F['main'].render(f"Your Workers: {len(self.hoes)}", True, C['neon'])
            screen.blit(hoes_txt, (SCREEN_W//2 - hoes_txt.get_width()//2, 500))
        
        elif p.building_type == 'gun':
            screen.fill((50, 40, 30))
            title = F['big'].render("GUN STORE", True, C['gold'])
            screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 40))
            
            # Calculate discount
            discount = 1 - p.skills['haggle'] * 0.05
            
            # Weapon categories
            weapons_for_sale = [
                ('knife', 'Knife'),
                ('bat', 'Baseball Bat'),
                ('pistol', 'Pistol'),
                ('revolver', 'Revolver'),
                ('uzi', 'Uzi'),
                ('shotgun', 'Shotgun'),
                ('ak47', 'AK-47'),
                ('sniper', 'Sniper Rifle'),
                ('rpg', 'RPG'),
                ('molotov', 'Molotov (x3)'),
            ]
            
            y = 130
            for i, (wep_id, wep_name) in enumerate(weapons_for_sale):
                base_price = WEAPONS[wep_id]['price']
                price = int(base_price * discount)
                owned = wep_id in p.weapons
                
                if owned:
                    col = C['green']
                    txt = F['small'].render(f"{wep_name} - OWNED", True, col)
                elif p.cash >= price:
                    col = C['gold']
                    txt = F['small'].render(f"{wep_name} - ${price}", True, col)
                else:
                    col = (100, 100, 100)
                    txt = F['small'].render(f"{wep_name} - ${price}", True, col)
                
                screen.blit(txt, (100, y))
                
                # Number key hint
                key_txt = F['tiny'].render(f"[{i+1 if i < 9 else 0}]", True, C['white'])
                screen.blit(key_txt, (60, y + 2))
                y += 30
            
            # Ammo section
            pygame.draw.line(screen, C['gold'], (50, y + 10), (SCREEN_W - 50, y + 10), 2)
            y += 30
            ammo_txt = F['main'].render("AMMO:", True, C['yellow'])
            screen.blit(ammo_txt, (100, y))
            y += 40
            
            ammo_types = ['pistol', 'shotgun', 'ak47', 'sniper', 'rpg', 'molotov']
            for wep in ammo_types:
                if wep in p.weapons:
                    price = int(20 * discount) if wep not in ['rpg', 'molotov'] else int(100 * discount)
                    col = C['neon'] if p.cash >= price else (100, 100, 100)
                    txt = F['tiny'].render(f"{wep.upper()} Ammo x10 - ${price}  [Current: {p.ammo.get(wep, 0)}]", True, col)
                    screen.blit(txt, (120, y))
                    y += 22
            
            hint = F['small'].render("Press number key to buy | A = Buy Ammo | ESC = Exit", True, C['white'])
            screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, SCREEN_H - 50))
            
            cash_txt = F['main'].render(f"Cash: ${p.cash}", True, C['gold'])
            screen.blit(cash_txt, (SCREEN_W - 200, 50))
        
        elif p.building_type == 'hospital':
            screen.fill((200, 200, 220))
            title = F['big'].render("HOSPITAL", True, C['red'])
            screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 80))
            
            cost = (p.max_health - p.health) * 2
            
            # Health display
            hp_txt = F['main'].render(f"Current Health: {p.health}/{p.max_health}", True, C['green'] if p.health > 30 else C['red'])
            screen.blit(hp_txt, (SCREEN_W//2 - hp_txt.get_width()//2, 250))
            
            armor_txt = F['main'].render(f"Armor: {p.armor}/{p.max_armor}", True, C['neon'])
            screen.blit(armor_txt, (SCREEN_W//2 - armor_txt.get_width()//2, 300))
            
            if p.health < p.max_health:
                cost_txt = F['main'].render(f"Heal Cost: ${cost}", True, C['gold'] if p.cash >= cost else C['red'])
                screen.blit(cost_txt, (SCREEN_W//2 - cost_txt.get_width()//2, 400))
                
                hint = F['main'].render("Press SPACE to heal", True, C['white'])
                screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, 500))
            else:
                healed = F['main'].render("You're at full health!", True, C['green'])
                screen.blit(healed, (SCREEN_W//2 - healed.get_width()//2, 400))
        
        elif p.building_type == 'casino':
            screen.fill((30, 60, 30))
            title = F['big'].render("CASINO", True, C['gold'])
            screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 60))
            
            cash_txt = F['main'].render(f"Cash: ${p.cash}", True, C['gold'])
            screen.blit(cash_txt, (SCREEN_W//2 - cash_txt.get_width()//2, 150))
            
            bet_txt = F['main'].render(f"Bet: ${p.bet_amount}", True, C['yellow'])
            screen.blit(bet_txt, (SCREEN_W//2 - bet_txt.get_width()//2, 220))
            
            hint1 = F['small'].render("UP/DOWN = Adjust Bet | SPACE = Gamble", True, C['white'])
            screen.blit(hint1, (SCREEN_W//2 - hint1.get_width()//2, 350))
            
            if p.gambling_result:
                if p.gambling_result == 'win':
                    result = F['big'].render("YOU WIN!", True, C['green'])
                else:
                    result = F['big'].render("YOU LOSE!", True, C['red'])
                screen.blit(result, (SCREEN_W//2 - result.get_width()//2, 450))
            
            # Odds display
            odds = F['small'].render("Odds: 45% Win (2x payout)", True, C['neon'])
            screen.blit(odds, (SCREEN_W//2 - odds.get_width()//2, 300))
        
        elif p.building_type == 'dealer':
            gang = p.building_data['gang']
            screen.fill(C[f'gang_{gang}'])
            
            title = F['big'].render(f"{gang.upper()} GANG DEALER", True, C['white'])
            screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 40))
            
            mode = p.building_data.get('mode', 'buy')
            mode_txt = F['main'].render(f"Mode: {mode.upper()}", True, C['gold'])
            screen.blit(mode_txt, (100, 100))
            
            cash_txt = F['main'].render(f"Cash: ${p.cash}", True, C['gold'])
            screen.blit(cash_txt, (SCREEN_W - 250, 100))
            
            y = 160
            for i, (drug_name, drug_data) in enumerate(DRUGS.items()):
                price = self.drug_prices[drug_name]
                owned = p.drugs[drug_name]
                
                if mode == 'buy':
                    col = C['green'] if p.cash >= price else (100, 100, 100)
                    txt = F['small'].render(f"[{i+1}] {drug_name.upper()}: ${price} (You have: {owned})", True, col)
                else:
                    col = C['green'] if owned > 0 else (100, 100, 100)
                    txt = F['small'].render(f"[{i+1}] {drug_name.upper()}: ${price} (You have: {owned})", True, col)
                
                screen.blit(txt, (100, y))
                y += 35
            
            hint = F['small'].render("Number = Buy/Sell | TAB = Toggle Buy/Sell | ESC = Exit", True, C['white'])
            screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, SCREEN_H - 50))
            
            # Heat warning
            heat_txt = F['tiny'].render("Warning: Dealing drugs increases wanted level!", True, C['red'])
            screen.blit(heat_txt, (SCREEN_W//2 - heat_txt.get_width()//2, SCREEN_H - 90))
        
        elif p.building_type == 'safehouse':
            screen.fill((40, 60, 40))
            title = F['big'].render("SAFEHOUSE", True, C['green'])
            screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 80))
            
            info = [
                f"Level: {p.level} (XP: {p.xp}/{p.xp_to_level})",
                f"Skill Points: {p.skill_points}",
                f"Total Earnings: ${p.total_earnings}",
                f"Cops Killed: {p.kills['cops']}",
                f"Gang Killed: {p.kills['gang']}",
                f"Civilians Killed: {p.kills['civilians']}",
            ]
            
            y = 200
            for line in info:
                txt = F['main'].render(line, True, C['white'])
                screen.blit(txt, (SCREEN_W//2 - txt.get_width()//2, y))
                y += 45
            
            hint = F['main'].render("Press SPACE to rest (heals + reduces wanted)", True, C['neon'])
            screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, 520))
        
        # Exit hint for all interiors
        exit_txt = F['small'].render("ESC = Exit", True, (150, 150, 150))
        screen.blit(exit_txt, (20, SCREEN_H - 40))
    
    def draw_hud(self):
        p = self.player
        
        # Top bar background
        hud = pygame.Surface((SCREEN_W, 70), pygame.SRCALPHA)
        hud.fill((0, 0, 0, 200))
        screen.blit(hud, (0, 0))
        
        # Player name & level
        screen.blit(F['main'].render(f"RICO Lv.{p.level}", True, C['purple']), (15, 5))
        
        # XP bar
        xp_bar_w = 100
        pygame.draw.rect(screen, (40, 40, 50), (15, 38, xp_bar_w, 8))
        xp_fill = int(xp_bar_w * p.xp / p.xp_to_level)
        pygame.draw.rect(screen, C['purple'], (15, 38, xp_fill, 8))
        pygame.draw.rect(screen, C['white'], (15, 38, xp_bar_w, 8), 1)
        
        # Cash
        screen.blit(F['main'].render(f"${p.cash}", True, C['gold']), (15, 48))
        
        # Weapon & Ammo
        weapon_name = p.weapon.upper()
        if p.weapon in MELEE_WEAPONS:
            ammo_str = "∞"
        else:
            ammo_str = str(p.ammo.get(p.weapon, 0))
        
        wep_txt = F['small'].render(f"{weapon_name} [{ammo_str}]", True, C['yellow'])
        screen.blit(wep_txt, (140, 8))
        
        # Workers
        screen.blit(F['small'].render(f"Workers: {len(self.hoes)}", True, C['pink']), (140, 32))
        
        # Time
        hour = int(self.game_time)
        minute = int((self.game_time % 1) * 60)
        am_pm = "AM" if hour < 12 else "PM"
        display_hour = hour % 12
        if display_hour == 0:
            display_hour = 12
        time_txt = F['small'].render(f"{display_hour}:{minute:02d} {am_pm}", True, C['neon'])
        screen.blit(time_txt, (140, 52))
        
        # Wanted stars
        star_x = 300
        for i in range(5):
            col = C['gold'] if i < int(p.wanted) else (60, 60, 60)
            screen.blit(F['main'].render("★", True, col), (star_x + i * 28, 8))
        
        # Partial star
        if p.wanted > int(p.wanted):
            partial = p.wanted - int(p.wanted)
            partial_col = (int(255 * partial), int(215 * partial), 0)
            screen.blit(F['main'].render("★", True, partial_col), (star_x + int(p.wanted) * 28, 8))
        
        # Health bar
        bar_x = SCREEN_W - 280
        pygame.draw.rect(screen, (40, 40, 50), (bar_x, 10, 260, 22))
        hw = int(260 * p.health / p.max_health)
        col = C['green'] if p.health > 30 else C['red']
        pygame.draw.rect(screen, col, (bar_x, 10, hw, 22))
        pygame.draw.rect(screen, C['white'], (bar_x, 10, 260, 22), 2)
        hp_txt = F['small'].render(f"HP: {p.health}/{p.max_health}", True, C['white'])
        screen.blit(hp_txt, (bar_x + 130 - hp_txt.get_width()//2, 12))
        
        # Armor bar
        if p.armor > 0:
            pygame.draw.rect(screen, (40, 40, 50), (bar_x, 36, 260, 14))
            aw = int(260 * p.armor / p.max_armor)
            pygame.draw.rect(screen, C['neon'], (bar_x, 36, aw, 14))
            pygame.draw.rect(screen, C['white'], (bar_x, 36, 260, 14), 1)
        
        # Active mission
        if self.active_mission:
            m = self.active_mission
            mission_bg = pygame.Surface((300, 60), pygame.SRCALPHA)
            mission_bg.fill((0, 0, 0, 180))
            screen.blit(mission_bg, (SCREEN_W - 310, 80))
            
            screen.blit(F['small'].render("MISSION:", True, C['gold']), (SCREEN_W - 300, 85))
            screen.blit(F['tiny'].render(m.desc, True, C['white']), (SCREEN_W - 300, 105))
            
            if m.type == 'survive' or m.type == 'race':
                time_left = max(0, m.count - m.timer // 60)
                screen.blit(F['tiny'].render(f"Time: {time_left}s", True, C['neon']), (SCREEN_W - 300, 125))
            else:
                screen.blit(F['tiny'].render(f"Progress: {m.progress}/{m.count}", True, C['neon']), (SCREEN_W - 300, 125))
        
        # Notifications
        notif_y = 150
        for notif in self.notification_queue[:5]:
            alpha = min(255, notif['timer'] * 3)
            txt = F['small'].render(notif['text'], True, notif['color'])
            screen.blit(txt, (SCREEN_W//2 - txt.get_width()//2, notif_y))
            notif_y += 25
        
        # Vehicle indicator
        if p.in_vehicle and p.vehicle:
            v = p.vehicle
            veh_txt = F['small'].render(f"Vehicle: {v.car_type.upper()} | HP: {int(v.health)}", True, C['neon'])
            screen.blit(veh_txt, (SCREEN_W//2 - veh_txt.get_width()//2, SCREEN_H - 100))
        
        # Dead screen
        if not p.alive:
            overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            
            dead = F['big'].render("WASTED", True, C['red'])
            screen.blit(dead, (SCREEN_W//2 - dead.get_width()//2, SCREEN_H//2 - 80))
            
            cost = F['main'].render(f"-$500", True, C['gold'])
            screen.blit(cost, (SCREEN_W//2 - cost.get_width()//2, SCREEN_H//2))
            
            resp = F['main'].render(f"Respawning in {p.respawn_timer // 60 + 1}...", True, C['white'])
            screen.blit(resp, (SCREEN_W//2 - resp.get_width()//2, SCREEN_H//2 + 50))
    
    def draw_crosshair(self):
        p = self.player
        if p.weapon not in MELEE_WEAPONS and p.alive and not p.inside:
            mx, my = pygame.mouse.get_pos()
            pygame.draw.circle(screen, C['white'], (mx, my), 20, 2)
            pygame.draw.circle(screen, C['red'], (mx, my), 4)
            pygame.draw.line(screen, C['white'], (mx - 25, my), (mx - 10, my), 2)
            pygame.draw.line(screen, C['white'], (mx + 10, my), (mx + 25, my), 2)
            pygame.draw.line(screen, C['white'], (mx, my - 25), (mx, my - 10), 2)
            pygame.draw.line(screen, C['white'], (mx, my + 10), (mx, my + 25), 2)
    
    def draw_minimap(self):
        map_size = 200
        map_x = SCREEN_W - map_size - 10
        map_y = SCREEN_H - map_size - 10
        scale = map_size / (MAP_W * TILE)
        
        # Background
        map_surf = pygame.Surface((map_size, map_size), pygame.SRCALPHA)
        map_surf.fill((0, 0, 0, 180))
        
        # Buildings
        for b in self.buildings:
            bx = int(b.x * scale)
            by = int(b.y * scale)
            pygame.draw.rect(map_surf, (80, 80, 80), (bx, by, 3, 3))
        
        # Player
        px = int(self.player.x * scale)
        py = int(self.player.y * scale)
        pygame.draw.circle(map_surf, C['gold'], (px, py), 4)
        
        # Cops (red dots)
        for cop in self.cops:
            cx = int(cop.x * scale)
            cy = int(cop.y * scale)
            pygame.draw.circle(map_surf, C['red'], (cx, cy), 2)
        
        # Mission target
        if self.active_mission and self.active_mission.target_pos:
            tx = int(self.active_mission.target_pos[0] * scale)
            ty = int(self.active_mission.target_pos[1] * scale)
            pygame.draw.circle(map_surf, C['gold'], (tx, ty), 4, 2)
        
        pygame.draw.rect(map_surf, C['white'], (0, 0, map_size, map_size), 2)
        screen.blit(map_surf, (map_x, map_y))
    
    def draw_map_overlay(self):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        screen.blit(overlay, (0, 0))
        
        title = F['big'].render("MAP", True, C['gold'])
        screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 30))
        
        # Large map
        map_size = min(SCREEN_W - 100, SCREEN_H - 150)
        map_x = (SCREEN_W - map_size) // 2
        map_y = 100
        scale = map_size / (MAP_W * TILE)
        
        map_surf = pygame.Surface((map_size, map_size))
        map_surf.fill((20, 20, 30))
        
        # Roads
        for rv in self.roads_v:
            rx = int(rv * TILE * scale)
            pygame.draw.line(map_surf, C['road'], (rx, 0), (rx, map_size), 3)
        for rh in self.roads_h:
            ry = int(rh * TILE * scale)
            pygame.draw.line(map_surf, C['road'], (0, ry), (map_size, ry), 3)
        
        # Buildings with colors
        for b in self.buildings:
            bx = int(b.x * scale)
            by = int(b.y * scale)
            
            if b in [r for r, c in self.crack_dens]:
                col = C['purple']
            elif b in [r for r, c in self.strip_clubs]:
                col = C['pink']
            elif b in [r for r, c in self.gunstores]:
                col = C['gold']
            elif b in [r for r, c in self.hospitals]:
                col = C['white']
            elif b in [r for r, c in self.casinos]:
                col = C['yellow']
            elif b in [r for r, c in self.safehouses]:
                col = C['green']
            else:
                col = (80, 80, 80)
            
            pygame.draw.rect(map_surf, col, (bx, by, 5, 5))
        
        # Player
        px = int(self.player.x * scale)
        py = int(self.player.y * scale)
        pygame.draw.circle(map_surf, C['neon'], (px, py), 8)
        
        pygame.draw.rect(map_surf, C['white'], (0, 0, map_size, map_size), 2)
        screen.blit(map_surf, (map_x, map_y))
        
        # Legend
        legend_y = map_y + map_size + 20
        legend_items = [
            (C['purple'], "Crack Den"),
            (C['pink'], "Strip Club"),
            (C['gold'], "Gun Store"),
            (C['white'], "Hospital"),
            (C['yellow'], "Casino"),
            (C['green'], "Safehouse"),
        ]
        
        legend_x = map_x
        for col, name in legend_items:
            pygame.draw.rect(screen, col, (legend_x, legend_y, 15, 15))
            txt = F['tiny'].render(name, True, C['white'])
            screen.blit(txt, (legend_x + 20, legend_y))
            legend_x += 150
        
        hint = F['small'].render("Press TAB to close", True, C['white'])
        screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, SCREEN_H - 40))
    
    def draw_missions_menu(self):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        screen.blit(overlay, (0, 0))
        
        title = F['big'].render("MISSIONS", True, C['gold'])
        screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 50))
        
        if self.active_mission:
            active_txt = F['main'].render("ACTIVE MISSION:", True, C['neon'])
            screen.blit(active_txt, (100, 150))
            
            m = self.active_mission
            desc_txt = F['main'].render(m.desc, True, C['white'])
            screen.blit(desc_txt, (120, 190))
            
            reward_txt = F['small'].render(f"Reward: ${m.reward}", True, C['gold'])
            screen.blit(reward_txt, (120, 230))
            
            if m.type in ['survive', 'race']:
                prog_txt = F['small'].render(f"Time: {m.timer // 60}/{m.count}s", True, C['neon'])
            else:
                prog_txt = F['small'].render(f"Progress: {m.progress}/{m.count}", True, C['neon'])
            screen.blit(prog_txt, (120, 260))
        else:
            available_txt = F['main'].render("AVAILABLE MISSIONS:", True, C['neon'])
            screen.blit(available_txt, (100, 150))
            
            y = 200
            for i, m in enumerate(self.missions):
                if not m.completed and not m.failed:
                    txt = F['small'].render(f"[{i+1}] {m.desc} - ${m.reward}", True, C['gold'])
                    screen.blit(txt, (120, y))
                    y += 40
            
            if self.mission_cooldown > 0:
                cool_txt = F['small'].render(f"New missions in: {self.mission_cooldown // 60}s", True, C['red'])
                screen.blit(cool_txt, (120, y + 20))
        
        hint = F['small'].render("Press M to close | Number key to start mission", True, C['white'])
        screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, SCREEN_H - 50))
    
    def draw_skills_menu(self):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 230))
        screen.blit(overlay, (0, 0))
        
        p = self.player
        
        title = F['big'].render("SKILLS", True, C['purple'])
        screen.blit(title, (SCREEN_W//2 - title.get_width()//2, 30))
        
        points_txt = F['main'].render(f"Skill Points: {p.skill_points}", True, C['gold'])
        screen.blit(points_txt, (SCREEN_W//2 - points_txt.get_width()//2, 100))
        
        y = 160
        skill_list = list(SKILLS.items())
        
        for i, (skill_id, skill_data) in enumerate(skill_list):
            current = p.skills[skill_id]
            max_val = skill_data['max']
            cost = skill_data['cost']
            
            # Highlight selected
            if i == self.selected_skill:
                pygame.draw.rect(screen, (50, 50, 70), (80, y - 5, SCREEN_W - 160, 45))
            
            # Skill name and description
            name_txt = F['main'].render(f"{skill_data['name']}", True, C['neon'])
            screen.blit(name_txt, (100, y))
            
            desc_txt = F['tiny'].render(skill_data['desc'], True, C['white'])
            screen.blit(desc_txt, (300, y + 5))
            
            # Level bar
            bar_x = 650
            bar_w = 200
            pygame.draw.rect(screen, (40, 40, 50), (bar_x, y + 5, bar_w, 20))
            fill_w = int(bar_w * current / max_val)
            pygame.draw.rect(screen, C['green'], (bar_x, y + 5, fill_w, 20))
            pygame.draw.rect(screen, C['white'], (bar_x, y + 5, bar_w, 20), 1)
            
            level_txt = F['small'].render(f"{current}/{max_val}", True, C['white'])
            screen.blit(level_txt, (bar_x + bar_w + 10, y + 3))
            
            # Cost
            if current < max_val:
                cost_col = C['gold'] if p.skill_points >= cost else C['red']
                cost_txt = F['tiny'].render(f"Cost: {cost}", True, cost_col)
                screen.blit(cost_txt, (bar_x + bar_w + 60, y + 5))
            
            y += 50
        
        hint = F['small'].render("UP/DOWN = Select | SPACE = Upgrade | K = Close", True, C['white'])
        screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, SCREEN_H - 40))
    
    def check_near_building(self):
        p = self.player
        if p.inside or p.in_vehicle:
            return None
        
        px, py = p.center
        
        for rect, center in self.crack_dens:
            if math.hypot(px - center[0], py - center[1]) < 80:
                return "CRACK DEN"
        for rect, center in self.strip_clubs:
            if math.hypot(px - center[0], py - center[1]) < 80:
                return "STRIP CLUB"
        for rect, center in self.gunstores:
            if math.hypot(px - center[0], py - center[1]) < 80:
                return "GUN STORE"
        for rect, center in self.hospitals:
            if math.hypot(px - center[0], py - center[1]) < 80:
                return "HOSPITAL"
        for rect, center in self.casinos:
            if math.hypot(px - center[0], py - center[1]) < 80:
                return "CASINO"
        for rect, center, gang in self.drug_dealers:
            if math.hypot(px - center[0], py - center[1]) < 80:
                return f"{gang.upper()} DEALER"
        for rect, center in self.safehouses:
            if math.hypot(px - center[0], py - center[1]) < 80:
                return "SAFEHOUSE"
        return None
    
    def check_near_vehicle(self):
        p = self.player
        if p.inside or p.in_vehicle:
            return None
        
        for v in self.vehicles:
            if v.occupied:
                continue
            dist = math.hypot(p.center[0] - v.x, p.center[1] - v.y)
            if dist < 80:
                return v
        return None
    
    def run(self):
        running = True
        
        while running:
            dt = clock.tick(FPS) / 1000.0
            p = self.player
            
            # Events
            shoot = False
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    running = False
                
                if e.type == pygame.KEYDOWN:
                    # Global keys
                    if e.key == pygame.K_ESCAPE:
                        if self.show_map:
                            self.show_map = False
                        elif self.show_missions:
                            self.show_missions = False
                        elif self.show_skills:
                            self.show_skills = False
                        elif p.inside:
                            self.exit_building()
                        else:
                            running = False
                    
                    if e.key == pygame.K_TAB:
                        self.show_map = not self.show_map
                        self.show_missions = False
                        self.show_skills = False
                    
                    if e.key == pygame.K_m:
                        self.show_missions = not self.show_missions
                        self.show_map = False
                        self.show_skills = False
                    
                    if e.key == pygame.K_k:
                        self.show_skills = not self.show_skills
                        self.show_map = False
                        self.show_missions = False
                    
                    if e.key == pygame.K_F11:
                        pygame.display.toggle_fullscreen()
                    
                    # Skills menu controls
                    if self.show_skills:
                        if e.key == pygame.K_UP:
                            self.selected_skill = (self.selected_skill - 1) % len(SKILLS)
                        elif e.key == pygame.K_DOWN:
                            self.selected_skill = (self.selected_skill + 1) % len(SKILLS)
                        elif e.key == pygame.K_SPACE:
                            skill_id = list(SKILLS.keys())[self.selected_skill]
                            skill_data = SKILLS[skill_id]
                            if p.skills[skill_id] < skill_data['max'] and p.skill_points >= skill_data['cost']:
                                p.skills[skill_id] += 1
                                p.skill_points -= skill_data['cost']
                                
                                # Apply immediate effects
                                if skill_id == 'vitality':
                                    p.max_health += 20
                                    p.health += 20
                                
                                self.add_notification(f"{skill_data['name']} upgraded!", C['green'])
                        continue
                    
                    # Mission menu controls
                    if self.show_missions:
                        if e.key in [pygame.K_1, pygame.K_2, pygame.K_3]:
                            idx = e.key - pygame.K_1
                            if not self.active_mission and idx < len(self.missions):
                                m = self.missions[idx]
                                if not m.completed and not m.failed:
                                    self.start_mission(m)
                                    self.show_missions = False
                        continue
                    
                    # Skip other controls if overlay is open
                    if self.show_map:
                        continue
                    
                    # Building-specific keys
                    if p.inside:
                        if p.building_type == 'gun':
                            # Weapon purchase
                            weapons_for_sale = ['knife', 'bat', 'pistol', 'revolver', 'uzi', 
                                               'shotgun', 'ak47', 'sniper', 'rpg', 'molotov']
                            discount = 1 - p.skills['haggle'] * 0.05
                            
                            for i, key in enumerate([pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, 
                                                    pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8,
                                                    pygame.K_9, pygame.K_0]):
                                if e.key == key and i < len(weapons_for_sale):
                                    wep = weapons_for_sale[i]
                                    price = int(WEAPONS[wep]['price'] * discount)
                                    if wep not in p.weapons and p.cash >= price:
                                        p.cash -= price
                                        p.weapons.append(wep)
                                        if wep not in MELEE_WEAPONS:
                                            p.ammo[wep] = 30 if wep != 'molotov' else 3
                                        self.add_notification(f"Bought {wep.upper()}!", C['green'])
                            
                            # Ammo purchase
                            if e.key == pygame.K_a:
                                for wep in ['pistol', 'shotgun', 'ak47', 'sniper', 'rpg', 'molotov']:
                                    if wep in p.weapons:
                                        price = int(20 * discount) if wep not in ['rpg', 'molotov'] else int(100 * discount)
                                        if p.cash >= price:
                                            p.cash -= price
                                            p.ammo[wep] = p.ammo.get(wep, 0) + 10
                                            self.add_notification(f"+10 {wep.upper()} ammo", C['neon'])
                        
                        elif p.building_type == 'dealer':
                            if e.key == pygame.K_TAB:
                                mode = p.building_data.get('mode', 'buy')
                                p.building_data['mode'] = 'sell' if mode == 'buy' else 'buy'
                            
                            drug_list = list(DRUGS.keys())
                            for i, key in enumerate([pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5]):
                                if e.key == key and i < len(drug_list):
                                    drug = drug_list[i]
                                    price = self.drug_prices[drug]
                                    mode = p.building_data.get('mode', 'buy')
                                    
                                    if mode == 'buy':
                                        if p.cash >= price:
                                            p.cash -= price
                                            p.drugs[drug] += 1
                                            p.wanted = min(5, p.wanted + DRUGS[drug]['heat'] * 0.5)
                                            self.add_notification(f"Bought {drug.upper()}", C['green'])
                                    else:
                                        if p.drugs[drug] > 0:
                                            p.drugs[drug] -= 1
                                            p.cash += price
                                            p.wanted = min(5, p.wanted + DRUGS[drug]['heat'] * 0.3)
                                            self.add_notification(f"Sold {drug.upper()} for ${price}", C['gold'])
                        
                        elif p.building_type == 'casino':
                            if e.key == pygame.K_UP:
                                p.bet_amount = min(p.cash, p.bet_amount + 100)
                            elif e.key == pygame.K_DOWN:
                                p.bet_amount = max(10, p.bet_amount - 100)
                            elif e.key == pygame.K_SPACE and p.gambling_timer <= 0:
                                if p.cash >= p.bet_amount:
                                    p.cash -= p.bet_amount
                                    if random.random() < 0.45:
                                        p.cash += p.bet_amount * 2
                                        p.gambling_result = 'win'
                                        self.add_notification(f"Won ${p.bet_amount}!", C['green'])
                                    else:
                                        p.gambling_result = 'lose'
                                        self.add_notification(f"Lost ${p.bet_amount}", C['red'])
                                    p.gambling_timer = 60
                        
                        if e.key == pygame.K_SPACE:
                            self.interact()
                    else:
                        # World controls
                        if e.key == pygame.K_e:
                            self.enter_building()
                        
                        if e.key == pygame.K_v:
                            if p.in_vehicle:
                                self.exit_vehicle()
                            else:
                                self.enter_vehicle()
                        
                        if e.key == pygame.K_SPACE and not p.in_vehicle:
                            if p.weapon in MELEE_WEAPONS:
                                self.melee_attack()
                                p.shoot_cooldown = WEAPONS[p.weapon]['cooldown']
                        
                        # Weapon switching
                        if e.key == pygame.K_q:
                            p.current_weapon = (p.current_weapon - 1) % len(p.weapons)
                        if e.key == pygame.K_e and not self.check_near_building():
                            pass  # E is for entering buildings
                        
                        # Number keys for quick weapon switch
                        for i, key in enumerate([pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, 
                                                pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9]):
                            if e.key == key and i < len(p.weapons):
                                p.current_weapon = i
                
                if e.type == pygame.MOUSEBUTTONDOWN:
                    if e.button == 1:
                        shoot = True
                    elif e.button == 4:  # Scroll up
                        p.current_weapon = (p.current_weapon - 1) % len(p.weapons)
                    elif e.button == 5:  # Scroll down
                        p.current_weapon = (p.current_weapon + 1) % len(p.weapons)
            
            # Skip gameplay if overlay
            if not (self.show_map or self.show_missions or self.show_skills):
                # Held keys for shooting
                if pygame.mouse.get_pressed()[0]:
                    shoot = True
                
                # Movement
                keys = pygame.key.get_pressed()
                if p.alive and not p.inside and not p.in_vehicle:
                    dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
                    dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
                    
                    if dx and dy:
                        dx *= 0.707
                        dy *= 0.707
                    
                    nx = p.x + dx * p.speed
                    ny = p.y + dy * p.speed
                    
                    if not self.collides(nx, p.y, p.w, p.h):
                        p.x = nx
                    if not self.collides(p.x, ny, p.w, p.h):
                        p.y = ny
                    
                    p.x = max(0, min(MAP_W*TILE - p.w, p.x))
                    p.y = max(0, min(MAP_H*TILE - p.h, p.y))
                
                # Shooting
                if shoot and p.alive and not p.inside:
                    mx, my = pygame.mouse.get_pos()
                    angle = math.atan2(my - SCREEN_H//2, mx - SCREEN_W//2)
                    self.shoot(angle)
                
                # Update camera
                target_x = p.x - SCREEN_W//2 + p.w//2
                target_y = p.y - SCREEN_H//2 + p.h//2
                self.camera[0] += (target_x - self.camera[0]) * 0.1
                self.camera[1] += (target_y - self.camera[1]) * 0.1
                
                # Update game
                self.update(dt)
            
            # Draw
            screen.fill(C['bg'])
            
            if p.inside:
                self.draw_interior()
            else:
                self.draw_world()
                
                # Near building/vehicle prompts
                if not p.in_vehicle:
                    near_building = self.check_near_building()
                    near_vehicle = self.check_near_vehicle()
                    
                    prompts = []
                    if near_building:
                        prompts.append(f"[E] Enter {near_building}")
                    if near_vehicle:
                        prompts.append(f"[V] Enter {near_vehicle.car_type.upper()}")
                    
                    if prompts:
                        y = SCREEN_H - 80
                        for prompt in prompts:
                            txt = F['main'].render(prompt, True, C['gold'])
                            bg_rect = pygame.Rect(SCREEN_W//2 - txt.get_width()//2 - 10, y - 5,
                                                 txt.get_width() + 20, 40)
                            pygame.draw.rect(screen, (0, 0, 0, 200), bg_rect)
                            pygame.draw.rect(screen, C['gold'], bg_rect, 2)
                            screen.blit(txt, (SCREEN_W//2 - txt.get_width()//2, y))
                            y -= 50
                else:
                    exit_txt = F['main'].render("[V] Exit Vehicle", True, C['neon'])
                    screen.blit(exit_txt, (SCREEN_W//2 - exit_txt.get_width()//2, SCREEN_H - 130))
            
            self.draw_hud()
            self.draw_minimap()
            self.draw_crosshair()
            
            # Draw overlays
            if self.show_map:
                self.draw_map_overlay()
            elif self.show_missions:
                self.draw_missions_menu()
            elif self.show_skills:
                self.draw_skills_menu()
            
            # Controls hint
            if not p.inside and not self.show_map and not self.show_missions and not self.show_skills:
                hints = "WASD=Move | Click=Shoot | Q/Scroll=Weapon | V=Vehicle | TAB=Map | M=Missions | K=Skills"
                hint = F['tiny'].render(hints, True, (80, 80, 80))
                screen.blit(hint, (SCREEN_W//2 - hint.get_width()//2, SCREEN_H - 25))
            
            pygame.display.flip()
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
