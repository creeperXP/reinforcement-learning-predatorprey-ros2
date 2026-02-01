"""
State: 2 variables -> 8 states for fast learning.
  dist_bin: Near (<3), Far (>=3) to closest target
  angle_bin: Front, Left, Right, Back (4 bins) to closest target
"""

import math


def relative_angle(own_theta: float, dx: float, dy: float) -> float:
    """Angle from own heading to (dx, dy). Returns in [-pi, pi]."""
    to_target = math.atan2(dy, dx)
    rel = to_target - own_theta
    while rel > math.pi:
        rel -= 2 * math.pi
    while rel < -math.pi:
        rel += 2 * math.pi
    return rel


def dist_bin_2(d: float) -> int:
    """0=Near (<3), 1=Far (>=3)."""
    return 0 if d < 3.0 else 1


def angle_bin_4(rel_angle: float) -> int:
    """0=Front, 1=Left, 2=Right, 3=Back."""
    if -math.pi / 4 <= rel_angle < math.pi / 4:
        return 0
    if math.pi / 4 <= rel_angle < 3 * math.pi / 4:
        return 1
    if -3 * math.pi / 4 <= rel_angle < -math.pi / 4:
        return 2
    return 3


def state_hash(dist_bin: int, angle_bin: int) -> int:
    """Single integer state: 2 * 4 = 8 states. dist_bin in [0,1], angle_bin in [0,3]."""
    return dist_bin + 2 * angle_bin


def get_observations_predator(
    poses: dict,
    predator_names: list,
    prey_names: list,
    active_prey: set,
) -> dict:
    """State for each predator: dist_bin + angle_bin to nearest prey."""
    out = {}
    for name in predator_names:
        pose = poses.get(name)
        if pose is None:
            continue
        x, y, theta = pose.x, pose.y, pose.theta
        near_d = 999.0
        near_angle = 0.0
        for pname in active_prey:
            p = poses.get(pname)
            if p is None:
                continue
            dx = p.x - x
            dy = p.y - y
            d = math.hypot(dx, dy)
            if d < near_d:
                near_d = d
                near_angle = relative_angle(theta, dx, dy)
        if near_d > 998:
            near_d = 5.0
            near_angle = 0.0
        d_bin = dist_bin_2(near_d)
        a_bin = angle_bin_4(near_angle)
        out[name] = state_hash(d_bin, a_bin)
    return out


def get_observations_prey(
    poses: dict,
    prey_names: list,
    active_prey: set,
    predator_names: list,
) -> dict:
    """State for each active prey: dist_bin + angle_bin to nearest predator."""
    out = {}
    for name in prey_names:
        if name not in active_prey:
            continue
        pose = poses.get(name)
        if pose is None:
            continue
        x, y, theta = pose.x, pose.y, pose.theta
        near_d = 999.0
        near_angle = 0.0
        for pname in predator_names:
            p = poses.get(pname)
            if p is None:
                continue
            dx = p.x - x
            dy = p.y - y
            d = math.hypot(dx, dy)
            if d < near_d:
                near_d = d
                near_angle = relative_angle(theta, dx, dy)
        if near_d > 998:
            near_d = 5.0
            near_angle = 0.0
        d_bin = dist_bin_2(near_d)
        a_bin = angle_bin_4(near_angle)
        out[name] = state_hash(d_bin, a_bin)
    return out
