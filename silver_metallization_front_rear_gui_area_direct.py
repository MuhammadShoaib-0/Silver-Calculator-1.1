import math
import tkinter as tk
from tkinter import messagebox, ttk


APP_TITLE = "Front/Rear Silver Metallization Calculator - Direct Area"
SHAPE_FACTOR = 1.66


class FrontRearSilverCalculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1280x820")
        self.minsize(1120, 720)
        self.configure(bg="#eef6f1")

        self.inputs = {}
        self.outputs = {}
        self.current_mode = tk.StringVar(value="cross_section")

        self._configure_style()
        self._build_ui()
        self._load_defaults()
        self._refresh_mode()

    def _configure_style(self):
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        self.colors = {
            "bg": "#eef6f1",
            "panel": "#ffffff",
            "panel_alt": "#f7fbf8",
            "ink": "#18221d",
            "muted": "#637169",
            "green_dark": "#14553a",
            "blue": "#123f67",
            "accent": "#d8b400",
            "accent_dark": "#ad9200",
        }
        self.style.configure("TFrame", background=self.colors["bg"])
        self.style.configure("Panel.TFrame", background=self.colors["panel"])
        self.style.configure("Title.TLabel", background=self.colors["bg"], foreground=self.colors["ink"], font=("Segoe UI", 18, "bold"))
        self.style.configure("Subtitle.TLabel", background=self.colors["bg"], foreground=self.colors["muted"], font=("Segoe UI", 10))
        self.style.configure("PanelTitle.TLabel", background=self.colors["panel"], foreground=self.colors["green_dark"], font=("Segoe UI", 13, "bold italic"))
        self.style.configure("Section.TLabel", background=self.colors["panel"], foreground=self.colors["blue"], font=("Segoe UI", 10, "bold"))
        self.style.configure("Input.TLabel", background=self.colors["panel"], foreground=self.colors["ink"], font=("Segoe UI", 10))
        self.style.configure("Hint.TLabel", background=self.colors["panel"], foreground=self.colors["muted"], font=("Segoe UI", 9))
        self.style.configure("OutputName.TLabel", background=self.colors["panel_alt"], foreground=self.colors["ink"], font=("Segoe UI", 10, "bold"))
        self.style.configure("OutputValue.TLabel", background="#ffffff", foreground=self.colors["blue"], font=("Consolas", 11, "bold"), relief="solid", borderwidth=1, padding=(8, 5))
        self.style.configure("Unit.TLabel", background=self.colors["panel_alt"], foreground=self.colors["green_dark"], font=("Segoe UI", 10, "bold"))
        self.style.configure("TEntry", fieldbackground="#ffffff", foreground=self.colors["ink"], padding=5)
        self.style.configure("Mode.TRadiobutton", background=self.colors["panel"], foreground=self.colors["ink"], font=("Segoe UI", 10, "bold"))
        self.style.configure("Accent.TButton", background=self.colors["accent"], foreground="#111111", font=("Segoe UI", 11, "bold"), padding=(18, 8))
        self.style.map("Accent.TButton", background=[("active", self.colors["accent_dark"])], foreground=[("active", "#ffffff")])
        self.style.configure("Quiet.TButton", background="#e7eee9", foreground=self.colors["ink"], font=("Segoe UI", 10), padding=(12, 7))

    def _build_ui(self):
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True)
        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        canvas = tk.Canvas(container, bg=self.colors["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        shell = ttk.Frame(canvas, padding=22)
        shell_window = canvas.create_window((0, 0), window=shell, anchor="nw")
        shell.bind("<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(shell_window, width=event.width))
        canvas.bind_all("<MouseWheel>", lambda event: canvas.yview_scroll(int(-1 * (event.delta / 120)), "units"))

        shell.columnconfigure(0, weight=3)
        shell.columnconfigure(1, weight=2)
        shell.rowconfigure(1, weight=1)

        header = ttk.Frame(shell)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text=APP_TITLE, style="Title.TLabel", wraplength=1160).grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="Calculate front and rear Ag use with direct area x length formulas, then combine total mg per cell and mg/W.",
            style="Subtitle.TLabel",
            wraplength=1160,
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        left = self._panel(shell)
        left.grid(row=1, column=0, sticky="nsew", pady=(20, 0), padx=(0, 18))
        left.columnconfigure(0, weight=1)
        ttk.Label(left, text="Parameters", style="PanelTitle.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 10))

        self._build_common_inputs(left)
        self._build_side_inputs(left, "front", "Front side", 3)
        self._build_side_inputs(left, "rear", "Rear side", 4)

        button_bar = ttk.Frame(left, style="Panel.TFrame")
        button_bar.grid(row=5, column=0, sticky="ew", pady=(18, 0))
        ttk.Button(button_bar, text="Calculate", style="Accent.TButton", command=self.calculate).pack(side="left")
        ttk.Button(button_bar, text="Reset defaults", style="Quiet.TButton", command=self._load_defaults).pack(side="left", padx=(10, 0))
        ttk.Button(button_bar, text="Clear", style="Quiet.TButton", command=self.clear_all).pack(side="left", padx=(10, 0))

        right = ttk.Frame(shell)
        right.grid(row=1, column=1, sticky="nsew", pady=(20, 0))
        self._build_badge(right).grid(row=0, column=0, sticky="ew", pady=(0, 18))
        self._build_outputs(right).grid(row=1, column=0, sticky="nsew")

    def _build_common_inputs(self, parent):
        common = ttk.Frame(parent, style="Panel.TFrame")
        common.grid(row=1, column=0, sticky="ew")
        common.columnconfigure(1, weight=1)
        ttk.Label(common, text="Cell, power, and mode", style="Section.TLabel").grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 6))
        common_rows = [
            ("cell_length_cm", "Cell length", "cm", "Used as line length"),
            ("cell_width_cm", "Cell width", "cm", "Used with finger pitch to calculate finger count"),
            ("efficiency_percent", "Efficiency PCE", "%", "Cell output power = area x PCE / 1000"),
            ("ag_density_mg_cm3", "Ag density", "mg/cm3", "Dense Ag is about 10490 mg/cm3"),
        ]
        for idx, row in enumerate(common_rows, start=1):
            self._input_row(common, idx, *row)
        ttk.Label(
            common,
            text=f"Shape factor applied to final volume: {SHAPE_FACTOR:g}",
            style="Hint.TLabel",
        ).grid(row=len(common_rows) + 1, column=0, columnspan=3, sticky="w", pady=(8, 0))

        mode_panel = ttk.Frame(parent, style="Panel.TFrame")
        mode_panel.grid(row=2, column=0, sticky="ew", pady=(14, 10))
        ttk.Label(mode_panel, text="Calculation option", style="Section.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 14))
        ttk.Radiobutton(
            mode_panel,
            text="MATLAB-style width/height",
            value="classic",
            variable=self.current_mode,
            command=self._refresh_mode,
            style="Mode.TRadiobutton",
        ).grid(row=0, column=1, sticky="w", padx=(0, 18))
        ttk.Radiobutton(
            mode_panel,
            text="Cross-sectional area",
            value="cross_section",
            variable=self.current_mode,
            command=self._refresh_mode,
            style="Mode.TRadiobutton",
        ).grid(row=0, column=2, sticky="w")

    def _build_side_inputs(self, parent, side, title, row):
        holder = ttk.Frame(parent, style="Panel.TFrame")
        holder.grid(row=row, column=0, sticky="ew", pady=(12, 0))
        holder.columnconfigure(0, weight=1)
        ttk.Label(holder, text=title, style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 6))

        classic = ttk.Frame(holder, style="Panel.TFrame")
        classic.grid(row=1, column=0, sticky="ew")
        classic.columnconfigure(1, weight=1)
        cross = ttk.Frame(holder, style="Panel.TFrame")
        cross.grid(row=1, column=0, sticky="ew")
        cross.columnconfigure(1, weight=1)
        setattr(self, f"{side}_classic_frame", classic)
        setattr(self, f"{side}_cross_frame", cross)

        classic_rows = [
            (f"{side}_classic_finger_width_cm", "Finger width", "cm", "Semi-circular width/height mode"),
            (f"{side}_classic_finger_height_cm", "Finger height", "cm", "Semi-circular width/height mode"),
            (f"{side}_classic_finger_pitch_cm", "Finger pitch", "cm", "Number of fingers = floor(cell width / pitch)"),
            (f"{side}_classic_busbar_width_cm", "Busbar width", "cm", "Semi-circular width/height mode"),
            (f"{side}_classic_busbar_height_cm", "Busbar height", "cm", "Semi-circular width/height mode"),
            (f"{side}_classic_no_busbars", "Number of busbars", "count", "Busbar volume uses count x line length"),
        ]
        cross_rows = [
            (f"{side}_xs_finger_area_cm2", "Finger cross-sectional area", "cm2", "Volume uses area x cell length"),
            (f"{side}_xs_finger_pitch_cm", "Finger pitch", "cm", "Number of fingers = floor(cell width / pitch)"),
            (f"{side}_xs_busbar_area_cm2", "Busbar cross-sectional area", "cm2", "Volume uses area x cell width"),
            (f"{side}_xs_no_busbars", "Number of busbars", "count", "Busbar count uses area x cell width"),
        ]
        for idx, classic_row in enumerate(classic_rows):
            self._input_row(classic, idx, *classic_row)
        for idx, cross_row in enumerate(cross_rows):
            self._input_row(cross, idx, *cross_row)

    def _build_outputs(self, parent):
        panel = self._panel(parent)
        panel.columnconfigure(1, weight=1)
        ttk.Label(panel, text="Outputs", style="PanelTitle.TLabel").grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 14))
        rows = [
            ("front_volume_cm3", "Front Silver Volume", "cm3"),
            ("front_mass_mg", "Front mass of Silver", "mg"),
            ("rear_volume_cm3", "Rear Silver Volume", "cm3"),
            ("rear_mass_mg", "Rear mass of Silver", "mg"),
            ("total_volume_cm3", "Total Silver Volume", "cm3"),
            ("total_mass_mg", "Total mass in Cell", "mg"),
            ("total_mass_per_watt_mg_W", "Total Ag per Watt", "mg/W"),
        ]
        for idx, (key, label, unit) in enumerate(rows, start=1):
            self._output_row(panel, idx, key, label, unit)
        self.status = tk.StringVar(value="Ready")
        ttk.Label(panel, textvariable=self.status, style="Hint.TLabel", wraplength=430).grid(row=len(rows) + 1, column=0, columnspan=3, sticky="ew", pady=(16, 0))
        return panel

    def _panel(self, parent):
        frame = ttk.Frame(parent, style="Panel.TFrame", padding=20)
        frame.configure(borderwidth=1, relief="solid")
        return frame

    def _input_row(self, parent, row, key, label, unit, hint):
        ttk.Label(parent, text=label, style="Input.TLabel").grid(row=row, column=0, sticky="w", pady=5, padx=(0, 12))
        entry = ttk.Entry(parent)
        entry.grid(row=row, column=1, sticky="ew", pady=5)
        ttk.Label(parent, text=unit, style="Hint.TLabel").grid(row=row, column=2, sticky="w", padx=(8, 0))
        self.inputs[key] = entry
        entry.bind("<Return>", lambda _event: self.calculate())
        entry.bind("<FocusIn>", lambda _event, text=hint: self.status.set(text))

    def _output_row(self, parent, row, key, label, unit):
        ttk.Label(parent, text=label, style="OutputName.TLabel", padding=(8, 5)).grid(row=row, column=0, sticky="ew", pady=5, padx=(0, 10))
        value = tk.StringVar(value="-")
        ttk.Label(parent, textvariable=value, style="OutputValue.TLabel").grid(row=row, column=1, sticky="ew", pady=5)
        ttk.Label(parent, text=unit, style="Unit.TLabel", padding=(8, 5)).grid(row=row, column=2, sticky="ew", pady=5, padx=(10, 0))
        self.outputs[key] = value

    def _build_badge(self, parent):
        badge = ttk.Frame(parent, style="Panel.TFrame", padding=18)
        canvas = tk.Canvas(badge, width=320, height=158, bg="#ffffff", highlightthickness=0)
        canvas.grid(row=0, column=0)
        canvas.create_text(160, 28, text="SOLAR CELL", fill=self.colors["blue"], font=("Segoe UI", 20, "bold"))
        canvas.create_text(160, 52, text="FRONT + REAR Ag", fill=self.colors["blue"], font=("Segoe UI", 12, "bold"))
        canvas.create_rectangle(90, 78, 230, 132, outline=self.colors["blue"], width=4)
        for x in (118, 146, 174, 202):
            canvas.create_line(x, 72, x, 138, fill=self.colors["blue"], width=3)
        for y in (91, 106, 121):
            canvas.create_line(96, y, 224, y, fill=self.colors["blue"], width=3)
        canvas.create_line(140, 142, 180, 142, fill=self.colors["blue"], width=6)
        canvas.create_line(160, 132, 160, 148, fill=self.colors["blue"], width=6)
        ttk.Label(badge, text="Separate front/rear Ag consumption and combined mg/W", style="Hint.TLabel").grid(row=1, column=0, sticky="ew", pady=(10, 0))
        return badge

    def _refresh_mode(self):
        for side in ("front", "rear"):
            classic = getattr(self, f"{side}_classic_frame")
            cross = getattr(self, f"{side}_cross_frame")
            if self.current_mode.get() == "classic":
                cross.grid_remove()
                classic.grid()
            else:
                classic.grid_remove()
                cross.grid()
        self.status.set("Mode changed. Press Calculate to update outputs.")

    def _load_defaults(self):
        defaults = {
            "cell_length_cm": "27.30",
            "cell_width_cm": "12.29",
            "efficiency_percent": "23.70",
            "ag_density_mg_cm3": "10490",
        }
        for side in ("front", "rear"):
            defaults.update({
                f"{side}_classic_finger_width_cm": "0.0030",
                f"{side}_classic_finger_height_cm": "0.0040",
                f"{side}_classic_finger_pitch_cm": "0.30",
                f"{side}_classic_busbar_width_cm": "0.15",
                f"{side}_classic_busbar_height_cm": "0.0012",
                f"{side}_classic_no_busbars": "12",
                f"{side}_xs_finger_area_cm2": "0.000012",
                f"{side}_xs_finger_pitch_cm": "0.30",
                f"{side}_xs_busbar_area_cm2": "0.00018",
                f"{side}_xs_no_busbars": "12",
            })
        for key, value in defaults.items():
            entry = self.inputs.get(key)
            if entry is not None:
                entry.delete(0, tk.END)
                entry.insert(0, value)
        self.status.set("Defaults loaded. Replace front and rear values as needed.")

    def clear_all(self):
        for entry in self.inputs.values():
            entry.delete(0, tk.END)
        for value in self.outputs.values():
            value.set("-")
        self.status.set("Cleared.")

    def _number(self, key):
        raw = self.inputs[key].get().strip()
        try:
            value = float(raw)
        except ValueError as exc:
            raise ValueError(f"Enter a numeric value for {key.replace('_', ' ')}.") from exc
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{key.replace('_', ' ')} must be greater than zero.")
        return value

    def calculate(self):
        try:
            cell_length = self._number("cell_length_cm")
            cell_width = self._number("cell_width_cm")
            pce = self._number("efficiency_percent")
            density = self._number("ag_density_mg_cm3")
            cell_power = cell_length * cell_width * pce / 1000.0

            front = self._side_volume("front", cell_length, cell_width)
            rear = self._side_volume("rear", cell_length, cell_width)
            front_mass = front["volume_cm3"] * density
            rear_mass = rear["volume_cm3"] * density
            total_volume = front["volume_cm3"] + rear["volume_cm3"]
            total_mass = front_mass + rear_mass

            results = {
                "front_volume_cm3": front["volume_cm3"],
                "front_mass_mg": front_mass,
                "rear_volume_cm3": rear["volume_cm3"],
                "rear_mass_mg": rear_mass,
                "total_volume_cm3": total_volume,
                "total_mass_mg": total_mass,
                "total_mass_per_watt_mg_W": total_mass / cell_power,
            }
            for key, value in results.items():
                self.outputs[key].set(f"{value:.6g}")
            self.status.set(
                f"Calculation complete. Front fingers={front['no_fingers']:.6g}, "
                f"rear fingers={rear['no_fingers']:.6g}."
            )
        except ValueError as exc:
            messagebox.showerror("Input error", str(exc))

    def _side_volume(self, side, cell_length, cell_width):
        if self.current_mode.get() == "classic":
            finger_width = self._number(f"{side}_classic_finger_width_cm")
            finger_height = self._number(f"{side}_classic_finger_height_cm")
            finger_pitch = self._number(f"{side}_classic_finger_pitch_cm")
            busbar_width = self._number(f"{side}_classic_busbar_width_cm")
            busbar_height = self._number(f"{side}_classic_busbar_height_cm")
            no_busbars = self._number(f"{side}_classic_no_busbars")
            no_fingers = math.floor(cell_width / finger_pitch)
            if no_fingers <= 0:
                raise ValueError(f"{side.title()} finger pitch is too large for the cell width.")
            finger_volume = no_fingers * math.pi * (finger_width / 2.0) * (finger_height / 2.0) * cell_length / 2.0
            busbar_volume = no_busbars * math.pi * (busbar_width / 2.0) * (busbar_height / 2.0) * cell_length / 2.0
        else:
            finger_area = self._number(f"{side}_xs_finger_area_cm2")
            finger_pitch = self._number(f"{side}_xs_finger_pitch_cm")
            busbar_area = self._number(f"{side}_xs_busbar_area_cm2")
            no_busbars = self._number(f"{side}_xs_no_busbars")
            no_fingers = math.floor(cell_width / finger_pitch)
            if no_fingers <= 0:
                raise ValueError(f"{side.title()} finger pitch is too large for the cell width.")
            finger_volume = no_fingers * finger_area * cell_length
            busbar_volume = no_busbars * busbar_area * cell_width
        return {
            "no_fingers": no_fingers,
            "no_busbars": no_busbars,
            "volume_cm3": (finger_volume + busbar_volume) * SHAPE_FACTOR,
        }


def main():
    app = FrontRearSilverCalculator()
    app.mainloop()


if __name__ == "__main__":
    main()
