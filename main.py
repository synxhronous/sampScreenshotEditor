import tkinter as tk
from tkinter import filedialog, colorchooser
from PIL import Image, ImageTk, ImageDraw, ImageFont
import webbrowser


class MemeEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("SAMP Screenshot Editor by synxhronous")
        self.root.state("zoomed")  # fullscreen (Windows)

        # Layout pakai PanedWindow biar fleksibel
        self.paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.paned.pack(fill="both", expand=True)

        # --- Frame kiri (preview) ---
        self.frame_left = tk.Frame(self.paned, bg="black")
        self.paned.add(self.frame_left)

        self.canvas = tk.Label(self.frame_left, bg="black")
        self.canvas.pack(fill="both", expand=True)

        # --- Frame kanan (editor) ---
        self.frame_right = tk.Frame(self.paned, width=350)
        self.paned.add(self.frame_right)

        # Upload image row
        upload_row = tk.Frame(self.frame_right)
        upload_row.pack(pady=5, fill="x")
        tk.Label(upload_row, text="Choose Image:").pack(side="left", padx=2)
        tk.Button(upload_row, text="Upload Image", command=self.load_image).pack(side="left", padx=2)

        # Text editor + scrollbar
        tk.Label(self.frame_right, text="SAMP Text Editor:", anchor="w", justify="left").pack(fill="x")
        text_frame = tk.Frame(self.frame_right)
        text_frame.pack(pady=5, fill="both", expand=False)

        self.text_editor = tk.Text(text_frame, height=10, width=30, wrap="word")
        self.text_editor.pack(side="left", fill="both", expand=True)

        # >>> Tambahin default value
        default_text = """* Jean Pierre leaning on his truck.
Jean Pierre: Nice weather today."""
        self.text_editor.insert("1.0", default_text)

        scroll = tk.Scrollbar(text_frame, command=self.text_editor.yview)
        scroll.pack(side="right", fill="y")
        self.text_editor.config(yscrollcommand=scroll.set)

        self.text_editor.bind("<KeyRelease>", lambda e: self.update_preview())

        # --- Row 1: Font + Color ---
        row1 = tk.Frame(self.frame_right)
        row1.pack(pady=5, fill="x")

        tk.Label(row1, text="Font Size:").pack(side="left", padx=2)
        self.font_size = tk.IntVar(value=30)
        font_spin = tk.Spinbox(row1, from_=10, to=100, width=5, textvariable=self.font_size)
        font_spin.pack(side="left", padx=2)
        self.font_size.trace_add("write", lambda *args: self.update_preview())

        tk.Label(row1, text="Text Color:").pack(side="left", padx=2)
        self.color_entry = tk.Entry(row1, width=8)
        self.color_entry.insert(0, "#ffffff")
        self.color_entry.pack(side="left", padx=2)
        tk.Button(row1, text="Pick", command=self.pick_color).pack(side="left", padx=2)

        # --- Row 2: Stroke ---
        row2 = tk.Frame(self.frame_right)
        row2.pack(pady=5, fill="x")

        tk.Label(row2, text="Stroke Size:").pack(side="left", padx=2)
        self.stroke_size = tk.IntVar(value=4)  # default 4
        stroke_spin = tk.Spinbox(row2, from_=0, to=10, width=5, textvariable=self.stroke_size)
        stroke_spin.pack(side="left", padx=2)
        self.stroke_size.trace_add("write", lambda *args: self.update_preview())

        # --- Row 3: Margin Left + Top ---
        row3 = tk.Frame(self.frame_right)
        row3.pack(pady=5, fill="x")

        tk.Label(row3, text="Margin Left:").pack(side="left", padx=2)
        self.margin_left = tk.IntVar(value=35)  # default 35
        left_spin = tk.Spinbox(row3, from_=0, to=1000, width=6, textvariable=self.margin_left)
        left_spin.pack(side="left", padx=2)
        self.margin_left.trace_add("write", lambda *args: self.update_preview())

        tk.Label(row3, text="Margin Top:").pack(side="left", padx=2)
        self.margin_top = tk.IntVar(value=30)  # default 30
        top_spin = tk.Spinbox(row3, from_=0, to=1000, width=6, textvariable=self.margin_top)
        top_spin.pack(side="left", padx=2)
        self.margin_top.trace_add("write", lambda *args: self.update_preview())

        # Save Button
        tk.Button(self.frame_right, text="Save Image", command=self.save_output).pack(pady=10)

        # Buy Me a Coffee Button
        tk.Button(self.frame_right, text="☕ Buy Me a Coffee", fg="white", bg="#ff813f",
                  command=lambda: webbrowser.open("https://synxhronous.github.io/donateme/")).pack(pady=5, fill="x")

        # User Guide Box
        guide_frame = tk.LabelFrame(self.frame_right, text="User Guide", padx=5, pady=5)
        guide_frame.pack(fill="both", expand=True, padx=5, pady=10)

        guide_text = (
            "How to Use:\n"
            "1. Klik 'Upload Image' untuk memilih gambar yang ingin diedit.\n"
            "2. Tulis teks di kotak editor. Gunakan Enter untuk baris baru.\n"
            "   - Tambahkan * di awal teks untuk warna roleplay (ungu muda).\n"
            "3. Atur ukuran font, warna teks, dan ketebalan stroke.\n"
            "4. Gunakan Margin Left/Top untuk mengatur posisi teks.\n"
            "5. Klik 'Save Image' untuk menyimpan hasil editan.\n\n"
            "Tips:\n"
            "- Gunakan stroke hitam agar teks tetap terbaca jelas.\n"
            "- Semua pengaturan bisa dilihat secara real-time di preview kiri.\n"
            "Buy me a coffee, or click button above -> https://synxhronous.github.io/donateme/"
        )
        tk.Label(
            guide_frame,
            text=guide_text,
            justify="left",
            anchor="w",
            wraplength=300  # <<< biar auto-wrap
        ).pack(fill="both")

        # Image state
        self.img = None
        self.display_img = None

        # atur proporsi 3:1
        self.root.after(200, self.resize_panes)

    def resize_panes(self):
        w = self.root.winfo_width()
        self.paned.paneconfig(self.frame_left, minsize=int(w * 0.75))
        self.paned.paneconfig(self.frame_right, minsize=int(w * 0.25))

    def load_image(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
        if path:
            self.img = Image.open(path).convert("RGBA")
            self.update_preview()

    def pick_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.color_entry.delete(0, tk.END)
            self.color_entry.insert(0, color)
            self.update_preview()

    def draw_text_on_image(self, img):
        """gambar teks di atas image"""
        draw = ImageDraw.Draw(img)
        lines = self.text_editor.get("1.0", tk.END).strip().split("\n")
        font = ImageFont.truetype("arial.ttf", self.font_size.get())

        y = self.margin_top.get()
        for line in lines:
            if not line.strip():
                continue

            color = self.color_entry.get()
            if line.startswith("*"):
                color = "#bfa7d2"
                line = line[1:].strip()

            draw.text(
                (self.margin_left.get(), y),
                line,
                font=font,
                fill=color,
                stroke_width=self.stroke_size.get(),
                stroke_fill="black"
            )
            y += self.font_size.get() + 10
        return img

    def update_preview(self):
        if not self.img:
            return

        img_copy = self.img.copy()
        img_copy = self.draw_text_on_image(img_copy)

        preview_w = self.frame_left.winfo_width()
        preview_h = self.frame_left.winfo_height()
        if preview_w < 10 or preview_h < 10:
            preview_w, preview_h = 800, 600

        img_ratio = img_copy.width / img_copy.height
        box_ratio = preview_w / preview_h

        if img_ratio > box_ratio:
            new_w = preview_w
            new_h = int(preview_w / img_ratio)
        else:
            new_h = preview_h
            new_w = int(preview_h * img_ratio)

        resized = img_copy.resize((new_w, new_h), Image.LANCZOS)

        bg = Image.new("RGB", (preview_w, preview_h), "black")
        pos = ((preview_w - new_w) // 2, (preview_h - new_h) // 2)
        bg.paste(resized, pos)

        self.display_img = ImageTk.PhotoImage(bg)
        self.canvas.config(image=self.display_img)
        self.canvas.image = self.display_img

    def save_output(self):
        if not self.img:
            return
        save_path = filedialog.asksaveasfilename(defaultextension=".png",
                                                 filetypes=[("PNG files", "*.png")])
        if save_path:
            img_copy = self.img.copy()
            img_copy = self.draw_text_on_image(img_copy)
            img_copy.save(save_path)


if __name__ == "__main__":
    root = tk.Tk()
    app = MemeEditor(root)
    root.mainloop()
