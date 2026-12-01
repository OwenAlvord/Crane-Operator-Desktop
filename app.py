"""A small Tkinter crane-operator game; it is not real-world operating guidance."""

import time
import tkinter as tk
from tkinter import ttk


LOAD_CHART = (
    (50, 20_000),
    (75, 13_000),
    (100, 9_000),
    (125, 7_000),
    (150, 5_500),
)
PICKUP_RADIUS = 50
EMPTY_HOOK_MAX = 160
CARRIED_LOAD_MAX = 150
LOADS = (
    {"name": "Load A", "weight": 8_000, "target": 95},
    {"name": "Load B", "weight": 12_000, "target": 75},
    {"name": "Load C", "weight": 14_000, "target": 35},
)


def capacity_for_radius(radius):
    """Return the chart row and capacity using conservative upward lookup."""
    for chart_radius, capacity in LOAD_CHART:
        if radius <= chart_radius:
            return chart_radius, capacity
    return None, None


def capacity_status(radius, weight):
    """Return a short status code and chart capacity for a load at a radius."""
    _, capacity = capacity_for_radius(radius)
    if capacity is None:
        return "outside", None
    if weight > capacity:
        return "overload", capacity
    if weight >= capacity * 0.90:
        return "warning", capacity
    return "safe", capacity


def precision_bonus(distance):
    if distance <= 2:
        return 50
    if distance <= 5:
        return 25
    return 0


def within_delivery_zone(distance):
    return distance <= 10


def delivery_points(distance):
    if not within_delivery_zone(distance):
        return None
    return 100 + precision_bonus(distance)


def wind_displacement(strength, elapsed):
    return max(0.0, strength * elapsed)


class CraneSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("Crane Operator Desktop Simulator")
        self.root.geometry("1220x760")
        self.root.minsize(1000, 660)
        self.root.configure(bg="#edf3f7")

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#edf3f7")
        self.style.configure("TLabel", background="#edf3f7", foreground="#17324d")
        self.style.configure("Title.TLabel", font=("Segoe UI", 21, "bold"))
        self.style.configure("Subtitle.TLabel", foreground="#536b7d")
        self.style.configure("Section.TLabelframe", background="#edf3f7")
        self.style.configure("Section.TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        self.style.configure("Readout.TLabel", font=("Segoe UI", 10))
        self.style.configure("Value.TLabel", font=("Segoe UI", 11, "bold"))
        self.style.configure("Good.TLabel", foreground="#176b3a", font=("Segoe UI", 10, "bold"))
        self.style.configure("Warning.TLabel", foreground="#9a5a00", font=("Segoe UI", 10, "bold"))
        self.style.configure("Bad.TLabel", foreground="#a52a2a", font=("Segoe UI", 10, "bold"))
        self.style.configure("Feedback.TLabel", font=("Segoe UI", 10), wraplength=275)

        self.hook_radius = float(PICKUP_RADIUS)
        self.wind_var = tk.StringVar(value="0")
        self.wind_strength = 0.0
        self.started_at = None
        self.pickup_at = None
        self.finished_at = None
        self.round_started = False
        self.round_complete = False
        self.current_index = 0
        self.carrying = False
        self.score = 0
        self.feedback = "Choose a wind setting, then press Start."
        self._build_interface()
        self._bind_controls()
        self.root.after(200, self._tick)

    def _build_interface(self):
        outer = ttk.Frame(self.root, padding=14)
        outer.grid(row=0, column=0, sticky="nsew")
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)
        outer.rowconfigure(1, weight=1)
        outer.columnconfigure(0, weight=1)

        header = ttk.Frame(outer)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ttk.Label(
            header,
            text="Crane Operator Desktop Simulator",
            style="Title.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="A simplified desktop game — not real-world crane training or safety guidance.",
            style="Subtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(3, 0))

        content = ttk.Frame(outer)
        content.grid(row=1, column=0, sticky="nsew")
        content.rowconfigure(0, weight=1)
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=0)

        self.scene = tk.Canvas(
            content,
            width=890,
            height=540,
            bg="#dff0f7",
            highlightthickness=1,
            highlightbackground="#b7cbd7",
        )
        self.scene.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.scene.bind("<Configure>", lambda _event: self._draw_scene())

        panel = ttk.Frame(content, width=300)
        panel.grid(row=0, column=1, sticky="ns")
        panel.grid_propagate(False)
        panel.columnconfigure(0, weight=1)

        self._build_round_controls(panel)
        self._build_readouts(panel)
        self._build_load_list(panel)
        self._build_load_chart(panel)
        self._build_instructions(panel)
        self._refresh_display()

    def _build_round_controls(self, parent):
        box = ttk.LabelFrame(parent, text="Round controls", style="Section.TLabelframe", padding=10)
        box.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        box.columnconfigure(1, weight=1)
        ttk.Label(box, text="Wind (ft/s):").grid(row=0, column=0, sticky="w")
        self.wind_combo = ttk.Combobox(
            box,
            textvariable=self.wind_var,
            values=("0", "1", "2", "3"),
            state="readonly",
            width=8,
        )
        self.wind_combo.grid(row=0, column=1, sticky="e", padx=(6, 0))
        buttons = ttk.Frame(box)
        buttons.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(9, 0))
        buttons.columnconfigure(0, weight=1)
        buttons.columnconfigure(1, weight=1)
        self.start_button = ttk.Button(buttons, text="Start", command=self.start_round)
        self.start_button.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(buttons, text="Reset", command=self.reset_round).grid(
            row=0, column=1, sticky="ew", padx=(4, 0)
        )

    def _build_readouts(self, parent):
        box = ttk.LabelFrame(parent, text="Live status", style="Section.TLabelframe", padding=10)
        box.grid(row=1, column=0, sticky="ew", pady=4)
        box.columnconfigure(1, weight=1)

        self.radius_var = tk.StringVar()
        self.chart_var = tk.StringVar()
        self.load_var = tk.StringVar()
        self.capacity_var = tk.StringVar()
        self.wind_readout_var = tk.StringVar()
        self.timer_var = tk.StringVar(value="00:00")
        self.score_var = tk.StringVar(value="0")
        self.feedback_var = tk.StringVar()

        rows = (
            ("Load radius:", self.radius_var),
            ("Chart row / capacity:", self.chart_var),
            ("Active load:", self.load_var),
            ("Capacity status:", self.capacity_var),
            ("Wind:", self.wind_readout_var),
            ("Elapsed:", self.timer_var),
            ("Score:", self.score_var),
        )
        for row, (label, variable) in enumerate(rows):
            ttk.Label(box, text=label, style="Readout.TLabel").grid(
                row=row, column=0, sticky="w", pady=2
            )
            value = ttk.Label(box, textvariable=variable, style="Value.TLabel")
            value.grid(row=row, column=1, sticky="e", padx=(8, 0), pady=2)
            if label == "Capacity status:":
                self.capacity_label = value

        ttk.Separator(box).grid(row=len(rows), column=0, columnspan=2, sticky="ew", pady=7)
        ttk.Label(
            box,
            textvariable=self.feedback_var,
            style="Feedback.TLabel",
            justify="left",
        ).grid(row=len(rows) + 1, column=0, columnspan=2, sticky="w")

    def _build_load_list(self, parent):
        box = ttk.LabelFrame(parent, text="Loads and matching targets", style="Section.TLabelframe", padding=10)
        box.grid(row=2, column=0, sticky="ew", pady=4)
        box.columnconfigure(0, weight=1)
        self.load_rows = []
        for row, load in enumerate(LOADS):
            variable = tk.StringVar()
            self.load_rows.append(variable)
            ttk.Label(box, textvariable=variable, style="Readout.TLabel").grid(
                row=row, column=0, sticky="w", pady=2
            )

    def _build_load_chart(self, parent):
        box = ttk.LabelFrame(parent, text="Load chart (lb)", style="Section.TLabelframe", padding=10)
        box.grid(row=3, column=0, sticky="ew", pady=4)
        box.columnconfigure(0, weight=1)
        box.columnconfigure(1, weight=1)
        ttk.Label(box, text="Radius").grid(row=0, column=0, sticky="w")
        ttk.Label(box, text="Capacity").grid(row=0, column=1, sticky="e")
        for row, (radius, capacity) in enumerate(LOAD_CHART, start=1):
            ttk.Label(box, text=f"{radius} ft").grid(row=row, column=0, sticky="w", pady=1)
            ttk.Label(box, text=f"{capacity:,} lb").grid(row=row, column=1, sticky="e", pady=1)

    def _build_instructions(self, parent):
        box = ttk.LabelFrame(parent, text="How to play", style="Section.TLabelframe", padding=10)
        box.grid(row=4, column=0, sticky="ew", pady=(4, 0))
        ttk.Label(
            box,
            text=(
                "← / → move the hook 1 ft\n"
                "Space picks up or delivers\n"
                "Pick up at the marked pallet.\n"
                "Deliver each load to its own target.\n"
                "Empty hook travel: 0–160 ft; carried load: up to 150 ft."
            ),
            justify="left",
            style="Readout.TLabel",
        ).grid(row=0, column=0, sticky="w")

    def _bind_controls(self):
        self.root.bind_all("<Left>", lambda _event: self._move_hook(-1))
        self.root.bind_all("<Right>", lambda _event: self._move_hook(1))
        self.root.bind_all("<a>", lambda _event: self._move_hook(-1))
        self.root.bind_all("<d>", lambda _event: self._move_hook(1))
        self.root.bind_all("<space>", self._space_pressed)
        self.root.bind("<Escape>", lambda _event: self.reset_round())

    def _space_pressed(self, _event):
        self._space_action()
        return "break"

    def start_round(self):
        if self.round_started and not self.round_complete:
            self.feedback = "The round is already running."
            self._refresh_display()
            return
        if self.round_complete:
            self.feedback = "Press Reset to start a new round."
            self._refresh_display()
            return
        self.wind_strength = float(self.wind_var.get())
        self.started_at = time.monotonic()
        self.round_started = True
        self.wind_combo.configure(state="disabled")
        self.start_button.configure(state="disabled")
        self.feedback = "Round started. Move to the pickup pallet and press Space."
        self.root.focus_set()
        self._refresh_display()

    def reset_round(self):
        self.hook_radius = float(PICKUP_RADIUS)
        self.started_at = None
        self.pickup_at = None
        self.finished_at = None
        self.round_started = False
        self.round_complete = False
        self.current_index = 0
        self.carrying = False
        self.score = 0
        self.wind_strength = 0.0
        self.wind_var.set("0")
        self.wind_combo.configure(state="readonly")
        self.start_button.configure(state="normal")
        self.feedback = "Choose a wind setting, then press Start."
        self._refresh_display()

    def _move_hook(self, delta):
        if not self.round_started or self.round_complete:
            return "break"

        candidate = self.hook_radius + delta
        if not self.carrying:
            if 0 <= candidate <= EMPTY_HOOK_MAX:
                self.hook_radius = candidate
            else:
                self.feedback = "The empty hook is limited to 0–160 ft."
        else:
            effective = candidate + self._wind_displacement()
            if effective < 0 or effective > CARRIED_LOAD_MAX:
                self.feedback = "Movement blocked: a carried load must stay within 0–150 ft."
            else:
                self.hook_radius = candidate
                self.feedback = f"Hook moved to {self.hook_radius:.0f} ft."

        self._refresh_display()
        return "break"

    def _space_action(self):
        if not self.round_started:
            self.feedback = "Press Start before operating the crane."
            self._refresh_display()
            return
        if self.round_complete:
            self.feedback = "Round complete. Press Reset to play again."
            self._refresh_display()
            return
        if self.carrying:
            self._try_delivery()
        else:
            self._try_pickup()

    def _try_pickup(self):
        if self.current_index >= len(LOADS):
            return
        if abs(self.hook_radius - PICKUP_RADIUS) > 0.001:
            self.feedback = f"Move the hook to the pickup pallet at {PICKUP_RADIUS} ft first."
            self._refresh_display()
            return

        load = LOADS[self.current_index]
        status, capacity = capacity_status(self.hook_radius, load["weight"])
        if status == "outside":
            self.feedback = "No lift — this radius is outside the load chart."
        elif status == "overload":
            self.feedback = (
                f"Overload — lift blocked. {load['weight']:,} lb exceeds "
                f"the {capacity:,} lb chart capacity."
            )
        else:
            self.carrying = True
            self.pickup_at = time.monotonic()
            if status == "warning":
                self.feedback = (
                    f"{load['weight']:,} lb picked up with a capacity warning "
                    f"at {capacity:,} lb."
                )
            else:
                self.feedback = f"{load['weight']:,} lb picked up. Deliver it to its matching target."
        self._refresh_display()

    def _try_delivery(self):
        load = LOADS[self.current_index]
        load_x = self._load_radius()
        distance = abs(load_x - load["target"])
        points = delivery_points(distance)
        if points is None:
            wrong_target = any(
                other["target"] != load["target"] and abs(load_x - other["target"]) <= 10
                for other in LOADS
            )
            if wrong_target:
                self.feedback = f"Wrong target. {load['name']} must go to its own marked target."
            else:
                self.feedback = (
                    f"Not in the matching target zone yet ({distance:.1f} ft away; "
                    "delivery limit is 10 ft)."
                )
            self._refresh_display()
            return

        bonus = points - 100
        self.score += points
        delivered_name = load["name"]
        self.current_index += 1
        self.carrying = False
        self.pickup_at = None

        if self.current_index == len(LOADS):
            self.round_complete = True
            self.finished_at = time.monotonic()
            self.start_button.configure(state="normal")
            result = f"{delivered_name} delivered: +{points} points."
            if bonus:
                result += f" Precision bonus: +{bonus}."
            self.feedback = f"Round complete! {result} Final score: {self.score}."
        else:
            result = f"{delivered_name} delivered: +{points} points."
            if bonus:
                result += f" Precision bonus: +{bonus}."
            self.feedback = f"{result} Return to the pickup pallet for the next load."
        self._refresh_display()

    def _elapsed(self):
        if self.started_at is None:
            return 0.0
        end = self.finished_at if self.round_complete and self.finished_at is not None else time.monotonic()
        return max(0.0, end - self.started_at)

    def _wind_displacement(self):
        if not self.carrying or self.pickup_at is None:
            return 0.0
        return wind_displacement(
            self.wind_strength,
            time.monotonic() - self.pickup_at,
        )

    def _load_radius(self):
        if not self.carrying:
            return self.hook_radius
        return min(CARRIED_LOAD_MAX, self.hook_radius + self._wind_displacement())

    def _format_time(self):
        seconds = int(self._elapsed())
        minutes, seconds = divmod(seconds, 60)
        return f"{minutes:02d}:{seconds:02d}"

    def _refresh_display(self):
        if not hasattr(self, "radius_var"):
            return

        load = LOADS[self.current_index] if self.current_index < len(LOADS) else None
        radius = self._load_radius() if self.carrying else self.hook_radius
        chart_radius, capacity = capacity_for_radius(radius)
        self.radius_var.set(f"{radius:.1f} ft")
        if capacity is None:
            self.chart_var.set("No chart capacity")
        else:
            self.chart_var.set(f"{chart_radius} ft / {capacity:,} lb")

        if load is None:
            self.load_var.set("All loads delivered")
            self.capacity_var.set("Round complete")
            self.capacity_label.configure(style="Good.TLabel")
        else:
            self.load_var.set(f"{load['name']} — {load['weight']:,} lb")
            status, capacity = capacity_status(radius, load["weight"])
            if status == "outside":
                status_text, style = "No lift — outside chart", "Bad.TLabel"
            elif status == "overload":
                status_text, style = "Overload — lift blocked", "Bad.TLabel"
            elif status == "warning":
                status_text, style = "Capacity warning", "Warning.TLabel"
            else:
                status_text, style = "Within capacity", "Good.TLabel"
            if self.carrying and status == "overload":
                status_text = "Over capacity while carrying"
            self.capacity_var.set(status_text)
            self.capacity_label.configure(style=style)

        self.wind_readout_var.set(
            f"{self.wind_strength:.0f} ft/s right" if self.round_started
            else f"{self.wind_var.get()} ft/s right"
        )
        self.timer_var.set(self._format_time())
        self.score_var.set(f"{self.score:,}")
        self.feedback_var.set(self.feedback)

        for index, variable in enumerate(self.load_rows):
            item = LOADS[index]
            target = item["target"]
            if index < self.current_index:
                state = "Delivered"
            elif self.carrying and index == self.current_index:
                state = "Carried"
            else:
                state = "Waiting"
            variable.set(
                f"{item['name']}: {item['weight']:,} lb → target {target} ft  [{state}]"
            )
        self._draw_scene()

    def _draw_scene(self):
        if not hasattr(self, "scene"):
            return
        canvas = self.scene
        canvas.delete("all")
        width = max(canvas.winfo_width(), 500)
        height = max(canvas.winfo_height(), 360)
        left = 58
        right = width - 32
        scale = (right - left) / EMPTY_HOOK_MAX
        ground = height - 52
        boom_y = 68
        load_y = ground - 93

        def x_at(radius):
            return left + radius * scale

        canvas.create_rectangle(0, 0, width, height, fill="#dff0f7", outline="")
        canvas.create_rectangle(0, ground, width, height, fill="#b5d3ac", outline="")
        canvas.create_line(0, ground, width, ground, fill="#6c8c68", width=2)

        for tick in range(0, EMPTY_HOOK_MAX + 1, 25):
            x = x_at(tick)
            canvas.create_line(x, 35, x, ground, fill="#c6dce5", dash=(2, 4))
            canvas.create_text(x, ground + 18, text=f"{tick} ft", fill="#526b79", font=("Segoe UI", 8))

        tower_x = x_at(0)
        canvas.create_rectangle(
            tower_x - 12, boom_y + 12, tower_x + 12, ground,
            fill="#526d7a", outline="#2e4653", width=2,
        )
        canvas.create_rectangle(
            tower_x - 24, ground - 5, tower_x + 24, ground + 3,
            fill="#344e5b", outline="",
        )
        canvas.create_rectangle(
            tower_x - 9, boom_y - 10, x_at(EMPTY_HOOK_MAX), boom_y + 10,
            fill="#e2a632", outline="#805c18", width=2,
        )
        canvas.create_text(tower_x + 4, boom_y - 24, text="CRANE", fill="#294554", font=("Segoe UI", 9, "bold"))

        for index, load in enumerate(LOADS):
            target_x = x_at(load["target"])
            building_width = max(28, scale * 12)
            building_top = ground - (72 + index * 22)
            canvas.create_rectangle(
                target_x - building_width / 2, building_top,
                target_x + building_width / 2, ground,
                fill=("#c3b9ab", "#b8c5d0", "#d0b6a4")[index],
                outline="#667986",
                width=1,
            )
            for window_y in range(int(building_top + 15), int(ground - 18), 22):
                canvas.create_rectangle(
                    target_x - 10, window_y, target_x - 3, window_y + 9,
                    fill="#edf5f7", outline="",
                )
                canvas.create_rectangle(
                    target_x + 3, window_y, target_x + 10, window_y + 9,
                    fill="#edf5f7", outline="",
                )
            active_target = self.current_index == index
            target_color = "#2d7f58" if active_target else "#6c7880"
            canvas.create_oval(
                target_x - scale * 10, load_y - scale * 10,
                target_x + scale * 10, load_y + scale * 10,
                outline=target_color, width=2 if active_target else 1, dash=(4, 3),
            )
            canvas.create_line(
                target_x - 9, load_y, target_x + 9, load_y,
                fill=target_color, width=2,
            )
            canvas.create_line(
                target_x, load_y - 9, target_x, load_y + 9,
                fill=target_color, width=2,
            )
            canvas.create_text(
                target_x, ground - 10,
                text=f"{load['name']} target",
                fill="#314c5b",
                font=("Segoe UI", 8, "bold"),
            )

        pickup_x = x_at(PICKUP_RADIUS)
        canvas.create_rectangle(
            pickup_x - 21, load_y + 20, pickup_x + 21, load_y + 29,
            fill="#805a32", outline="#5c3e21",
        )
        canvas.create_text(
            pickup_x, load_y + 43,
            text="PICKUP",
            fill="#334e5b",
            font=("Segoe UI", 8, "bold"),
        )

        controlled_x = x_at(self.hook_radius)
        trolley_width = 28
        canvas.create_rectangle(
            controlled_x - trolley_width / 2, boom_y - 5,
            controlled_x + trolley_width / 2, boom_y + 14,
            fill="#384f5c", outline="#1c333f",
        )
        canvas.create_line(controlled_x, boom_y + 14, controlled_x, load_y - 20, fill="#333f45", width=2)
        canvas.create_arc(
            controlled_x - 7, load_y - 27, controlled_x + 7, load_y - 13,
            start=195, extent=150, style=tk.ARC, outline="#344e5b", width=2,
        )

        if self.carrying:
            load_x = x_at(self._load_radius())
            if abs(load_x - controlled_x) > 1:
                canvas.create_line(
                    controlled_x, load_y - 18, load_x, load_y - 8,
                    fill="#ad5a37", width=2, dash=(3, 3),
                )
                if self.wind_strength:
                    canvas.create_line(
                        controlled_x + 8, load_y - 33, load_x - 8, load_y - 33,
                        fill="#2579a5", width=2, arrow=tk.LAST,
                    )
                    canvas.create_text(
                        (controlled_x + load_x) / 2, load_y - 45,
                        text=f"Wind {self.wind_strength:.0f} ft/s",
                        fill="#17688e", font=("Segoe UI", 8, "bold"),
                    )
            self._draw_load(canvas, load_x, load_y, LOADS[self.current_index], carried=True)
        elif self.current_index < len(LOADS):
            self._draw_load(canvas, pickup_x, load_y, LOADS[self.current_index], carried=False)

        canvas.create_text(
            controlled_x, boom_y + 34,
            text=f"Hook {self.hook_radius:.0f} ft",
            fill="#2c4857", font=("Segoe UI", 8, "bold"),
        )

        if not self.round_started:
            canvas.create_text(
                width / 2, 24,
                text="Press Start to begin the round",
                fill="#3c5968", font=("Segoe UI", 10, "bold"),
            )
        elif self.round_complete:
            canvas.create_text(
                width / 2, 24,
                text="ROUND COMPLETE",
                fill="#176b3a", font=("Segoe UI", 11, "bold"),
            )

    @staticmethod
    def _draw_load(canvas, center_x, center_y, load, carried):
        fill = "#cf6d35" if carried else "#8c5c37"
        half_width = 17
        canvas.create_rectangle(
            center_x - half_width, center_y - 8,
            center_x + half_width, center_y + 13,
            fill=fill, outline="#573820", width=2,
        )
        canvas.create_text(
            center_x, center_y + 2,
            text=f"{load['weight'] // 1000}k",
            fill="white", font=("Segoe UI", 8, "bold"),
        )

    def _tick(self):
        if self.round_started and not self.round_complete:
            self._refresh_display()
        self.root.after(200, self._tick)


def main():
    root = tk.Tk()
    CraneSimulator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
