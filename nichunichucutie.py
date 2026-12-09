import math
import random
import tkinter as tk

# --- Pastel Romantic Palette ---
BG_COLOR = "#FFF0F5"  # Lavender blush
CARD_BG = "#FFFFFF"
PINK_DARK = "#FF4D8D"
PINK_SOFT = "#FF85B3"
PINK_PALE = "#FFC2D9"
TEXT_COLOR = "#5C162E"
ACCENT_GOLD = "#FFB703"

WINDOW_WIDTH = 520
WINDOW_HEIGHT = 640
TARGET_HEARTS = 10


class FloatingHeart:

  def __init__(self, canvas, x=None, y=None, speed=None, size=None, color=None):
    self.canvas = canvas
    self.x = x if x is not None else random.randint(30, WINDOW_WIDTH - 30)
    self.y = y if y is not None else random.randint(80, WINDOW_HEIGHT + 40)
    self.speed = speed if speed is not None else random.uniform(1.0, 2.2)
    self.size = size if size is not None else random.uniform(10, 18)
    self.color = (
        color
        if color is not None
        else random.choice([PINK_SOFT, PINK_PALE, "#FF9EBB", "#FFD6E5"])
    )
    self.phase = random.uniform(0, math.tau)
    self.drift = random.uniform(0.6, 1.5)
    self.item = self.canvas.create_text(
        self.x,
        self.y,
        text="♥",
        fill=self.color,
        font=("Helvetica", int(self.size), "bold"),
    )

  def update(self, tick):
    self.y -= self.speed
    self.x += math.sin(tick * 0.04 + self.phase) * self.drift * 0.35
    pulse = 1.0 + 0.14 * math.sin(tick * 0.08 + self.phase)
    current_font_size = max(8, int(self.size * pulse))
    self.canvas.itemconfig(self.item, font=("Helvetica", current_font_size, "bold"))
    self.canvas.coords(self.item, self.x, self.y)

    if self.y < -30:
      self.y = WINDOW_HEIGHT + 25
      self.x = random.randint(30, WINDOW_WIDTH - 30)


class CatchableHeart:

  def __init__(self, canvas):
    self.canvas = canvas
    self.x = random.randint(65, WINDOW_WIDTH - 65)
    self.y = random.randint(150, WINDOW_HEIGHT - 120)
    self.radius = 26
    self.age = 0
    self.max_age = 155  # Frames before disappearing and respawning elsewhere
    self.color = random.choice(["#FF3377", "#FF5C93", "#E63973"])

    # Soft halo + crisp heart
    self.halo = self.canvas.create_oval(
        self.x - self.radius - 6,
        self.y - self.radius - 6,
        self.x + self.radius + 6,
        self.y + self.radius + 6,
        fill="#FFE3EE",
        outline="",
    )
    self.text = self.canvas.create_text(
        self.x,
        self.y,
        text="❤",
        fill=self.color,
        font=("Helvetica", 34, "bold"),
    )

  def update(self):
    self.age += 1
    beat = 1.0 + 0.12 * math.sin(self.age * 0.18)
    font_sz = int(34 * beat)
    r = self.radius * beat

    self.canvas.itemconfig(self.text, font=("Helvetica", font_sz, "bold"))
    self.canvas.coords(self.text, self.x, self.y)
    self.canvas.coords(
        self.halo, self.x - r - 5, self.y - r - 5, self.x + r + 5, self.y + r + 5
    )

    if self.age >= self.max_age:
      self.relocate()

  def relocate(self):
    self.age = 0
    self.x = random.randint(65, WINDOW_WIDTH - 65)
    self.y = random.randint(150, WINDOW_HEIGHT - 120)

  def contains_point(self, px, py):
    dist = math.hypot(px - self.x, py - self.y)
    return dist <= self.radius + 14

  def destroy(self):
    self.canvas.delete(self.halo)
    self.canvas.delete(self.text)


class SparkleBurst:

  def __init__(self, canvas, x, y):
    self.canvas = canvas
    self.particles = []
    symbols = ["✦", "♥", "♡", "✧"]
    colors = [PINK_DARK, PINK_SOFT, ACCENT_GOLD, "#FF70A6"]

    for i in range(8):
      angle = (math.tau / 8) * i + random.uniform(-0.2, 0.2)
      speed = random.uniform(2.0, 4.5)
      vx = math.cos(angle) * speed
      vy = math.sin(angle) * speed
      item = canvas.create_text(
          x,
          y,
          text=random.choice(symbols),
          fill=random.choice(colors),
          font=("Helvetica", random.randint(12, 17), "bold"),
      )
      self.particles.append([item, x, y, vx, vy])
    self.life = 22

  def update(self):
    self.life -= 1
    for p in self.particles:
      p[1] += p[3]
      p[2] += p[4]
      p[3] *= 0.94
      p[4] *= 0.94
      self.canvas.coords(p[0], p[1], p[2])
    if self.life <= 0:
      for p in self.particles:
        self.canvas.delete(p[0])
      return False
    return True


class CuteLoveGame:

  def __init__(self, root):
    self.root = root
    self.root.title("Little Heart Catcher ♡")
    self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    self.root.resizable(False, False)

    self.canvas = tk.Canvas(
        root,
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
        bg=BG_COLOR,
        highlightthickness=0,
    )
    self.canvas.pack(fill="both", expand=True)

    self.tick = 0
    self.score = 0
    self.state = "start"  # "start", "playing", "won"
    self.bg_hearts = [FloatingHeart(self.canvas) for _ in range(22)]
    self.bursts = []
    self.target_heart = None
    self.ui_items = []
    self.final_heart_item = None

    self.canvas.bind("<Button-1>", self.on_click)
    self.show_start_screen()
    self.animate()

  def clear_ui(self):
    for item in self.ui_items:
      self.canvas.delete(item)
    self.ui_items.clear()

    if self.target_heart:
      self.target_heart.destroy()
      self.target_heart = None

    if self.final_heart_item:
      self.canvas.delete(self.final_heart_item)
      self.final_heart_item = None

  def show_start_screen(self):
    self.clear_ui()
    self.state = "start"
    self.score = 0

    card = self.canvas.create_rectangle(
        55,
        150,
        WINDOW_WIDTH - 55,
        460,
        fill=CARD_BG,
        outline=PINK_PALE,
        width=3,
    )
    emblem = self.canvas.create_text(
        WINDOW_WIDTH // 2,
        215,
        text="♡",
        fill=PINK_DARK,
        font=("Helvetica", 52, "bold"),
    )
    title = self.canvas.create_text(
        WINDOW_WIDTH // 2,
        280,
        text="Catch the Little Hearts",
        fill=TEXT_COLOR,
        font=("Helvetica", 22, "bold"),
    )
    subtitle = self.canvas.create_text(
        WINDOW_WIDTH // 2,
        328,
        text=(
            f"Tap {TARGET_HEARTS} pulsing hearts to unlock\n a special surprise"
            " message!"
        ),
        fill="#8A3B56",
        font=("Helvetica", 13),
        justify="center",
    )

    btn_bg = self.canvas.create_rectangle(
        WINDOW_WIDTH // 2 - 95,
        380,
        WINDOW_WIDTH // 2 + 95,
        428,
        fill=PINK_DARK,
        outline="",
    )
    btn_txt = self.canvas.create_text(
        WINDOW_WIDTH // 2,
        404,
        text="Start Game ♥",
        fill="white",
        font=("Helvetica", 14, "bold"),
    )

    self.ui_items.extend([card, emblem, title, subtitle, btn_bg, btn_txt])
    self.start_btn_coords = (
        WINDOW_WIDTH // 2 - 95,
        380,
        WINDOW_WIDTH // 2 + 95,
        428,
    )

  def start_game(self):
    self.clear_ui()
    self.state = "playing"
    self.score = 0

    # Top HUD bar
    hud_bg = self.canvas.create_rectangle(
        35, 24, WINDOW_WIDTH - 35, 84, fill=CARD_BG, outline=PINK_PALE, width=2
    )
    self.score_text = self.canvas.create_text(
        70,
        54,
        text=f"Hearts: {self.score} / {TARGET_HEARTS}",
        fill=TEXT_COLOR,
        font=("Helvetica", 15, "bold"),
        anchor="w",
    )
    hint_text = self.canvas.create_text(
        WINDOW_WIDTH - 55,
        54,
        text="Tap the ♥!",
        fill=PINK_DARK,
        font=("Helvetica", 13, "bold"),
        anchor="e",
    )

    # Progress bar track & fill
    bar_x1, bar_y1, bar_x2, bar_y2 = 65, 98, WINDOW_WIDTH - 65, 114
    bar_bg = self.canvas.create_rectangle(
        bar_x1, bar_y1, bar_x2, bar_y2, fill="#FFE3EE", outline=PINK_PALE, width=1
    )
    self.bar_fill = self.canvas.create_rectangle(
        bar_x1, bar_y1, bar_x1, bar_y2, fill=PINK_DARK, outline=""
    )
    self.bar_bounds = (bar_x1, bar_y1, bar_x2, bar_y2)

    self.ui_items.extend([hud_bg, self.score_text, hint_text, bar_bg, self.bar_fill])
    self.target_heart = CatchableHeart(self.canvas)

  def update_progress_bar(self):
    x1, y1, x2, y2 = self.bar_bounds
    ratio = min(1.0, self.score / TARGET_HEARTS)
    new_x2 = x1 + (x2 - x1) * ratio
    self.canvas.coords(self.bar_fill, x1, y1, new_x2, y2)

  def show_end_screen(self):
    self.clear_ui()
    self.state = "won"

    # Celebration bursts around the center
    for _ in range(5):
      bx = random.randint(110, WINDOW_WIDTH - 110)
      by = random.randint(150, WINDOW_HEIGHT - 180)
      self.bursts.append(SparkleBurst(self.canvas, bx, by))

    card = self.canvas.create_rectangle(
        45,
        125,
        WINDOW_WIDTH - 45,
        515,
        fill=CARD_BG,
        outline=PINK_DARK,
        width=3,
    )

    self.final_heart_item = self.canvas.create_text(
        WINDOW_WIDTH // 2,
        205,
        text="💖",
        fill=PINK_DARK,
        font=("Helvetica", 58),
    )

    msg_main = self.canvas.create_text(
        WINDOW_WIDTH // 2,
        295,
        text="I love you heheh mwahhh",
        fill=PINK_DARK,
        font=("Helvetica", 22, "bold"),
    )

    msg_sub = self.canvas.create_text(
        WINDOW_WIDTH // 2,
        350,
        text="You caught every single heart! ♡",
        fill=TEXT_COLOR,
        font=("Helvetica", 13),
    )

    replay_bg = self.canvas.create_rectangle(
        WINDOW_WIDTH // 2 - 90,
        415,
        WINDOW_WIDTH // 2 + 90,
        463,
        fill=PINK_SOFT,
        outline="",
    )
    replay_txt = self.canvas.create_text(
        WINDOW_WIDTH // 2,
        439,
        text="Play Again ♡",
        fill="white",
        font=("Helvetica", 13, "bold"),
    )

    self.ui_items.extend([card, msg_main, msg_sub, replay_bg, replay_txt])
    self.replay_btn_coords = (
        WINDOW_WIDTH // 2 - 90,
        415,
        WINDOW_WIDTH // 2 + 90,
        463,
    )

  def on_click(self, event):
    x, y = event.x, event.y

    if self.state == "start":
      x1, y1, x2, y2 = self.start_btn_coords
      if x1 <= x <= x2 and y1 <= y <= y2:
        self.bursts.append(SparkleBurst(self.canvas, x, y))
        self.start_game()

    elif self.state == "playing" and self.target_heart:
      if self.target_heart.contains_point(x, y):
        self.score += 1
        self.bursts.append(
            SparkleBurst(self.canvas, self.target_heart.x, self.target_heart.y)
        )
        self.canvas.itemconfig(
            self.score_text, text=f"Hearts: {self.score} / {TARGET_HEARTS}"
        )
        self.update_progress_bar()

        if self.score >= TARGET_HEARTS:
          self.root.after(260, self.show_end_screen)
          self.target_heart.destroy()
          self.target_heart = None
        else:
          self.target_heart.relocate()

    elif self.state == "won":
      x1, y1, x2, y2 = self.replay_btn_coords
      if x1 <= x <= x2 and y1 <= y <= y2:
        self.bursts.append(SparkleBurst(self.canvas, x, y))
        self.start_game()

  def animate(self):
    self.tick += 1

    # Always animate gentle floating & pulsing background hearts
    for h in self.bg_hearts:
      h.update(self.tick)

    # Animate target heart during gameplay
    if self.state == "playing" and self.target_heart:
      self.target_heart.update()

    # Pulse the final heart on the victory screen
    if self.state == "won" and self.final_heart_item:
      beat = 1.0 + 0.14 * math.sin(self.tick * 0.12)
      self.canvas.itemconfig(
          self.final_heart_item, font=("Helvetica", int(58 * beat))
      )
      if self.tick % 38 == 0:
        bx = random.randint(85, WINDOW_WIDTH - 85)
        by = random.randint(145, WINDOW_HEIGHT - 160)
        self.bursts.append(SparkleBurst(self.canvas, bx, by))

    # Update sparkle bursts
    self.bursts = [b for b in self.bursts if b.update()]

    self.root.after(16, self.animate)  # ~60 FPS


if __name__ == "__main__":
  root = tk.Tk()
  app = CuteLoveGame(root)
  root.mainloop()
