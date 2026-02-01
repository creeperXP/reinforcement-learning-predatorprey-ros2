# Predator–Prey Reinforcement Learning with Turtlesim & Tkinter Visualization

A ROS 2 reinforcement learning environment where **predators** (red turtles) learn to chase and catch **prey** (blue turtles), and prey learn to flee. Uses shared Q-learning: all predators share one Q-table and all prey share another, so agents of the same type learn from each other’s experience.

## Requirements

- ROS 2 (tested with Jazzy)
- `turtlesim`
- Python 3.8+

## Build and run

From your ROS 2 workspace:

```bash
cd ~/ros2_ws
colcon build --packages-select turtlesim_rl
source install/setup.bash
ros2 launch turtlesim_rl predator_prey.launch.py
```

Optional launch arguments:

```bash
ros2 launch turtlesim_rl predator_prey.launch.py num_predators:=3 num_prey:=4 
```

| Argument          | Default | Description                    |
|-------------------|---------|--------------------------------|
| `num_predators`   | 2       | Number of predator turtles     |
| `num_prey`        | 3       | Number of prey turtles         |
| `show_dot_view`   | true    | Show tkinter grid + scoreboard  |

## How it works

- **State:** Each agent observes a discrete state: distance bin (Near / Far) and angle bin (Front / Left / Right / Back) to the nearest target (prey for predators, predator for prey). That gives 8 states per agent.
- **Actions:** Stop, Forward, Backward, Turn left, Turn right (5 actions). At walls, the node substitutes safe escape actions so turtles don’t get stuck.
- **Rewards:**
  - Predators: +200 for catching prey; shaping reward only when **facing** the prey and moving toward it; small penalty when facing away but moving toward prey (backing).
  - Prey: survival bonus per step; shaping for moving **away** from the nearest predator; explicit penalty when moving toward the predator.
- **Episodes:** An episode ends when all prey are captured. Then turtles are respawned (predators on the left, prey on the right) and a new episode starts.
- **Learning:** Shared Q-tables per type, delayed Q-update at the start of the next step so `s_next` and rewards match the real transition. After applying twists, the node spins for one step so the next observation reflects the action taken.

## Package layout

```
turtlesim_rl/
├── launch/
│   └── predator_prey.launch.py   # Starts turtlesim + env_node
├── turtlesim_rl/
│   ├── constants.py              # World size, rewards, Q-learning params
│   ├── env_node.py               # Main env: spawn, step, rewards, Q-updates
│   ├── state.py                  # Discrete state (dist + angle bins)
│   ├── rewards.py                # Catch, caught, shaping, penalties
│   ├── qlearning.py              # Shared Q-tables, epsilon-greedy, updates
│   ├── obstacle_physics.py       # Wall checks, safe actions, twist mapping
│   └── dot_view.py               # Optional tkinter grid + scoreboard
├── package.xml
├── setup.py
└── README.md
```

## License

Apache-2.0
