# gui_custom.py
import os
import re
import math
from PIL import Image, ImageTk, ImageFilter, ImageEnhance
import customtkinter as ctk
import tkinter as tk

# ---------------------------
# Theme Config
# ---------------------------
ctk.set_appearance_mode("Light")  # default; user can toggle
ctk.set_default_color_theme("blue")

PRIMARY_BG = "#E9F6FF"
CARD_BG = "#FFFFFF"
GLASS_BG = "#F8FBFF"  # glass-like card color
ACCENT = "#174EA6"
ACCENT_LIGHT = "#4B83E6"
GREEN = "#2BA84A"
TEXT_DARK = "#0A1A2F"

# ---- Correct Logo Path (dynamic relative to this file) ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# path used in this conversation / upload:
LOGO_PATH = os.path.join(BASE_DIR, "mnt", "data", "logo.png")  # <<-- keep file here

# ---------------------------
# Keywords / classifier
# ---------------------------
SPAM_KEYWORDS = ["free", "win", "winner", "offer", "click", "buy now",
                 "limited", "prize", "claim", "discount", "http", "www.", "$"]
THREAT_KEYWORDS = ["kill", "hurt", "attack", "stab", "beat", "destroy",
                   "dead", "shoot", "bomb", "i will find you"]
ABUSE_KEYWORDS = ["idiot", "bastard", "stupid", "dumb", "fool", "asshole", "loser"]
SEXUAL_KEYWORDS = ["sexy", "nude", "naked", "horny", "send pics", "send nudes"]


def find_hits(text, keywords):
    return [k for k in keywords if k in text.lower()]


def classify_with_explanation(text):
    if not text.strip():
        return ("Error", "Please enter a message.")

    if hits := find_hits(text, THREAT_KEYWORDS):
        return ("Threat", f"Threat keywords: {', '.join(hits)}")

    if hits := find_hits(text, ABUSE_KEYWORDS):
        return ("Abusive / Toxic", f"Abusive keywords: {', '.join(hits)}")

    if hits := find_hits(text, SEXUAL_KEYWORDS):
        return ("Sexual / Inappropriate", f"Sexual keywords: {', '.join(hits)}")

    heuristics = []

    if hits := find_hits(text, SPAM_KEYWORDS):
        heuristics.append(f"Spam keywords: {', '.join(hits)}")

    if "http" in text or "www." in text:
        heuristics.append("Contains URL / link")
    if re.search(r"\$\d+|\b(win|won|prize|claim)\b", text.lower()):
        heuristics.append("Contains prize/money terms")

    if heuristics:
        return ("Spam", "; ".join(heuristics))

    return ("Safe / Not Spam", "Message appears normal.")


# ---------------------------
# Utility: make shadow image for logo (PIL)
# ---------------------------
def make_logo_with_shadow(path, size=(120, 120), shadow_radius=8, offset=(6, 6)):
    """
    Returns a PhotoImage with subtle shadow/glow behind the logo.
    If path invalid, returns None.
    """
    if not os.path.exists(path):
        return None
    try:
        img = Image.open(path).convert("RGBA").resize(size, Image.LANCZOS)

        # create shadow
        shadow = Image.new("RGBA", (size[0] + abs(offset[0]) + shadow_radius*2,
                                    size[1] + abs(offset[1]) + shadow_radius*2), (0, 0, 0, 0))
        # paste a blurred alpha of the image as shadow
        alpha = img.split()[-1]
        big_alpha = Image.new("L", shadow.size, 0)
        pos = (shadow_radius, shadow_radius)
        big_alpha.paste(alpha, pos)
        big_alpha = big_alpha.filter(ImageFilter.GaussianBlur(radius=shadow_radius))
        shadow_layer = Image.new("RGBA", shadow.size, (0, 0, 0, 80))
        shadow_layer.putalpha(big_alpha)
        # composite shadow + image
        final = Image.new("RGBA", shadow.size, (255, 255, 255, 0))
        final = Image.alpha_composite(final, shadow_layer)
        final.paste(img, pos, img)
        enhancer = ImageEnhance.Contrast(final)
        final = enhancer.enhance(1.02)
        return ImageTk.PhotoImage(final)
    except Exception:
        return None


# =====================================================
# Full modern dashboard UI
# =====================================================
class SentinelDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SentinelGuard NLP — AI Message Classifier")
        self.geometry("1280x780")
        self.minsize(1024, 700)
        ctk.set_appearance_mode("Light")
        self.configure(fg_color=PRIMARY_BG)

        # store logo image reference
        self.logo_img = None

        # sidebar button refs
        self.btn_home = None
        self.btn_about = None
        self.btn_team = None
        self.btn_exit = None

        self._build_ui()

    def _build_ui(self):
        # Main container for better organization
        main_container = ctk.CTkFrame(self, fg_color=PRIMARY_BG)
        main_container.pack(fill="both", expand=True, padx=12, pady=12)

        # Top header: gradient-like background using a frame
        header = ctk.CTkFrame(main_container, fg_color=PRIMARY_BG, corner_radius=0, height=140)
        header.pack(fill="x", pady=(0, 6))

        # Header content with proper alignment
        header_content = ctk.CTkFrame(header, fg_color=PRIMARY_BG)
        header_content.pack(fill="x", padx=8, pady=8)

        # Left: logo with shadow
        logo_frame = ctk.CTkFrame(header_content, fg_color=PRIMARY_BG)
        logo_frame.pack(side="left", padx=(8, 16), pady=8)

        logo_photo = make_logo_with_shadow(LOGO_PATH, size=(100, 100), shadow_radius=8, offset=(6, 6))
        if logo_photo:
            self.logo_img = logo_photo
            lbl = ctk.CTkLabel(logo_frame, image=self.logo_img, text="")
            lbl.pack(padx=4, pady=2)
        else:
            ctk.CTkLabel(logo_frame, text="BUBT", font=("Arial", 16, "bold"), text_color=ACCENT).pack(padx=4, pady=10)

        # CENTER: University Name (center aligned) + department + project name
        center = ctk.CTkFrame(header_content, fg_color=PRIMARY_BG)
        center.pack(side="left", expand=True, fill="both", pady=8)

        uni_label = ctk.CTkLabel(center, text="Bangladesh University of Business and Technology (BUBT)",
                                 font=("Arial", 20, "bold"), text_color=ACCENT)
        uni_label.pack(anchor="center", pady=(8, 0))

        dept_label = ctk.CTkLabel(center, text="Department of Computer Science and Engineering (CSE)",
                                  font=("Arial", 13), text_color=TEXT_DARK)
        dept_label.pack(anchor="center", pady=(4, 0))

        proj_label = ctk.CTkLabel(center, text="Project name: SentinelGuard NLP — Intelligent Message Classifier",
                                  font=("Arial", 11, "italic"), text_color="#333333")
        proj_label.pack(anchor="center", pady=(2, 8))

        # RIGHT: Dark mode switch + small info
        right_top = ctk.CTkFrame(header_content, fg_color=PRIMARY_BG)
        right_top.pack(side="right", padx=8, pady=8)
        ctk.CTkLabel(right_top, text="Theme:", font=("Arial", 10)).pack(anchor="e")
        self.mode_switch = ctk.CTkSwitch(right_top, text="Dark Mode", command=self.toggle_mode)
        self.mode_switch.pack(anchor="e", pady=(2, 6))

        # title bar (solid accent)
        title_bar = ctk.CTkFrame(main_container, fg_color=ACCENT, height=50, corner_radius=8)
        title_bar.pack(fill="x", pady=(0, 12))
        title_label = ctk.CTkLabel(title_bar, text="Welcome to SentinelGuard NLP",
                                   font=("Arial", 18, "bold"), text_color="white")
        title_label.place(relx=0.5, rely=0.5, anchor="center")

        # main content area
        content = ctk.CTkFrame(main_container, fg_color=PRIMARY_BG)
        content.pack(fill="both", expand=True)

        # Sidebar
        sidebar = ctk.CTkFrame(content, width=240, fg_color="#f7fbff", corner_radius=12)
        sidebar.pack(side="left", fill="y", padx=(0, 12), pady=4)
        sidebar.pack_propagate(False)  # Prevent sidebar from shrinking

        ctk.CTkLabel(sidebar, text="SentinelGuard", font=("Arial", 16, "bold"), text_color=ACCENT).pack(pady=(12, 8))

        # SUPERVISOR card
        sup_card = ctk.CTkFrame(sidebar, fg_color=GLASS_BG, corner_radius=10)
        sup_card.pack(padx=12, pady=(6, 8), fill="x")
        ctk.CTkLabel(sup_card, text="Supervisor", font=("Arial", 11, "bold"), text_color=ACCENT).pack(anchor="w", padx=8, pady=(8, 2))
        ctk.CTkLabel(sup_card, text="Nusrat Sultana\nLecturer, Department of CSE\nBUBT", font=("Arial", 10), justify="left").pack(anchor="w", padx=8, pady=(0, 8))

        # TEAM card
        team_card = ctk.CTkFrame(sidebar, fg_color=GLASS_BG, corner_radius=10)
        team_card.pack(padx=12, pady=(6, 8), fill="x")
        ctk.CTkLabel(team_card, text="Project Done By", font=("Arial", 11, "bold"), text_color=ACCENT).pack(anchor="w", padx=8, pady=(8, 2))
        team_members = (
            "Md. Rahat Ali (20234203019)\n"
            "Md. Mafuz Alam (20234203024)\n"
            "Md. Ridoy Hossen (20234203045)\n"
            "Rukaiya N. Akther (20234203014)\n"
            "Papia Majumdar (20234203040)\n\n"
            "Intake: 45(DH), Sec: 01"
        )
        ctk.CTkLabel(team_card, text=team_members, font=("Arial", 10), justify="left").pack(anchor="w", padx=8, pady=(0, 8))

        # Sidebar navigation buttons (managed active-state)
        # create buttons and keep references
        self.btn_home = ctk.CTkButton(sidebar, text="Home", corner_radius=8,
                                      fg_color=ACCENT, hover_color=ACCENT_LIGHT,
                                      command=lambda: self._on_nav("home"))
        self.btn_home.pack(fill="x", padx=12, pady=(6, 4))

        # default inactive style helper:
        inactive_kwargs = {"fg_color": "#eaf3ff", "hover_color": "#d6e9ff", "text_color": ACCENT}

        self.btn_about = ctk.CTkButton(sidebar, text="About", corner_radius=8,
                                       **inactive_kwargs, command=lambda: self._on_nav("about"))
        self.btn_about.pack(fill="x", padx=12, pady=4)

        self.btn_team = ctk.CTkButton(sidebar, text="Team", corner_radius=8,
                                      **inactive_kwargs, command=lambda: self._on_nav("team"))
        self.btn_team.pack(fill="x", padx=12, pady=4)

        # Exit button should always remain red/danger
        self.btn_exit = ctk.CTkButton(sidebar, text="Exit", corner_radius=8,
                                      fg_color="#f1948a", hover_color="#ee7a6a", command=self.quit)
        self.btn_exit.pack(fill="x", padx=12, pady=(12, 8))

        # Center area (pages)
        self.pages = ctk.CTkFrame(content, fg_color=PRIMARY_BG)
        self.pages.pack(side="left", fill="both", expand=True)

        # Right summary column (small panel)
        right_panel = ctk.CTkFrame(content, width=300, fg_color=GLASS_BG, corner_radius=10)
        right_panel.pack(side="left", fill="y", padx=(12, 0), pady=4)
        right_panel.pack_propagate(False)  # Prevent right panel from shrinking

        ctk.CTkLabel(right_panel, text="Analysis Result", font=("Arial", 14, "bold")).pack(anchor="nw", padx=12, pady=(10, 6))
        self.category_lbl = ctk.CTkLabel(right_panel, text="Category: —", font=("Arial", 13, "bold"), text_color=ACCENT)
        self.category_lbl.pack(anchor="nw", padx=12, pady=(6, 6))
        ctk.CTkLabel(right_panel, text="Explanation:", font=("Arial", 11, "bold")).pack(anchor="nw", padx=12)
        self.expl_box = ctk.CTkTextbox(right_panel, corner_radius=8)
        self.expl_box.pack(fill="both", expand=True, padx=12, pady=(6, 12))
        self.expl_box.configure(state="disabled")

        # build pages (home/about/team)
        self.build_pages()

        # set default active nav = home
        self._set_active_button("home")
        self.show_home()

        # footer (visible on all pages)
        footer = ctk.CTkFrame(main_container, fg_color=PRIMARY_BG)
        footer.pack(fill="x", pady=(6, 0))
        ctk.CTkLabel(footer, text="2025 BUBT — Department of CSE, Intake: 45(DH), Section: 1", font=("Arial", 11)).pack(pady=6)

    # ---------------------------
    def build_pages(self):
        # Home
        self.home_page = ctk.CTkFrame(self.pages, fg_color=PRIMARY_BG)
        # input area card
        input_card = ctk.CTkFrame(self.home_page, fg_color=GLASS_BG, corner_radius=10)
        input_card.pack(fill="both", expand=True, padx=12, pady=12)
        
        ctk.CTkLabel(input_card, text="Type your message to analyze:", font=("Arial", 14, "bold")).pack(anchor="nw", padx=12, pady=(12, 6))
        
        self.textbox = ctk.CTkTextbox(input_card, corner_radius=8)
        self.textbox.pack(fill="both", expand=True, padx=12, pady=(6, 12))
        
        # buttons row
        btn_frame = ctk.CTkFrame(input_card, fg_color=GLASS_BG)
        btn_frame.pack(pady=(0, 12))
        
        self.check_btn = ctk.CTkButton(btn_frame, text="Check Message", width=220, height=44, corner_radius=10, 
                                      fg_color=ACCENT, hover_color=ACCENT_LIGHT, command=self.on_check)
        self.check_btn.pack(side="left", padx=8)
        
        self.clear_btn = ctk.CTkButton(btn_frame, text="Clear", width=140, height=44, corner_radius=10, 
                                      fg_color="#f0f0f0", hover_color="#e0e0e0", text_color=TEXT_DARK, command=self.clear_text)
        self.clear_btn.pack(side="left", padx=8)

        # About
        self.about_page = ctk.CTkFrame(self.pages, fg_color=PRIMARY_BG)
        about_card = ctk.CTkFrame(self.about_page, fg_color=GLASS_BG, corner_radius=10)
        about_card.pack(fill="both", expand=True, padx=12, pady=12)
        
        ctk.CTkLabel(about_card, text="About the Project", font=("Arial", 20, "bold"), text_color=ACCENT).pack(pady=(12, 8))
        
        about_text = (
            "SentinelGuard NLP is an AI-powered message safety system that analyzes text messages\n"
            "and classifies them into: Spam, Threat, Abusive/Toxic, Sexual/Inappropriate or Safe.\n\n"
            "This project uses keyword heuristics for fast on-device detection and can be extended\n"
            "to include ML models (vectorizer/model) for improved accuracy.\n\n"
            "Developed for: CSE-322 (AI & Expert System Lab), BUBT."
        )
        ctk.CTkLabel(about_card, text=about_text, font=("Arial", 12), justify="left").pack(padx=12, pady=(0, 12))

        # Team
        self.team_page = ctk.CTkFrame(self.pages, fg_color=PRIMARY_BG)
        team_card = ctk.CTkFrame(self.team_page, fg_color=GLASS_BG, corner_radius=10)
        team_card.pack(fill="both", expand=True, padx=12, pady=12)
        
        ctk.CTkLabel(team_card, text="Project Team", font=("Arial", 20, "bold"), text_color=ACCENT).pack(pady=(12, 8))
        
        team_info = (
            "Project Done By:\n\n"
            "Md. Rahat Ali (20234203019)\n"
            "Md. Mafuz Alam (20234203024)\n"
            "Md. Ridoy Hossen (20234203045)\n"
            "Rukaiya N. Akther (20234203014)\n"
            "Papia Majumdar (20234203040)\n\n"
            "Intake: 45(DH), Section: 01\nCourse: CSE-322 (AI & Expert System Lab)"
        )
        ctk.CTkLabel(team_card, text=team_info, font=("Arial", 12), justify="left").pack(padx=12, pady=(0, 12))

    # ---------------------------
    # Navigation + active button handling
    # ---------------------------
    def _set_active_button(self, key):
        """Set visual active state for sidebar buttons: 'home', 'about', 'team'"""
        # default inactive style
        inactive_style = {"fg_color": "#eaf3ff", "hover_color": "#d6e9ff", "text_color": ACCENT}
        # active style
        active_style = {"fg_color": ACCENT, "hover_color": ACCENT_LIGHT, "text_color": "white"}

        # apply
        if self.btn_home:
            if key == "home":
                self.btn_home.configure(**active_style)
            else:
                self.btn_home.configure(**inactive_style)
        if self.btn_about:
            if key == "about":
                self.btn_about.configure(**active_style)
            else:
                self.btn_about.configure(**inactive_style)
        if self.btn_team:
            if key == "team":
                self.btn_team.configure(**active_style)
            else:
                self.btn_team.configure(**inactive_style)
        # Exit stays red always; do not change it

    def _on_nav(self, key):
        # update active style and show page
        self._set_active_button(key)
        if key == "home":
            self.show_home()
        elif key == "about":
            self.show_about()
        elif key == "team":
            self.show_team()

    def show_home(self):
        self.about_page.pack_forget()
        self.team_page.pack_forget()
        self.home_page.pack(fill="both", expand=True)

    def show_about(self):
        self.home_page.pack_forget()
        self.team_page.pack_forget()
        self.about_page.pack(fill="both", expand=True)

    def show_team(self):
        self.home_page.pack_forget()
        self.about_page.pack_forget()
        self.team_page.pack(fill="both", expand=True)

    # ---------------------------
    # actions
    # ---------------------------
    def on_check(self):
        text = self.textbox.get("0.0", "end").strip()
        cat, expl = classify_with_explanation(text)
        # set category color mapping
        color_map = {
            "Threat": "#FF8C00",
            "Abusive / Toxic": "#8B008B",
            "Sexual / Inappropriate": "#8B008B",
            "Spam": "#C62828",
            "Safe / Not Spam": "#1B8F4F",
            "Error": "#555555"
        }
        col = color_map.get(cat, "#333333")
        self.category_lbl.configure(text=f"Category: {cat}", text_color=col)
        self.expl_box.configure(state="normal")
        self.expl_box.delete("0.0", "end")
        self.expl_box.insert("0.0", expl)
        self.expl_box.configure(state="disabled")
        # small highlight animation for result
        self._flash_widget(self.category_lbl)

    def _flash_widget(self, widget, times=4):
        # simple color flash
        orig = widget.cget("text_color")
        def step(i=0):
            if i >= times:
                widget.configure(text_color=orig)
                return
            widget.configure(text_color="white" if i % 2 == 0 else orig)
            self.after(150, lambda: step(i+1))
        step(0)

    def clear_text(self):
        self.textbox.delete("0.0", "end")
        self.expl_box.configure(state="normal")
        self.expl_box.delete("0.0", "end")
        self.expl_box.configure(state="disabled")
        self.category_lbl.configure(text="Category: —", text_color=ACCENT)

    def toggle_mode(self):
        # using the switch state
        mode = "Dark" if self.mode_switch.get() else "Light"
        ctk.set_appearance_mode(mode)

    def dummy_export(self):
        # placeholder kept but not used (export button removed)
        tk.messagebox.showinfo("Export", "Export to PDF/CSV feature will be added.\n(This is a placeholder.)")


# ---------------------------
# Run App
# ---------------------------
if __name__ == "__main__":
    app = SentinelDashboard()
    app.mainloop()