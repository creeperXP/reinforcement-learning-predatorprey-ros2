"""
Dot view and scoreboard: red=predator, blue=prey.
"""

import time

from .constants import WORLD_WIDTH, WORLD_HEIGHT, MAX_STEPS_PER_EPISODE


class DotView:
    def __init__(self, enabled: bool = True):
        self._root = None
        self._canvas = None
        self._score_label = None
        self._enabled = enabled
        self._episode_start_time = time.time()
        if enabled:
            self._create_window()

    def _create_window(self):
        try:
            import tkinter as tk
            self._root = tk.Tk()
            self._root.wm_title("Predator-Prey RL — Red=Predator, Blue=Prey")
            self._root.geometry("360x400")
            self._root.resizable(True, True)
            self._score_label = tk.Label(
                self._root,
                text="Episode 0 | Step 0 | Time 0.0s | Catches 0/0",
                font=("Helvetica", 11),
                fg="#333",
            )
            self._score_label.pack(pady=4)
            self._canvas = tk.Canvas(self._root, width=330, height=330, bg="#f0f0f0")
            self._canvas.pack(padx=8, pady=4)
            self._root.update()
        except Exception:
            self._enabled = False

    def reset_episode_timer(self):
        self._episode_start_time = time.time()

    def update(
        self,
        poses: dict,
        predator_names: list,
        prey_names: list,
        active_prey: set,
        episode_count: int,
        step_count: int,
        episode_catches: int,
        episode_total_prey: int,
        episode_rewards_predator: dict,
        episode_rewards_prey: dict,
    ):
        if not self._enabled or self._root is None or self._canvas is None:
            return
        try:
            if not self._root.winfo_exists():
                return
        except Exception:
            return
        pad, size = 20, 290

        def to_canvas(x: float, y: float):
            cx = pad + (x / WORLD_WIDTH) * size
            cy = pad + (1.0 - y / WORLD_HEIGHT) * size
            return cx, cy

        self._canvas.delete("all")
        for name in predator_names:
            p = poses.get(name)
            if p is None:
                continue
            cx, cy = to_canvas(p.x, p.y)
            self._canvas.create_oval(cx - 8, cy - 8, cx + 8, cy + 8, fill="#e00", outline="#a00")
        for name in prey_names:
            if name not in active_prey:
                continue
            p = poses.get(name)
            if p is None:
                continue
            cx, cy = to_canvas(p.x, p.y)
            self._canvas.create_oval(cx - 8, cy - 8, cx + 8, cy + 8, fill="#06c", outline="#04a")
        elapsed = time.time() - self._episode_start_time
        total_pred_r = sum(sum(episode_rewards_predator.get(n, [])) for n in predator_names)
        total_prey_r = sum(sum(episode_rewards_prey.get(n, [])) for n in prey_names)
        txt = (
            f"Episode {episode_count} | Step {step_count}/{MAX_STEPS_PER_EPISODE} | "
            f"Time {elapsed:.1f}s | Catches {episode_catches}/{episode_total_prey} | "
            f"Pred Σr={total_pred_r:.0f} Prey Σr={total_prey_r:.0f}"
        )
        if self._score_label:
            self._score_label.config(text=txt)
        self._root.update_idletasks()
        self._root.update()

    def destroy(self):
        if self._root is not None:
            try:
                self._root.destroy()
            except Exception:
                pass
            self._root = None

    @property
    def root(self):
        return self._root

    @property
    def enabled(self):
        return self._enabled
