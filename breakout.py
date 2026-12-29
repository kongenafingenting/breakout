from __future__ import annotations

import time
import tkinter as tk

from breakout_core import BreakoutGame

BACKGROUND = "#101820"
FOREGROUND = "#F5F5F5"
BRICK_COLORS = ("#E76F51", "#F4A261", "#E9C46A", "#2A9D8F", "#457B9D")


class BreakoutApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.game = BreakoutGame()
        self.pressed: set[str] = set()
        self.last_time = time.monotonic()
        self.status_var = tk.StringVar()
        self.root.title("Breakout")
        self.root.configure(bg=BACKGROUND)
        self.root.resizable(False, False)
        tk.Label(
            self.root,
            textvariable=self.status_var,
            bg=BACKGROUND,
            fg=FOREGROUND,
            font=("Helvetica", 14, "bold"),
        ).pack(fill="x", padx=12, pady=(10, 6))
        self.canvas = tk.Canvas(
            self.root,
            width=self.game.WIDTH,
            height=self.game.HEIGHT,
            bg=BACKGROUND,
            highlightthickness=0,
        )
        self.canvas.pack()
        tk.Label(
            self.root,
            text=(
                "Left/Right arrows: move   Space: launch   P: pause   "
                "R: restart   Esc: quit"
            ),
            bg=BACKGROUND,
            fg=FOREGROUND,
            font=("Helvetica", 11),
        ).pack(fill="x", padx=12, pady=(6, 10))
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.root.bind("<FocusOut>", self.on_focus_out)
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.root.focus_set()
        self.render()
        self.root.after(16, self.tick)

    def on_key_press(self, event: tk.Event) -> str:
        key = event.keysym.lower()
        if key in self.pressed:
            return "break"
        self.pressed.add(key)
        if key in ("space", " "):
            self.game.launch()
        elif key == "p":
            self.game.toggle_pause()
        elif key == "r":
            self.game.restart()
        elif key == "escape":
            self.root.destroy()
            return "break"
        self.render()
        return "break"

    def on_key_release(self, event: tk.Event) -> str:
        self.pressed.discard(event.keysym.lower())
        return "break"

    def on_focus_out(self, event: tk.Event) -> None:
        self.pressed.clear()

    def tick(self) -> None:
        now = time.monotonic()
        dt = min(0.05, max(0.0, now - self.last_time))
        self.last_time = now
        direction = int("right" in self.pressed) - int("left" in self.pressed)
        self.game.update(dt, direction)
        self.render()
        self.root.after(16, self.tick)

    def render(self) -> None:
        self.status_var.set(
            f"Score: {self.game.score}   Lives: {self.game.lives}   Level: {self.game.level}"
        )
        self.canvas.delete("all")
        for brick in self.game.bricks:
            if brick.alive:
                self.canvas.create_rectangle(
                    brick.x,
                    brick.y,
                    brick.x + brick.width,
                    brick.y + brick.height,
                    fill=BRICK_COLORS[brick.row % len(BRICK_COLORS)],
                    outline=BACKGROUND,
                )
        self.canvas.create_rectangle(
            self.game.paddle_left,
            self.game.PADDLE_Y,
            self.game.paddle_right,
            self.game.PADDLE_Y + self.game.PADDLE_HEIGHT,
            fill=FOREGROUND,
            outline="",
        )
        radius = self.game.BALL_RADIUS
        self.canvas.create_oval(
            self.game.ball_x - radius,
            self.game.ball_y - radius,
            self.game.ball_x + radius,
            self.game.ball_y + radius,
            fill=FOREGROUND,
            outline="",
        )
        messages = {
            "ready": "Press Space to launch",
            "paused": "Paused - press P to resume",
            "level_complete": "Level complete - press Space for the next level",
            "game_over": "Game over - press R to restart",
        }
        message = messages.get(self.game.state)
        if message:
            self.canvas.create_text(
                self.game.WIDTH / 2,
                self.game.HEIGHT / 2,
                text=message,
                fill=FOREGROUND,
                font=("Helvetica", 24, "bold"),
            )


def main() -> None:
    root = tk.Tk()
    BreakoutApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
