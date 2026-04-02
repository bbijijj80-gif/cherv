# C. elegans Brain Simulator

A neural network simulation of the C. elegans worm brain based on the OpenWorm Analysis Toolbox project.

## Features

- **312 Neurons**: 302 original C. elegans neurons + 10 new engineered neurons (EN1-EN10)
- **7000+ Synaptic Connections**: Including 31 new connections for enhanced neural processing
- **Interactive Control**: Control the worm like a robot using keyboard and mouse
- **Object Manipulation**: Create walls, food, materials, and obstacles
- **Real-time Neural Visualization**: Watch neural signals as bright red dots between neurons
- **Neural Modulation**: Adjust brain modulation from 0.5x to 2.0x
- **Cross-platform**: Works on Windows, Linux, and macOS
- **Error Resilient**: Continues running even when errors occur

## Installation

### Windows

1. Run the VBScript installer:
   ```
   wscript run_installer.vbs
   ```
   
   Or manually run the batch file:
   ```
   installers\install_all.bat
   ```

2. Run the simulation:
   ```
   python c_elegans_brain_sim.py
   ```

### Linux/macOS

1. Install dependencies:
   ```bash
   chmod +x installers/install_all.sh
   ./installers/install_all.sh
   ```

2. Run the simulation:
   ```bash
   python3 c_elegans_brain_sim.py
   ```

### Individual Package Installation

If you prefer to install packages individually:

**Windows:**
- `installers\install_pygame.bat` - Install pygame only
- `installers\install_numpy.bat` - Install numpy only

**Linux/macOS:**
- `installers/install_pygame.sh` - Install pygame only
- `installers/install_numpy.sh` - Install numpy only

## Controls

| Key | Action |
|-----|--------|
| ↑ ↓ ← → | Move worm |
| 1 | Select wall object |
| 2 | Select food object |
| 3 | Select material object |
| 4 | Select obstacle object |
| Left Click | Place object |
| Right Click | Remove object |
| P | Pick up / Drop object |
| M | Change modulation (0.5x - 2.0x) |
| Space | Pause / Resume |
| R | Reset simulation |
| H | Show help |
| Esc | Exit |

## Visual Elements

- **Blue Circle with Eyes**: The worm (C. elegans)
- **Gray Squares**: Walls (solid objects)
- **Green Circles**: Food (can be carried)
- **Yellow Circles**: Materials (can be carried)
- **Orange Circles**: Obstacles (solid objects)
- **Red Dots**: Active neural signals (brightness = signal strength)
- **Right Panel**: Real-time simulation statistics

## Neural Network Details

### New Neurons (EN1-EN10)
- **EN1, EN2**: Sensory neurons
- **EN3, EN4, EN5, EN6**: Interneurons
- **EN7, EN8, EN9**: Motor neurons
- **EN10**: Modulator neuron

### New Connections
31 additional synaptic connections linking new neurons to the existing connectome, enhancing:
- Sensory processing
- Motor control
- Neuromodulation

## How It Works

1. **Neural Simulation**: Each neuron maintains membrane potential and fires action potentials when threshold is reached
2. **Synaptic Transmission**: Signals propagate across chemical and electrical synapses
3. **Modulation**: Global modulation factor affects neuronal excitability and signal strength
4. **Behavior**: Worm movement is influenced by motor neuron activity and user input
5. **Object Interaction**: Physical collisions affect sensory neurons and behavior

## Requirements

- Python 3.7+
- pygame
- numpy (optional, for enhanced math operations)

## Troubleshooting

### Window doesn't open
- Ensure pygame is installed: `pip install pygame`
- On Linux, ensure X11 is running
- On headless systems, the simulator runs in text-only mode

### Simulation crashes
- The simulator is designed to continue running even when errors occur
- Error messages appear at the bottom of the screen
- Check console output for detailed error information

### Poor performance
- Reduce the number of objects in the simulation
- Close other applications
- Update graphics drivers

## Project Structure

```
/workspace/
├── c_elegans_brain_sim.py    # Main simulation
├── run_installer.vbs         # Windows VBScript launcher
├── README.md                 # This file
└── installers/
    ├── install_all.bat       # Windows all-in-one installer
    ├── install_pygame.bat    # Windows pygame installer
    ├── install_numpy.bat     # Windows numpy installer
    ├── install_all.sh        # Linux/Mac all-in-one installer
    ├── install_pygame.sh     # Linux/Mac pygame installer
    └── install_numpy.sh      # Linux/Mac numpy installer
```

## License

Based on OpenWorm Analysis Toolbox. See https://github.com/openworm/open-worm-analysis-toolbox

## Contributing

Feel free to modify and extend the simulation. The code is designed to be educational and easily customizable.
