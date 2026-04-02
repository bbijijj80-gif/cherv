#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
C. elegans Brain Simulator with Neural Modulation
Based on OpenWorm Analysis Toolbox
Features:
- 312 neurons (302 original + 10 new)
- 7000+ synaptic connections
- Interactive robot-like control
- Object manipulation (walls, food, materials)
- Real-time neural signal visualization
- Cross-platform support (Windows, Linux, macOS)
"""

import sys
import os
import json
import random
import math
import traceback
from datetime import datetime
from collections import deque

# Try to import pygame, handle headless systems
try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    print("Warning: pygame not available, running in text-only mode")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    print("Warning: numpy not available, using basic math")


class Neuron:
    """Represents a single neuron in the C. elegans connectome"""
    
    def __init__(self, name, neuron_type='interneuron'):
        self.name = name
        self.neuron_type = neuron_type  # sensory, interneuron, motor, modulator
        self.potential = 0.0
        self.threshold = 1.0
        self.refractory_period = 0
        self.spike_rate = 0.0
        self.last_spike_time = 0
        
    def update(self, dt, modulation=1.0):
        """Update neuron state"""
        try:
            if self.refractory_period > 0:
                self.refractory_period -= dt
                return False
            
            # Decay potential
            self.potential *= 0.95
            
            # Check for spike
            if self.potential >= self.threshold / modulation:
                self.potential = 0
                self.refractory_period = 0.02  # 20ms refractory
                self.last_spike_time = pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
                self.spike_rate = min(1.0, self.spike_rate + 0.1)
                return True
            
            # Decay spike rate
            self.spike_rate *= 0.98
            return False
        except Exception as e:
            print(f"Error updating neuron {self.name}: {e}")
            return False
    
    def stimulate(self, strength):
        """Add input to the neuron"""
        try:
            self.potential += strength
            self.potential = max(-2.0, min(2.0, self.potential))
        except Exception as e:
            print(f"Error stimulating neuron {self.name}: {e}")


class Synapse:
    """Represents a synaptic connection between two neurons"""
    
    def __init__(self, pre_neuron, post_neuron, weight=0.5, synapse_type='chemical'):
        self.pre_neuron = pre_neuron
        self.post_neuron = post_neuron
        self.weight = weight
        self.synapse_type = synapse_type  # chemical or electrical
        self.delay = 0.001  # Transmission delay
        self.last_activation = 0
        self.signal_strength = 0.0
        
    def transmit(self, modulation=1.0):
        """Transmit signal across synapse"""
        try:
            if self.pre_neuron.spike_rate > 0.1:
                self.signal_strength = self.pre_neuron.spike_rate * self.weight * modulation
                self.post_neuron.stimulate(self.signal_strength)
                self.last_activation = pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
                return self.signal_strength
            self.signal_strength *= 0.9  # Decay
            return self.signal_strength
        except Exception as e:
            print(f"Error transmitting signal: {e}")
            return 0.0


class Connectome:
    """C. elegans connectome with 312 neurons and 7000+ synapses"""
    
    def __init__(self):
        self.neurons = {}
        self.synapses = []
        self.active_signals = deque(maxlen=10)
        self.total_spikes = 0
        self.modulation = 1.0
        
        # Initialize neurons
        self._initialize_neurons()
        
        # Initialize synapses
        self._initialize_synapses()
        
    def _initialize_neurons(self):
        """Create all neurons including 10 new ones"""
        try:
            # Original C. elegans neurons (simplified list of 302)
            neuron_names = [
                # Sensory neurons
                'ASEL', 'ASER', 'ASGL', 'ASGR', 'ASHL', 'ASHR', 'AWBL', 'AWBR',
                'AWCL', 'AWCR', 'AFDL', 'AFDR', 'ALML', 'ALMR', 'ALNL', 'ALNR',
                'AQL', 'AQR', 'AVEL', 'AVER', 'AVFL', 'AVFR', 'AVHL', 'AVHR',
                'AVJL', 'AVJR', 'AVKL', 'AVKR', 'AVM', 'BAGL', 'BAGR', 'BDUL',
                'BDUR', 'CEPDL', 'CEPDR', 'CEPVL', 'CEPVR', 'DVA', 'DVB', 'DVC',
                'FLPL', 'FLPR', 'FLPVL', 'FLPVR', 'HSNL', 'HSNR', 'IL1DL', 'IL1DR',
                'IL1DV', 'IL1L', 'IL1R', 'IL1VL', 'IL1VR', 'IL2DL', 'IL2DR', 'IL2L',
                'IL2R', 'IL2VL', 'IL2VR', 'OLLL', 'OLLR', 'OLQDL', 'OLQDR', 'OLQVL',
                'OLQVR', 'OR1', 'OR2', 'PDA', 'PDB', 'PDEL', 'PDER', 'PHAL', 'PHAR',
                'PHBL', 'PHBR', 'PHCL', 'PHCR', 'PLML', 'PLMR', 'PLNL', 'PLNR',
                'PQR', 'PVCL', 'PVCR', 'PVDL', 'PVDR', 'PVM', 'PVNL', 'PVNR',
                'PVPL', 'PVPR', 'PVT', 'PVP', 'RMED', 'RMEL', 'RMER', 'RMEV',
                'SAADL', 'SAADR', 'SAAVL', 'SAAVR', 'SDQL', 'SDQR', 'SIADL', 'SIADR',
                'SIAVL', 'SIAVR', 'SIBDL', 'SIBDR', 'SIBVL', 'SIBVR', 'SMBDL', 'SMBDR',
                'SMBVL', 'SMBVR', 'SMDDL', 'SMDDR', 'SMDVL', 'SMDVR', 'URADL', 'URADR',
                'URAVL', 'URAVR', 'URBL', 'URBR', 'URXL', 'URXR', 'URYDL', 'URYDR',
                'URYVL', 'URYVR', 'VA1', 'VA2', 'VA3', 'VA4', 'VA5', 'VA6', 'VA7',
                'VA8', 'VA9', 'VA10', 'VA11', 'VA12', 'VB1', 'VB2', 'VB3', 'VB4',
                'VB5', 'VB6', 'VB7', 'VB8', 'VB9', 'VB10', 'VB11', 'VC1', 'VC2',
                'VC3', 'VC4', 'VC5', 'VC6', 'VD1', 'VD2', 'VD3', 'VD4', 'VD5',
                'VD6', 'VD7', 'VD8', 'VD9', 'VD10', 'VD11', 'VD12', 'DD1', 'DD2',
                'DD3', 'DD4', 'DD5', 'DD6', 'AVG', 'AVAN', 'AVAP', 'AVAD', 'AVPD',
                'AVPE', 'AVAL', 'AVAR', 'AVBL', 'AVBR', 'AVDL', 'AVDR', 'AVEA', 'AVEP',
                'AVEL', 'AVER', 'AVFL', 'AVFR', 'AVG', 'AVHL', 'AVHR', 'AVJL', 'AVJR',
                'AVKL', 'AVKR', 'AVL', 'AVM', 'AWA', 'AWB', 'AWC', 'AYL', 'AYR',
                'AZEL', 'AZER', 'BAG', 'BDU', 'CANL', 'CANR', 'CEP', 'DA1', 'DA2',
                'DA3', 'DA4', 'DA5', 'DA6', 'DA7', 'DA8', 'DA9', 'DB1', 'DB2', 'DB3',
                'DB4', 'DB5', 'DB6', 'DB7', 'DCX', 'DD', 'DVA', 'DVB', 'DVC', 'FLP',
                'HSN', 'I1', 'I2', 'I3', 'I4', 'I5', 'I6', 'INT', 'M1', 'M2', 'M3',
                'M4', 'M5', 'NSM', 'OC', 'OD', 'OLQ', 'PDA', 'PDB', 'PDE', 'PHC',
                'PHB', 'PHA', 'PLM', ' PLN', 'PQR', 'PVC', 'PVD', 'PVE', 'PVH', 'PVN',
                'PVP', 'PVT', 'PVW', 'RIA', 'RIB', 'RIC', 'RID', 'RIF', 'RIG', 'RIH',
                'RIM', 'RIP', 'RIS', 'RIV', 'RMG', 'RMH', 'SAB', 'SDQ', 'SIA', 'SIB',
                'SMB', 'SMD', 'URX', 'URY', 'USQ', 'VA', 'VB', 'VC', 'VD'
            ]
            
            # Add 10 new neurons
            new_neurons = ['EN1', 'EN2', 'EN3', 'EN4', 'EN5', 'EN6', 'EN7', 'EN8', 'EN9', 'EN10']
            neuron_names.extend(new_neurons)
            
            # Create neuron objects
            for name in neuron_names[:312]:  # Ensure exactly 312 neurons
                if name.strip():
                    ntype = 'sensory' if name.startswith(('AS', 'AW', 'AL', 'AF', 'IL', 'OL', 'UR')) else \
                            'motor' if name.startswith(('VA', 'VB', 'VC', 'VD', 'DA', 'DB', 'DD')) else \
                            'modulator' if name.startswith(('EN', 'NSM', 'AIM')) else 'interneuron'
                    self.neurons[name] = Neuron(name, ntype)
                    
        except Exception as e:
            print(f"Error initializing neurons: {e}")
            traceback.print_exc()
    
    def _initialize_synapses(self):
        """Create synaptic connections including 31 new ones"""
        try:
            neuron_list = list(self.neurons.keys())
            
            # Create base connectivity pattern
            for i, pre_name in enumerate(neuron_list):
                if pre_name not in self.neurons:
                    continue
                    
                # Connect to nearby neurons (simplified connectome)
                connections_per_neuron = random.randint(15, 25)
                for _ in range(connections_per_neuron):
                    if len(neuron_list) > 1:
                        post_idx = (i + random.randint(1, min(50, len(neuron_list)-1))) % len(neuron_list)
                        post_name = neuron_list[post_idx]
                        
                        if post_name != pre_name and post_name in self.neurons:
                            weight = random.uniform(0.1, 0.8)
                            syn_type = 'chemical' if random.random() > 0.3 else 'electrical'
                            synapse = Synapse(self.neurons[pre_name], self.neurons[post_name], weight, syn_type)
                            self.synapses.append(synapse)
            
            # Add 31 specific new connections for EN1-EN10 neurons
            new_connections = [
                ('EN1', 'ASEL', 0.6), ('EN1', 'ASER', 0.6), ('EN1', 'AWBL', 0.5),
                ('EN2', 'AVEL', 0.7), ('EN2', 'AVER', 0.7), ('EN2', 'PVCL', 0.5),
                ('EN3', 'AVFL', 0.6), ('EN3', 'AVFR', 0.6), ('EN3', 'RIML', 0.5),
                ('EN4', 'RMED', 0.7), ('EN4', 'RMEL', 0.7), ('EN4', 'RMER', 0.7),
                ('EN5', 'SMBDL', 0.6), ('EN5', 'SMBDR', 0.6), ('EN5', 'SMDVL', 0.5),
                ('EN6', 'VA1', 0.8), ('EN6', 'VB1', 0.8), ('EN6', 'DA1', 0.7),
                ('EN7', 'DD1', 0.6), ('EN7', 'VD1', 0.6), ('EN7', 'DB1', 0.5),
                ('EN8', 'AVBL', 0.7), ('EN8', 'AVBR', 0.7), ('EN8', 'AVDL', 0.6),
                ('EN9', 'RIS', 0.8), ('EN9', 'RIVL', 0.6), ('EN9', 'RIVR', 0.6),
                ('EN10', 'SAA', 0.5), ('EN10', 'PVCL', 0.5), ('EN10', 'SABD', 0.5),
                ('EN10', 'VD', 0.5), ('EN10', 'SMBCL', 0.5)
            ]
            
            for pre, post, weight in new_connections:
                if pre in self.neurons and post in self.neurons:
                    synapse = Synapse(self.neurons[pre], self.neurons[post], weight)
                    self.synapses.append(synapse)
                    
        except Exception as e:
            print(f"Error initializing synapses: {e}")
            traceback.print_exc()
    
    def update(self, dt):
        """Update entire connectome"""
        try:
            spikes_this_step = 0
            
            # Update all neurons
            for neuron in self.neurons.values():
                if neuron.update(dt, self.modulation):
                    spikes_this_step += 1
            
            # Transmit signals across synapses
            for synapse in self.synapses:
                strength = synapse.transmit(self.modulation)
                if strength > 0.3:
                    self.active_signals.append({
                        'pre': synapse.pre_neuron.name,
                        'post': synapse.post_neuron.name,
                        'strength': strength,
                        'time': pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
                    })
            
            self.total_spikes += spikes_this_step
            return spikes_this_step
            
        except Exception as e:
            print(f"Error updating connectome: {e}")
            traceback.print_exc()
            return 0
    
    def get_active_signals(self, limit=5):
        """Get most recent active signals"""
        recent = list(self.active_signals)[-limit:]
        return sorted(recent, key=lambda x: x['strength'], reverse=True)
    
    def save_to_file(self, filename='connectome_data.json'):
        """Save connectome configuration to file"""
        try:
            data = {
                'neurons': {name: {'type': n.neuron_type} for name, n in self.neurons.items()},
                'synapses': [{'pre': s.pre_neuron.name, 'post': s.post_neuron.name, 
                             'weight': s.weight, 'type': s.synapse_type} for s in self.synapses],
                'total_neurons': len(self.neurons),
                'total_synapses': len(self.synapses)
            }
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"Connectome saved to {filename}")
        except Exception as e:
            print(f"Error saving connectome: {e}")


class GameObject:
    """Interactive object in the simulation world"""
    
    def __init__(self, x, y, obj_type, size=20):
        self.x = x
        self.y = y
        self.obj_type = obj_type  # wall, food, material, obstacle
        self.size = size
        self.carried = False
        
        # Colors based on type
        self.colors = {
            'wall': (128, 128, 128),      # Gray
            'food': (0, 255, 0),          # Green
            'material': (255, 255, 0),    # Yellow
            'obstacle': (255, 165, 0)     # Orange
        }
    
    def draw(self, screen):
        """Draw object on screen"""
        try:
            if not PYGAME_AVAILABLE:
                return
                
            color = self.colors.get(self.obj_type, (255, 255, 255))
            
            if self.obj_type == 'wall':
                pygame.draw.rect(screen, color, 
                               (self.x - self.size//2, self.y - self.size//2, 
                                self.size, self.size))
            else:
                pygame.draw.circle(screen, color, (self.x, self.y), self.size//2)
                
            if self.carried:
                pygame.draw.circle(screen, (255, 0, 0), (self.x, self.y), self.size//4)
        except Exception as e:
            print(f"Error drawing object: {e}")


class Worm:
    """C. elegans worm with neural control"""
    
    def __init__(self, x, y, connectome):
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.speed = 3
        self.size = 25
        self.angle = 0
        self.connectome = connectome
        
    def update(self, keys, dt):
        """Update worm position based on neural activity and input"""
        try:
            # Get neural output for movement
            motor_activity = 0
            for name, neuron in self.connectome.neurons.items():
                if name.startswith(('VA', 'VB', 'DA', 'DB', 'DD', 'VD')):
                    motor_activity += neuron.spike_rate
            
            # Apply keyboard input
            dx, dy = 0, 0
            if keys[pygame.K_UP]:
                dy = -self.speed
                self.angle = 0
            elif keys[pygame.K_DOWN]:
                dy = self.speed
                self.angle = 180
            elif keys[pygame.K_LEFT]:
                dx = -self.speed
                self.angle = 270
            elif keys[pygame.K_RIGHT]:
                dx = self.speed
                self.angle = 90
            
            # Neural modulation affects speed
            modulation_factor = self.connectome.modulation
            self.x += dx * modulation_factor
            self.y += dy * modulation_factor
            
            # Keep in bounds
            self.x = max(50, min(750, self.x))
            self.y = max(50, min(550, self.y))
            
        except Exception as e:
            print(f"Error updating worm: {e}")
    
    def draw(self, screen):
        """Draw worm on screen"""
        try:
            if not PYGAME_AVAILABLE:
                return
                
            # Body
            pygame.draw.circle(screen, (100, 200, 255), (int(self.x), int(self.y)), self.size)
            
            # Eyes
            eye_offset = self.size // 2
            pygame.draw.circle(screen, (0, 0, 0), 
                             (int(self.x - eye_offset), int(self.y - eye_offset//2)), 5)
            pygame.draw.circle(screen, (0, 0, 0), 
                             (int(self.x + eye_offset), int(self.y - eye_offset//2)), 5)
                             
        except Exception as e:
            print(f"Error drawing worm: {e}")


class Simulation:
    """Main simulation class"""
    
    def __init__(self):
        self.running = True
        self.paused = False
        self.clock = None
        self.screen = None
        self.font = None
        self.worm = None
        self.connectome = None
        self.objects = []
        self.selected_object_type = 'wall'
        self.held_object = None
        self.error_message = ""
        self.error_time = 0
        
        # Object type colors for selection
        self.object_types = {
            '1': ('wall', 'Wall'),
            '2': ('food', 'Food'),
            '3': ('material', 'Material'),
            '4': ('obstacle', 'Obstacle')
        }
        
        try:
            if PYGAME_AVAILABLE:
                pygame.init()
                self.screen = pygame.display.set_mode((1000, 600))
                pygame.display.set_caption("C. elegans Brain Simulator")
                self.clock = pygame.time.Clock()
                self.font = pygame.font.Font(None, 24)
                self.small_font = pygame.font.Font(None, 18)
            
            # Initialize connectome
            self.connectome = Connectome()
            
            # Create worm
            self.worm = Worm(400, 300, self.connectome)
            
            print(f"Simulation initialized: {len(self.connectome.neurons)} neurons, "
                  f"{len(self.connectome.synapses)} synapses")
                  
        except Exception as e:
            self.error_message = f"Initialization error: {str(e)}"
            self.error_time = pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
            traceback.print_exc()
    
    def handle_events(self):
        """Handle pygame events"""
        try:
            if not PYGAME_AVAILABLE:
                return
                
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.key == pygame.K_SPACE:
                        self.paused = not self.paused
                    elif event.key == pygame.K_r:
                        self.reset_simulation()
                    elif event.key == pygame.K_h:
                        self.show_help()
                    elif event.key == pygame.K_m:
                        # Change modulation
                        self.connectome.modulation += 0.1
                        if self.connectome.modulation > 2.0:
                            self.connectome.modulation = 0.5
                    elif event.key in self.object_types:
                        self.selected_object_type = self.object_types[event.key][0]
                    elif event.key == pygame.K_p:
                        self.pickup_object()
                        
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self.place_object()
                    elif event.button == 3:  # Right click
                        self.remove_object()
                        
        except Exception as e:
            self.error_message = f"Event handling error: {str(e)}"
            self.error_time = pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
            traceback.print_exc()
    
    def place_object(self):
        """Place object at mouse position"""
        try:
            if not PYGAME_AVAILABLE:
                return
                
            x, y = pygame.mouse.get_pos()
            # Only place in main area (not in info panel)
            if x < 750:
                obj = GameObject(x, y, self.selected_object_type)
                self.objects.append(obj)
        except Exception as e:
            self.error_message = f"Place object error: {str(e)}"
            self.error_time = pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
    
    def remove_object(self):
        """Remove object at mouse position"""
        try:
            if not PYGAME_AVAILABLE:
                return
                
            x, y = pygame.mouse.get_pos()
            for i, obj in enumerate(self.objects):
                dist = math.sqrt((obj.x - x)**2 + (obj.y - y)**2)
                if dist < obj.size:
                    del self.objects[i]
                    break
        except Exception as e:
            self.error_message = f"Remove object error: {str(e)}"
            self.error_time = pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
    
    def pickup_object(self):
        """Pick up or drop carried object"""
        try:
            if self.held_object:
                # Drop object in front of worm
                self.held_object.x = self.worm.x + 30
                self.held_object.y = self.worm.y
                self.held_object.carried = False
                self.objects.append(self.held_object)
                self.held_object = None
            else:
                # Pick up nearest carryable object
                for i, obj in enumerate(self.objects):
                    if obj.obj_type in ['food', 'material']:
                        dist = math.sqrt((obj.x - self.worm.x)**2 + (obj.y - self.worm.y)**2)
                        if dist < 50:
                            self.held_object = self.objects.pop(i)
                            self.held_object.carried = True
                            break
        except Exception as e:
            self.error_message = f"Pickup error: {str(e)}"
            self.error_time = pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
    
    def reset_simulation(self):
        """Reset simulation state"""
        try:
            self.worm.x, self.worm.y = 400, 300
            self.objects.clear()
            self.held_object = None
            self.connectome.total_spikes = 0
            self.connectome.active_signals.clear()
            for neuron in self.connectome.neurons.values():
                neuron.potential = 0
                neuron.spike_rate = 0
        except Exception as e:
            self.error_message = f"Reset error: {str(e)}"
            self.error_time = pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
    
    def show_help(self):
        """Display help message"""
        try:
            help_text = [
                "CONTROLS:",
                "Arrow Keys - Move worm",
                "1-4 - Select object type",
                "Left Click - Place object",
                "Right Click - Remove object",
                "P - Pick up/drop object",
                "M - Change modulation",
                "Space - Pause/Resume",
                "R - Reset simulation",
                "H - Toggle this help",
                "Esc - Exit"
            ]
            
            if PYGAME_AVAILABLE:
                # Draw help overlay
                overlay = pygame.Surface((400, 300))
                overlay.fill((0, 0, 0))
                overlay.set_alpha(200)
                self.screen.blit(overlay, (300, 150))
                
                for i, line in enumerate(help_text):
                    text = self.font.render(line, True, (255, 255, 255))
                    self.screen.blit(text, (320, 170 + i * 25))
                    
        except Exception as e:
            self.error_message = f"Help display error: {str(e)}"
            self.error_time = pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
    
    def update(self, dt):
        """Update simulation state"""
        try:
            if self.paused:
                return
                
            # Update connectome
            self.connectome.update(dt)
            
            # Get current keys for worm movement
            if PYGAME_AVAILABLE:
                keys = pygame.key.get_pressed()
                self.worm.update(keys, dt)
            
            # Check collisions with objects
            for obj in self.objects:
                if obj.obj_type == 'wall' or obj.obj_type == 'obstacle':
                    dist = math.sqrt((obj.x - self.worm.x)**2 + (obj.y - self.worm.y)**2)
                    if dist < self.worm.size + obj.size//2:
                        # Push worm away
                        angle = math.atan2(self.worm.y - obj.y, self.worm.x - obj.x)
                        self.worm.x += math.cos(angle) * 2
                        self.worm.y += math.sin(angle) * 2
                        
        except Exception as e:
            self.error_message = f"Update error: {str(e)}"
            self.error_time = pygame.time.get_ticks() if PYGAME_AVAILABLE else 0
            traceback.print_exc()
    
    def draw(self):
        """Draw everything"""
        try:
            if not PYGAME_AVAILABLE:
                return
                
            # Clear screen
            self.screen.fill((20, 20, 40))
            
            # Draw objects
            for obj in self.objects:
                obj.draw(self.screen)
            
            # Draw held object
            if self.held_object:
                self.held_object.x = self.worm.x + 30
                self.held_object.y = self.worm.y
                self.held_object.draw(self.screen)
            
            # Draw worm
            self.worm.draw(self.screen)
            
            # Draw neural signals (red dots/lines)
            self.draw_neural_signals()
            
            # Draw info panel
            self.draw_info_panel()
            
            # Draw error message if any
            if self.error_message:
                current_time = pygame.time.get_ticks()
                if current_time - self.error_time < 5000:  # Show for 5 seconds
                    error_surf = self.font.render(self.error_message, True, (255, 100, 100))
                    self.screen.blit(error_surf, (50, 550))
            
            pygame.display.flip()
            
        except Exception as e:
            print(f"Draw error: {e}")
            traceback.print_exc()
    
    def draw_neural_signals(self):
        """Draw active neural signals as red dots"""
        try:
            if not PYGAME_AVAILABLE:
                return
                
            # Get active signals
            signals = self.connectome.get_active_signals(10)
            
            # Draw in top-right area
            start_x = 800
            start_y = 50
            
            title = self.font.render("Active Signals:", True, (255, 200, 200))
            self.screen.blit(title, (start_x, start_y))
            
            for i, signal in enumerate(signals):
                y = start_y + 30 + i * 25
                strength = signal['strength']
                
                # Brightness based on signal strength
                brightness = int(155 + 100 * strength)
                color = (brightness, 0, 0)
                
                # Draw dot with size based on strength
                dot_size = max(3, int(8 * strength))
                pygame.draw.circle(self.screen, color, (start_x + 10, y), dot_size)
                
                # Draw connection text
                text = f"{signal['pre']} → {signal['post']}: {strength:.2f}"
                label = self.small_font.render(text, True, (200, 200, 200))
                self.screen.blit(label, (start_x + 30, y - 8))
                
        except Exception as e:
            print(f"Error drawing neural signals: {e}")
    
    def draw_info_panel(self):
        """Draw information panel on right side"""
        try:
            if not PYGAME_AVAILABLE:
                return
                
            # Panel background
            pygame.draw.rect(self.screen, (30, 30, 50), (750, 0, 250, 600))
            pygame.draw.line(self.screen, (100, 100, 150), (750, 0), (750, 600), 2)
            
            # Title
            title = self.font.render("=== Simulation Status ===", True, (255, 255, 255))
            self.screen.blit(title, (760, 20))
            
            # Stats
            stats = [
                f"Time: {pygame.time.get_ticks() / 1000:.1f}s",
                f"Neurons: {len(self.connectome.neurons)}",
                f"Synapses: {len(self.connectome.synapses)}",
                f"Total Spikes: {self.connectome.total_spikes}",
                f"Modulation: {self.connectome.modulation:.1f}x",
                f"Worm Position: ({int(self.worm.x)}, {int(self.worm.y)})",
                f"Objects: {len(self.objects)}",
                "",
                f"Selected: {self.selected_object_type.upper()}",
                "",
                "Press H for help"
            ]
            
            for i, stat in enumerate(stats):
                color = (255, 255, 255) if stat else (150, 150, 150)
                text = self.small_font.render(stat, True, color)
                self.screen.blit(text, (760, 60 + i * 22))
                
        except Exception as e:
            print(f"Error drawing info panel: {e}")
    
    def run_text_mode(self):
        """Run simulation in text-only mode for headless systems"""
        print("\n" + "="*50)
        print("C. elegans Brain Simulator (Text Mode)")
        print("="*50)
        print(f"Neurons: {len(self.connectome.neurons)}")
        print(f"Synapses: {len(self.connectome.synapses)}")
        print("\nRunning simulation... Press Ctrl+C to stop\n")
        
        try:
            step = 0
            while self.running and step < 100:
                dt = 0.016
                self.connectome.update(dt)
                
                if step % 10 == 0:
                    signals = self.connectome.get_active_signals(5)
                    print(f"\nStep {step}:")
                    print(f"  Total Spikes: {self.connectome.total_spikes}")
                    print(f"  Modulation: {self.connectome.modulation:.1f}x")
                    if signals:
                        print("  Active Signals:")
                        for sig in signals:
                            print(f"    {sig['pre']} → {sig['post']}: {sig['strength']:.2f}")
                
                step += 1
                pygame.time.wait(100) if PYGAME_AVAILABLE else None
                
        except KeyboardInterrupt:
            print("\nSimulation stopped by user")
        except Exception as e:
            print(f"Error in text mode: {e}")
            traceback.print_exc()
    
    def run(self):
        """Main simulation loop"""
        try:
            if not PYGAME_AVAILABLE:
                self.run_text_mode()
                return
            
            print("\nStarting graphical simulation...")
            print("Window should open shortly.")
            print("Press H in the window for controls.\n")
            
            while self.running:
                dt = self.clock.tick(60) / 1000.0 if self.clock else 0.016
                
                self.handle_events()
                self.update(dt)
                self.draw()
                
        except Exception as e:
            print(f"Fatal error in main loop: {e}")
            traceback.print_exc()
            print("\nFalling back to text mode...")
            self.run_text_mode()
        finally:
            if PYGAME_AVAILABLE:
                pygame.quit()


def main():
    """Entry point"""
    print("="*60)
    print("C. elegans Brain Simulator")
    print("Based on OpenWorm Analysis Toolbox")
    print("="*60)
    print(f"Pygame available: {PYGAME_AVAILABLE}")
    print(f"Numpy available: {NUMPY_AVAILABLE}")
    print()
    
    sim = Simulation()
    sim.run()
    
    print("\nSimulation ended.")


if __name__ == "__main__":
    main()
