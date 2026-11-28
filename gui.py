import math
import threading
from tkinter import (
    END,
    VERTICAL,
    Button,
    Canvas,
    Entry,
    Frame,
    Label,
    Scrollbar,
    Text,
    Tk,
)
from PIL import Image, ImageDraw, ImageFilter, ImageTk
import action
import spech_to_text


# --- Light Luminous AI Palette (inspired by the glowing orb) ---
BG_MAIN = "#FFFFFF"
BG_SURFACE = "#F8FAFC"
BG_CARD = "#F1F5F9"
BORDER_SUBTLE = "#E2E8F0"
TEXT_PRIMARY = "#0F172A"
TEXT_MUTED = "#64748B"

BLUE_ACCENT = "#2563EB"
SKY_ACCENT = "#0EA5E9"
CYAN_ACCENT = "#06B6D4"
INDIGO_ACCENT = "#6366F1"
GREEN_ONLINE = "#10B981"
AMBER_ACTIVE = "#F59E0B"


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _lerp_color(c1, c2, t: float):
    return tuple(int(_lerp(c1[i], c2[i], t)) for i in range(len(c1)))


class JarvisGUI:
    """Responsive Virtual Assistant UI with a glowing animated orb and smooth transitions."""

    STATE_PARAMS = {
        "idle": {
            "amp": 4.5,
            "speed": 0.045,
            "scale": 1.00,
            "halo_alpha": 120,
            "ring_c1": (56, 189, 248),   # Sky
            "ring_c2": (59, 130, 246),   # Blue
            "ring_c3": (99, 102, 241),   # Indigo
        },
        "listening": {
            "amp": 11.5,
            "speed": 0.11,
            "scale": 1.07,
            "halo_alpha": 185,
            "ring_c1": (34, 211, 238),   # Cyan
            "ring_c2": (14, 165, 233),   # Sky
            "ring_c3": (37, 99, 235),    # Blue
        },
        "processing": {
            "amp": 8.5,
            "speed": 0.16,
            "scale": 1.04,
            "halo_alpha": 165,
            "ring_c1": (99, 102, 241),   # Indigo
            "ring_c2": (59, 130, 246),   # Blue
            "ring_c3": (34, 211, 238),   # Cyan
        },
    }

    def __init__(self, root: Tk):
        self.root = root
        self.root.title("Virtual Assistant")
        self.root.geometry("620x760")
        self.root.minsize(480, 640)
        self.root.config(bg=BG_MAIN)

        self._action_lock = threading.Lock()
        self._is_busy = False
        self._closing = False
        self._state = "idle"

        # Smoothly interpolated animation state
        self._phase = 0.0
        self._cur_amp = self.STATE_PARAMS["idle"]["amp"]
        self._cur_speed = self.STATE_PARAMS["idle"]["speed"]
        self._cur_scale = self.STATE_PARAMS["idle"]["scale"]
        self._cur_halo_alpha = float(self.STATE_PARAMS["idle"]["halo_alpha"])
        self._cur_c1 = list(self.STATE_PARAMS["idle"]["ring_c1"])
        self._cur_c2 = list(self.STATE_PARAMS["idle"]["ring_c2"])
        self._cur_c3 = list(self.STATE_PARAMS["idle"]["ring_c3"])

        self._orb_size = 240
        self._orb_photo = None
        self._halo_base = self._build_halo_base(self._orb_size)

        self._build_layout()
        self._fade_in(0.0)
        self._animate_orb()

    def _build_halo_base(self, size: int) -> Image.Image:
        """Pre-render a soft radial aura template for fast per-frame compositing."""
        halo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(halo)
        cx = cy = size // 2
        # Soft asymmetric cyan/blue outer glow matching the reference orb
        draw.ellipse((cx - 88, cy - 96, cx + 88, cy + 78), fill=(125, 211, 252, 130))
        draw.ellipse((cx - 82, cy - 76, cx + 82, cy + 90), fill=(96, 165, 250, 120))
        draw.ellipse((cx - 66, cy - 66, cx + 76, cy + 74), fill=(56, 189, 248, 135))
        return halo.filter(ImageFilter.GaussianBlur(radius=22))

    def _build_layout(self):
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=0)  # Top bar
        self.root.grid_rowconfigure(1, weight=0)  # Animated Orb
        self.root.grid_rowconfigure(2, weight=1)  # Chat log (expands)
        self.root.grid_rowconfigure(3, weight=0)  # Input + Buttons

        # --- Top Header ---
        header = Frame(self.root, bg=BG_MAIN)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(14, 0))
        header.grid_columnconfigure(0, weight=1)

        title_lbl = Label(
            header,
            text="AI Assistant",
            font=("Segoe UI", 14, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_MAIN,
            anchor="w",
        )
        title_lbl.grid(row=0, column=0, sticky="w")

        self.status_lbl = Label(
            header,
            text="● Ready",
            font=("Segoe UI", 10, "bold"),
            fg=GREEN_ONLINE,
            bg=BG_SURFACE,
            padx=10,
            pady=4,
        )
        self.status_lbl.grid(row=0, column=1, sticky="e")

        # --- Animated Glowing Orb Canvas ---
        self.canvas = Canvas(
            self.root,
            height=245,
            bg=BG_MAIN,
            highlightthickness=0,
        )
        self.canvas.grid(row=1, column=0, sticky="ew", padx=16, pady=(4, 4))

        # --- Scrollable Conversation Card ---
        log_frame = Frame(
            self.root,
            bg=BG_SURFACE,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        log_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=8)
        log_frame.grid_rowconfigure(0, weight=1)
        log_frame.grid_columnconfigure(0, weight=1)

        self.text = Text(
            log_frame,
            font=("Segoe UI", 10),
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            insertbackground=BLUE_ACCENT,
            relief="flat",
            wrap="word",
            padx=14,
            pady=12,
            state="disabled",
        )
        self.text.grid(row=0, column=0, sticky="nsew")

        scrollbar = Scrollbar(log_frame, orient=VERTICAL, command=self.text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.text.configure(yscrollcommand=scrollbar.set)

        self.text.tag_configure("user", foreground=BLUE_ACCENT, font=("Segoe UI", 10, "bold"))
        self.text.tag_configure("bot", foreground=TEXT_PRIMARY, font=("Segoe UI", 10))
        self.text.tag_configure("sys", foreground=TEXT_MUTED, font=("Segoe UI", 9, "italic"))

        self._append_log("sys", "Assistant ready. Click Ask to speak or type a command below.")

        # --- Input & Controls ---
        controls = Frame(self.root, bg=BG_MAIN)
        controls.grid(row=3, column=0, sticky="ew", padx=20, pady=(6, 18))
        controls.grid_columnconfigure(0, weight=1)

        entry_frame = Frame(
            controls,
            bg=BG_SURFACE,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        entry_frame.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        entry_frame.grid_columnconfigure(0, weight=1)

        self.entry = Entry(
            entry_frame,
            font=("Segoe UI", 11),
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            insertbackground=BLUE_ACCENT,
            relief="flat",
        )
        self.entry.grid(row=0, column=0, sticky="ew", padx=12, pady=10)
        self.entry.bind("<Return>", lambda _e: self.user_send())
        self.entry.focus_set()

        btn_row = Frame(controls, bg=BG_MAIN)
        btn_row.grid(row=1, column=0, sticky="ew")
        for col in range(3):
            btn_row.grid_columnconfigure(col, weight=1, uniform="btns")

        self.ask_btn = self._make_button(btn_row, "✦  Ask", BLUE_ACCENT, "#FFFFFF", self.ask)
        self.ask_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.send_btn = self._make_button(btn_row, "Send", SKY_ACCENT, "#FFFFFF", self.user_send)
        self.send_btn.grid(row=0, column=1, sticky="ew", padx=6)

        self.clear_btn = self._make_button(btn_row, "Clear", BG_CARD, TEXT_PRIMARY, self.delete_text)
        self.clear_btn.grid(row=0, column=2, sticky="ew", padx=(6, 0))

    def _make_button(self, parent, label, bg_color, fg_color, command):
        return Button(
            parent,
            text=label,
            command=command,
            font=("Segoe UI", 10, "bold"),
            fg=fg_color,
            bg=bg_color,
            activeforeground=fg_color,
            activebackground=INDIGO_ACCENT if bg_color != BG_CARD else BORDER_SUBTLE,
            bd=0,
            relief="flat",
            pady=10,
            cursor="hand2",
        )

    def _fade_in(self, alpha: float):
        if self._closing:
            return
        try:
            self.root.attributes("-alpha", min(alpha, 1.0))
        except Exception:
            return
        if alpha < 1.0:
            self.root.after(20, lambda: self._fade_in(alpha + 0.08))

    def _fade_out_and_close(self, alpha: float = 1.0):
        self._closing = True
        try:
            self.root.attributes("-alpha", max(alpha, 0.0))
        except Exception:
            self.root.destroy()
            return
        if alpha > 0.05:
            self.root.after(20, lambda: self._fade_out_and_close(alpha - 0.1))
        else:
            self.root.destroy()

    def _render_orb_frame(self) -> ImageTk.PhotoImage:
        size = self._orb_size
        cx = cy = size // 2

        # Soft outer aura scaled by current halo alpha
        frame = Image.new("RGBA", (size, size), (255, 255, 255, 0))
        halo = self._halo_base.copy()
        alpha_scale = self._cur_halo_alpha / 185.0
        r, g, b, a = halo.split()
        a = a.point(lambda p: int(p * alpha_scale))
        halo = Image.merge("RGBA", (r, g, b, a))
        frame.alpha_composite(halo)

        # Flowing layered sine-wave ribbons
        waves_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        wdraw = ImageDraw.Draw(waves_layer)

        wave_configs = [
            (tuple(self._cur_c1) + (165,), 3, 1.0, 0.0),
            (tuple(self._cur_c2) + (155,), 2, -1.25, 1.9),
            (tuple(self._cur_c3) + (140,), 4, 0.85, 3.7),
        ]

        base_radius = 60.0 * self._cur_scale
        steps = 72
        for color, lobes, speed_mul, phase_off in wave_configs:
            pts = []
            for i in range(steps):
                theta = (2.0 * math.pi * i) / steps
                wobble = math.sin(lobes * theta + self._phase * speed_mul + phase_off) * self._cur_amp
                wobble += math.cos((lobes - 1) * theta - self._phase * 0.7) * (self._cur_amp * 0.4)
                rad = base_radius + wobble
                pts.append((cx + rad * math.cos(theta), cy + rad * math.sin(theta)))
            wdraw.polygon(pts, outline=color, width=5)

        waves_layer = waves_layer.filter(ImageFilter.GaussianBlur(radius=2.2))
        frame.alpha_composite(waves_layer)

        # Crisp luminous center sphere with subtle rim shadow
        core_r = int(53 * self._cur_scale)
        cdraw = ImageDraw.Draw(frame)
        cdraw.ellipse(
            (cx - core_r - 2, cy - core_r - 2, cx + core_r + 2, cy + core_r + 2),
            fill=(226, 232, 240, 210),
        )
        cdraw.ellipse(
            (cx - core_r, cy - core_r, cx + core_r, cy + core_r),
            fill=(255, 255, 255, 255),
        )

        # Center sparkle cluster (✦) matching the reference orb
        sparkle_pulse = 1.0 + 0.08 * math.sin(self._phase * 1.4)
        self._draw_sparkle(cdraw, cx + 3, cy + 2, 13 * sparkle_pulse, (59, 130, 246, 245))
        self._draw_sparkle(cdraw, cx - 10, cy + 7, 7 * sparkle_pulse, (79, 70, 229, 230))
        self._draw_sparkle(cdraw, cx - 8, cy - 11, 4.5 * sparkle_pulse, (6, 182, 212, 235))

        return ImageTk.PhotoImage(frame)

    @staticmethod
    def _draw_sparkle(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, color):
        inner = r * 0.32
        pts = [
            (x, y - r),
            (x + inner, y - inner),
            (x + r, y),
            (x + inner, y + inner),
            (x, y + r),
            (x - inner, y + inner),
            (x - r, y),
            (x - inner, y - inner),
        ]
        draw.polygon(pts, fill=color)

    def _animate_orb(self):
        if self._closing:
            return

        target = self.STATE_PARAMS[self._state]
        t = 0.14  # Smooth easing factor per frame
        self._cur_amp = _lerp(self._cur_amp, target["amp"], t)
        self._cur_speed = _lerp(self._cur_speed, target["speed"], t)
        self._cur_scale = _lerp(self._cur_scale, target["scale"], t)
        self._cur_halo_alpha = _lerp(self._cur_halo_alpha, target["halo_alpha"], t)
        self._cur_c1 = list(_lerp_color(self._cur_c1, target["ring_c1"], t))
        self._cur_c2 = list(_lerp_color(self._cur_c2, target["ring_c2"], t))
        self._cur_c3 = list(_lerp_color(self._cur_c3, target["ring_c3"], t))

        self._phase += self._cur_speed
        self._orb_photo = self._render_orb_frame()

        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), self._orb_size)
        h = max(self.canvas.winfo_height(), self._orb_size)
        self.canvas.create_image(w / 2, h / 2, image=self._orb_photo)

        self.root.after(33, self._animate_orb)

    def _set_state(self, state: str, status_text: str, status_color: str, busy: bool):
        self._state = state
        self._is_busy = busy
        self.status_lbl.config(text=status_text, fg=status_color)
        btn_state = "disabled" if busy else "normal"
        self.ask_btn.config(state=btn_state)
        self.send_btn.config(state=btn_state)

    def _append_log(self, tag: str, message: str):
        self.text.configure(state="normal")
        self.text.insert(END, message + "\n", tag)
        self.text.see(END)
        self.text.configure(state="disabled")

    def _run_action(self, query_text: str):
        with self._action_lock:
            bot_reply = action.Action(query_text)
        self.root.after(0, lambda: self._on_action_done(bot_reply))

    def _on_action_done(self, bot_reply):
        if bot_reply is not None:
            self._append_log("bot", f"Assistant: {bot_reply}")
        self._set_state("idle", "● Ready", GREEN_ONLINE, busy=False)
        if bot_reply in ("ok sir", "exit"):
            self._fade_out_and_close()

    def user_send(self):
        if self._is_busy:
            return
        send = self.entry.get().strip()
        if not send:
            return
        self.entry.delete(0, END)
        self._append_log("user", f"You: {send}")
        self._set_state("processing", "● Thinking...", INDIGO_ACCENT, busy=True)
        threading.Thread(target=self._run_action, args=(send,), daemon=True).start()

    def ask(self):
        if self._is_busy:
            return
        self._set_state("listening", "● Listening...", SKY_ACCENT, busy=True)

        def worker():
            with self._action_lock:
                ask_val = spech_to_text.spech_to_text()
            if not ask_val:
                self.root.after(0, self._on_voice_failed)
                return
            self.root.after(0, lambda: self._on_voice_heard(ask_val))
            with self._action_lock:
                bot_val = action.Action(ask_val)
            self.root.after(0, lambda: self._on_action_done(bot_val))

        threading.Thread(target=worker, daemon=True).start()

    def _on_voice_heard(self, ask_val: str):
        self._append_log("user", f"You: {ask_val}")
        self._set_state("processing", "● Thinking...", INDIGO_ACCENT, busy=True)

    def _on_voice_failed(self):
        self._append_log("sys", "Could not understand audio or no microphone detected.")
        self._set_state("idle", "● Ready", GREEN_ONLINE, busy=False)

    def delete_text(self):
        self.text.configure(state="normal")
        self.text.delete("1.0", END)
        self.text.configure(state="disabled")


if __name__ == "__main__":
    root = Tk()
    app = JarvisGUI(root)
    root.mainloop()
