"""
Wall physics: ALWAYS escape when at wall—never return STOP so turtle never gets stuck.
Turn and backward are always allowed; when forward would hit wall, substitute escape (backward or turn).
"""

import math

from .constants import (
    WORLD_WIDTH,
    WORLD_HEIGHT,
    WALL_MARGIN,
    LINEAR_VEL,
    ANGULAR_VEL,
    STEP_DT,
)

ACTION_STOP, ACTION_FORWARD, ACTION_BACKWARD, ACTION_TURN_LEFT, ACTION_TURN_RIGHT = 0, 1, 2, 3, 4


def _next_pose_forward(x: float, y: float, theta: float) -> tuple[float, float]:
    """Position after one step of forward motion."""
    dt = STEP_DT
    return x + LINEAR_VEL * math.cos(theta) * dt, y + LINEAR_VEL * math.sin(theta) * dt


def _next_pose_backward(x: float, y: float, theta: float) -> tuple[float, float]:
    """Position after one step of backward motion."""
    dt = STEP_DT
    return x - LINEAR_VEL * math.cos(theta) * dt, y - LINEAR_VEL * math.sin(theta) * dt


def _in_wall(nx: float, ny: float) -> bool:
    """True if (nx, ny) is inside wall margin."""
    if nx < WALL_MARGIN or nx > WORLD_WIDTH - WALL_MARGIN:
        return True
    if ny < WALL_MARGIN or ny > WORLD_HEIGHT - WALL_MARGIN:
        return True
    return False


def _at_wall(x: float, y: float) -> bool:
    """True if current position is in the wall zone (turtle is stuck at wall)."""
    return _in_wall(x, y)


def _forward_would_hit_wall(x: float, y: float, theta: float) -> bool:
    return _in_wall(*_next_pose_forward(x, y, theta))


def _backward_would_hit_wall(x: float, y: float, theta: float) -> bool:
    return _in_wall(*_next_pose_backward(x, y, theta))


def action_to_twist(action: int) -> tuple[float, float]:
    """Map action index to (linear.x, angular.z)."""
    if action == ACTION_STOP:
        return 0.0, 0.0
    if action == ACTION_FORWARD:
        return LINEAR_VEL, 0.0
    if action == ACTION_BACKWARD:
        return -LINEAR_VEL, 0.0
    if action == ACTION_TURN_LEFT:
        return 0.0, ANGULAR_VEL
    return 0.0, -ANGULAR_VEL


def _escape_action(x: float, y: float, theta: float) -> int:
    """
    Return FORWARD or BACKWARD so the turtle actually MOVES toward the interior.
    Pick the linear direction that points toward center—never just turn (which only spins).
    """
    # Desired direction: toward interior (away from nearest wall)
    want_dx = 0.0
    want_dy = 0.0
    if x < WALL_MARGIN:
        want_dx = 1.0  # move right
    elif x > WORLD_WIDTH - WALL_MARGIN:
        want_dx = -1.0  # move left
    if y < WALL_MARGIN:
        want_dy = 1.0  # move up
    elif y > WORLD_HEIGHT - WALL_MARGIN:
        want_dy = -1.0  # move down
    if want_dx == 0 and want_dy == 0:
        return ACTION_TURN_LEFT  # already inside (shouldn't happen when at wall)

    # Forward direction = (cos(theta), sin(theta)), backward = (-cos, -sin)
    forward_dot = want_dx * math.cos(theta) + want_dy * math.sin(theta)
    # Prefer the linear action that moves toward interior; only turn if both go into wall
    if forward_dot > 0:
        # Forward moves toward interior—use it (even if one step stays in margin)
        return ACTION_FORWARD
    if forward_dot < 0:
        # Backward moves toward interior
        return ACTION_BACKWARD
    # forward_dot == 0: facing parallel to wall, turn to face inward
    return ACTION_TURN_LEFT


def get_safe_action(name: str, action: int, poses: dict) -> int:
    """
    When the turtle is AT the wall, ALWAYS return an escape action (backward or turn)—
    never return STOP so it never gets stuck. Otherwise only substitute FORWARD/BACKWARD
    when they would hit the wall.
    """
    pose = poses.get(name)
    if pose is None:
        return action
    x, y, theta = pose.x, pose.y, pose.theta

    # CRITICAL: If currently in wall zone, always escape—ignore chosen action (including STOP)
    if _at_wall(x, y):
        return _escape_action(x, y, theta)

    if action == ACTION_TURN_LEFT or action == ACTION_TURN_RIGHT:
        return action

    if action == ACTION_FORWARD:
        if _forward_would_hit_wall(x, y, theta):
            return _escape_action(x, y, theta)
        return action

    if action == ACTION_BACKWARD:
        if _backward_would_hit_wall(x, y, theta):
            return ACTION_TURN_LEFT
        return action

    return action


def is_forward_blocked(name: str, poses: dict) -> bool:
    """True if FORWARD would hit the wall (used for reward shaping)."""
    pose = poses.get(name)
    if pose is None:
        return False
    return _forward_would_hit_wall(pose.x, pose.y, pose.theta)


def is_at_wall(name: str, poses: dict) -> bool:
    """True if this agent's current position is in the wall zone (stuck at wall)."""
    pose = poses.get(name)
    if pose is None:
        return False
    return _at_wall(pose.x, pose.y)
