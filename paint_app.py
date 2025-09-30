import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
import sys

# Try to import Pillow for saving to PNG. If not available, we'll fall back to PostScript.
try:
    from PIL import Image, ImageGrab, ImageOps
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

class SimplePaint:
    def __init__(self, root):
        self.root = root
        root.title("Simple Paint App")
        root.resizable(False, False)

        # Tools frame
        tools = tk.Frame(root, padx=5, pady=5)
        tools.pack(side=tk.TOP, fill=tk.X)

        # Color buttons
        self.color = "#000000"
        preset_colors = ["#000000", "#ff0000", "#00aa00", "#0000ff", "#ff9900", "#8a2be2", "#ffffff"]
        for c in preset_colors:
            b = tk.Button(tools, bg=c, width=2, command=lambda col=c: self.set_color(col))
            b.pack(side=tk.LEFT, padx=2)

        tk.Button(tools, text="Choose...", command=self.choose_color).pack(side=tk.LEFT, padx=6)

        # Brush size
        tk.Label(tools, text="Brush:").pack(side=tk.LEFT, padx=(12,2))
        self.brush_size = tk.IntVar(value=5)
        tk.Scale(tools, from_=1, to=50, orient=tk.HORIZONTAL, variable=self.brush_size, length=120).pack(side=tk.LEFT)

        # Buttons
        tk.Button(tools, text="Clear", command=self.clear_canvas).pack(side=tk.LEFT, padx=6)
        tk.Button(tools, text="Save", command=self.save_canvas).pack(side=tk.LEFT, padx=6)
        tk.Button(tools, text="Quit", command=root.quit).pack(side=tk.RIGHT, padx=6)

        # Canvas
        self.canvas_width = 800
        self.canvas_height = 600
        self.canvas = tk.Canvas(root, bg="white", width=self.canvas_width, height=self.canvas_height, bd=2, relief=tk.SUNKEN)
        self.canvas.pack(padx=8, pady=8)

        # Drawing state
        self.last_x = None
        self.last_y = None

        # Bind mouse events
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)

    def set_color(self, col):
        self.color = col

    def choose_color(self):
        chosen = colorchooser.askcolor(color=self.color, title="Choose brush color")
        if chosen and chosen[1]:
            self.color = chosen[1]

    def on_button_press(self, event):
        self.last_x, self.last_y = event.x, event.y
        # Draw a point (fills single clicks)
        r = self.brush_size.get() // 2
        if r < 1: r = 1
        self.canvas.create_oval(event.x - r, event.y - r, event.x + r, event.y + r,
                                fill=self.color, outline=self.color)

    def on_move(self, event):
        x, y = event.x, event.y
        size = self.brush_size.get()
        if self.last_x is not None and self.last_y is not None:
            # draw line segment from last to current
            self.canvas.create_line(self.last_x, self.last_y, x, y,
                                    width=size, fill=self.color,
                                    capstyle=tk.ROUND, smooth=True)
        self.last_x, self.last_y = x, y

    def on_button_release(self, event):
        self.last_x = None
        self.last_y = None

    def clear_canvas(self):
        if messagebox.askyesno("Clear", "Clear the canvas?"):
            self.canvas.delete("all")

    def save_canvas(self):
        filetypes = [("PNG image", "*.png"), ("PostScript", "*.ps"), ("All files", "*.*")]
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=filetypes)
        if not path:
            return

        if PIL_AVAILABLE:
            # For cross-platform, grab the canvas area by its window coordinates
            # Update the GUI so coordinates are correct
            self.root.update()

            # Get absolute coordinates of the canvas on the screen
            x = self.canvas.winfo_rootx()
            y = self.canvas.winfo_rooty()
            x1 = x + self.canvas.winfo_width()
            y1 = y + self.canvas.winfo_height()

            # Use ImageGrab to capture the canvas area
            try:
                im = ImageGrab.grab(bbox=(x, y, x1, y1))
                # If user wants white background where there's transparency, flatten:
                im = im.convert("RGB")
                im.save(path)
                messagebox.showinfo("Saved", f"Image saved to:\n{path}")
            except Exception as e:
                messagebox.showerror("Error", f"Saving failed: {e}\nAttempting PostScript fallback.")
                self._save_postscript_fallback(path)
        else:
            # Pillow not available: save as PostScript (.ps)
            self._save_postscript_fallback(path)

    def _save_postscript_fallback(self, path):
        try:
            # Tkinter canvas can be saved as postscript
            ps_path = path if path.lower().endswith(".ps") else path + ".ps"
            self.canvas.postscript(file=ps_path)
            messagebox.showinfo("Saved", f"PostScript saved to:\n{ps_path}\n(Use an image tool to convert to PNG if needed)")
        except Exception as e:
            messagebox.showerror("Error", f"PostScript save failed: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SimplePaint(root)
    # Helpful size hint
    root.geometry(f"{app.canvas_width+30}x{app.canvas_height+120}")
    root.mainloop()
