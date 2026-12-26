"""RoverLab interactive desktop demo."""

import json
from pathlib import Path
from datetime import datetime
import pygame as pg
from engine import Mission, W, H, SCENES, POLICIES


def xy(p):
    return 25 + 10 * (p % W), 85 + 10 * (p // W)


class App:
    def __init__(self):
        pg.display.init()
        pg.font.init()
        self.screen = pg.display.set_mode((1020, 620))
        pg.display.set_caption("RoverLab | Autonomous exploration")
        self.font = pg.font.Font(None, 24)
        self.title = pg.font.Font(None, 36)
        self.reveal = self.rays = True
        self.buttons = [pg.Rect(760, 155 + i * 55, 240, 43) for i in range(8)]
        self.reset(0, False)
        for _ in range(38):
            self.m.step()

    def reset(self, scene, nearest):
        self.m = Mission(scene, nearest)
        self.running = False
        self.message = ""

    def action(self, i):
        m = self.m
        if i == 0:
            self.reset((m.scene + 1) % len(SCENES), m.nearest)
        elif i == 1:
            self.reset(m.scene, not m.nearest)
        elif i == 2:
            if not m.route:
                self.reset(m.scene, m.nearest)
            self.running = not self.running
            self.next_step = pg.time.get_ticks()
        elif i == 3:
            self.running = False
            m.step()
        elif i == 4:
            self.reset(m.scene, m.nearest)
        elif i == 5:
            self.reveal = not self.reveal
        elif i == 6:
            self.rays = not self.rays
        elif i == 7:
            path = Path(datetime.now().strftime("mission-%Y%m%d-%H%M%S-%f.json"))
            try:
                path.write_text(json.dumps(m.export()), encoding="utf8")
                self.message = f"Saved {path}"
            except OSError:
                self.message = "Cannot save in this folder"

    def tick(self, now):
        if self.running and now >= self.next_step:
            self.m.step()
            self.running = bool(self.m.route)
            self.next_step = now + 90

    def text(self, label, x, y, color="#eef6ef", large=False):
        self.screen.blit(
            (self.title if large else self.font).render(label, True, color), (x, y)
        )

    def draw(self):
        s, m = self.screen, self.m
        s.fill("#102427")
        self.text("RoverLab   /   Autonomous exploration", 20, 24, large=True)
        self.text(
            self.message or "18 x 12 m    /    360 beams    /    0.25 m per cell",
            20,
            56,
            "#91d6c0",
        )
        for p, v in enumerate(m.grid):
            x, y = xy(p)
            color = (
                "#45585e" if self.reveal and m.truth[p] else "#152e33",
                "#265454",
                "#edf4ec",
            )[v]
            s.fill(color, (x - 5, y - 5, 10, 10))
        if self.rays:
            for p in m.ends[::4]:
                pg.draw.aaline(s, "#549d92", xy(m.p), xy(p))
        if len(m.track) > 1:
            pg.draw.lines(s, "#80f6cd", False, list(map(xy, m.track)), 3)
        for p in m.route:
            pg.draw.circle(s, "#ffc569", xy(p), 3)
        for radius, color in [(11, "white"), (8, "#102427"), (4, "#80f6cd")]:
            pg.draw.circle(s, color, xy(m.p), radius)
        for i, (label, color) in enumerate(
            [
                ("Free", "#367775"),
                ("Wall", "#edf4ec"),
                ("Travelled", "#80f6cd"),
                ("Plan", "#ffc569"),
                ("Hidden wall", "#45585e"),
            ]
        ):
            pg.draw.circle(s, color, (30 + i * 140, 588), 7)
            self.text(label, 44 + i * 140, 580)
        self.text(
            "Exploring" if self.running else "Paused" if m.route else "Finished",
            760,
            24,
            "#80f6cd",
        )
        self.text(f"{m.coverage:.1f}% mapped", 760, 54, large=True)
        self.text(f"{m.distance:g} m travelled", 760, 92)
        s.fill("#265454", (760, 125, 240, 6))
        s.fill("#80f6cd", (760, 125, int(2.4 * m.coverage), 6))
        labels = [
            SCENES[m.scene] + "   >",
            POLICIES[m.nearest] + "   >",
            "Pause" if self.running else "Run" if m.route else "Replay",
            "Step",
            "Reset",
            "Reveal layout   " + ("ON" if self.reveal else "OFF"),
            "Rays   " + ("ON" if self.rays else "OFF"),
            "Export mission JSON",
        ]
        for i, (rect, label) in enumerate(zip(self.buttons, labels)):
            pg.draw.rect(
                s,
                (
                    "#80f6cd"
                    if i == 2
                    else (
                        "#265454"
                        if rect.collidepoint(pg.mouse.get_pos())
                        else "#1c393e"
                    )
                ),
                rect,
                border_radius=8,
            )
            self.text(label, rect.x + 14, rect.y + 13, "#102427" if i == 2 else "white")
        pg.display.flip()

    def run(self):
        clock = pg.time.Clock()
        while True:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    return
                if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    for i, rect in enumerate(self.buttons):
                        if rect.collidepoint(event.pos):
                            self.action(i)
            self.tick(pg.time.get_ticks())
            self.draw()
            clock.tick(30)


if __name__ == "__main__":
    App().run()
    pg.quit()
