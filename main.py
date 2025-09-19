import os
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import random
from PIL import Image, ImageTk

# GLOBAL_TIME is now a placeholder, it will be set by the user
GLOBAL_TIME = 5 * 60

# Supported image extensions
EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".bmp")

# Cache file name
CACHE_FILE = ".image_viewer_cache.txt"

class ImageViewer:
    # ... (No changes to this class)
    def __init__(self, master, folder, time_in_minutes):
        self.master = master
        self.folder = folder
        self.files = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(EXTENSIONS)]
        self.index = random.randint(0, len(self.files) - 1)
        self.played_indices = [self.index]
        self.image_number = 0
        self.pause_not_active = True
        self.auto_next = False
        self.timer_id = None
        
        if not self.files:
            messagebox.showerror("Error", "No images found in the selected folder.")
            master.destroy()
            return

        self.label = tk.Label(master)
        self.label.pack(side="top", fill="both", expand=True)

        control_frame = tk.Frame(master)
        control_frame.pack(side="bottom", fill="x", padx=10, pady=5)

        self.timer_label = tk.Label(control_frame, text="00:00", font=("Helvetica", 20))
        self.timer_label.pack(side="right", padx=10)

        btn_prev = tk.Button(control_frame, text="Previous", command=self.prev_image)
        btn_prev.pack(side="left")

        btn_pause = tk.Button(control_frame, text="Pause/Unpause", command=self.toggle_pause)
        btn_pause.pack(side="left", padx=5)

        self.btn_auto = tk.Button(control_frame, text="Auto", command=self.toggle_auto, bg="red", activebackground="red")
        self.btn_auto.pack(side="left", padx=5)

        btn_next = tk.Button(control_frame, text="Next", command=self.next_image)
        btn_next.pack(side="left")

        master.bind("<Left>", lambda event: self.prev_image())
        master.bind("<Right>", lambda event: self.next_image())
        

        self.gesture_time = time_in_minutes * 60
        self.time_left = self.gesture_time
        self.overtime = 0
        
        self.master.after(100, self.start_viewer)

    def toggle_pause(self):
        self.pause_not_active = not self.pause_not_active
    
    def toggle_auto(self):
        self.auto_next = not self.auto_next
        if self.auto_next:
            self.btn_auto.config(bg="green", activebackground="green")
        else:
            self.btn_auto.config(bg="red", activebackground="red")
        
    def update_timer(self):
        if not self.pause_not_active:
            self.timer_id = self.master.after(1000, self.update_timer)
            return

        if self.time_left > 0:
            mins, secs = divmod(self.time_left, 60)
            self.timer_label.config(text=f"{mins:02d}:{secs:02d}", fg="black")
            self.time_left -= 1
            self.timer_id = self.master.after(1000, self.update_timer)
        else:
            if self.auto_next:
                self.next_image()
            else:
                self.update_timer_overtime()

    def update_timer_overtime(self):
        if self.timer_id:
            self.master.after_cancel(self.timer_id)

        if self.time_left > 0:
            self.overtime = 0
            self.update_timer()
            return

        mins, secs = divmod(self.overtime, 60)
        self.timer_label.config(text=f"OVERTIME!! {mins:02d}:{secs:02d}", fg="red")

        if self.pause_not_active:
            self.overtime += 1
            self.timer_id = self.master.after(1000, self.update_timer_overtime)
        
        if self.auto_next:
            self.next_image()

    def show_image(self, idx):
        display_width = self.master.winfo_width()
        display_height = self.master.winfo_height() - 60
        image = Image.open(self.files[idx])
        original_width, original_height = image.size
        ratio = min(display_width / original_width, display_height / original_height)
        new_width = int(original_width * ratio)
        new_height = int(original_height * ratio)
        resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        tk_image = ImageTk.PhotoImage(resized_image)
        self.label.config(image=tk_image)
        self.label.image = tk_image

    def next_image(self):
        if self.image_number < len(self.played_indices) - 1:
            self.image_number += 1
            self.index = self.played_indices[self.image_number]
        else:
            unplayed = [i for i in range(len(self.files)) if i not in self.played_indices]
            if not unplayed:
                self.played_indices = []
                unplayed = [i for i in range(len(self.files))]
            self.index = random.choice(unplayed)
            self.played_indices.append(self.index)
            self.image_number = len(self.played_indices) - 1
            
        self.show_image(self.index)
        self.time_left = self.gesture_time
        if self.auto_next:
            if self.timer_id:
                self.master.after_cancel(self.timer_id)
            self.timer_id = self.master.after(1000, self.update_timer)

    def prev_image(self):
        if self.image_number > 0:
            self.image_number -= 1
            self.index = self.played_indices[self.image_number]
            self.show_image(self.index)
        self.time_left = self.gesture_time

    def start_viewer(self):
        self.show_image(self.index)
        self.update_timer()

# --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# ... (rest of the code remains the same)

class SetupScreen:
    def __init__(self, master):
        self.master = master
        self.master.title("Setup")
        
        self.folder_path = None
        self.time_minutes = tk.IntVar(value=5)

        # Load cached settings before setting up the UI
        self.load_cache()

        folder_frame = tk.Frame(master)
        folder_frame.pack(padx=20, pady=10)

        # Use the cached folder path if available
        initial_folder_text = "No folder selected"
        if self.folder_path:
            initial_folder_text = f"Selected: {os.path.basename(self.folder_path)}"
            # master.bind("<Enter>", lambda event: self.start_viewer())

        self.folder_label = tk.Label(folder_frame, text=initial_folder_text, wraplength=300)
        self.folder_label.pack(side="left", padx=5)

        btn_select_folder = tk.Button(folder_frame, text="Select Folder", command=self.select_folder)
        btn_select_folder.pack(side="right")
        
        time_frame = tk.Frame(master)
        time_frame.pack(padx=20, pady=10)

        

        tk.Label(time_frame, text="Time per image (minutes):").pack(side="left")

        self.time_spinbox = ttk.Spinbox(time_frame, from_=1, to=60, textvariable=self.time_minutes, wrap=True, width=5)
        self.time_spinbox.pack(side="right")

        self.btn_start = tk.Button(master, text="Start Viewer", command=self.start_viewer)
        self.btn_start.pack(pady=20)

        # Disable the start button initially if no valid path is found in the cache
        if not self.folder_path:
            self.btn_start.config(state=tk.DISABLED)

    def load_cache(self):
        """Loads the last selected folder and time from a cache file."""
        if os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, "r") as f:
                    lines = f.readlines()
                    if len(lines) >= 2:
                        cached_folder = lines[0].strip()
                        cached_time_str = lines[1].strip()
                        if os.path.isdir(cached_folder):
                            self.folder_path = cached_folder
                            # This is the key change!
                            # Since a valid path was loaded, we enable the start button
                            if hasattr(self, 'btn_start'):
                                self.btn_start.config(state=tk.NORMAL)
                        try:
                            cached_time = int(cached_time_str)
                            if 1 <= cached_time <= 60:
                                self.time_minutes.set(cached_time)
                        except (ValueError, tk.TclError):
                            pass
            except IOError:
                # Handle potential file access errors gracefully
                pass

    def save_cache(self):
        """Saves the current folder and time to a cache file."""
        if self.folder_path and self.time_minutes.get() > 0:
            with open(CACHE_FILE, "w") as f:
                f.write(f"{self.folder_path}\n")
                f.write(f"{self.time_minutes.get()}\n")

    def select_folder(self):
        self.folder_path = filedialog.askdirectory(title="Select folder containing images")
        if self.folder_path:
            self.folder_label.config(text=f"Selected: {os.path.basename(self.folder_path)}")
            self.btn_start.config(state=tk.NORMAL)  # Enable the button
        else:
            self.folder_label.config(text="No folder selected")
            self.btn_start.config(state=tk.DISABLED) # Disable if the user cancels
    
    def start_viewer(self):
        # The validation check is now redundant but can be kept as a fail-safe
        if not self.folder_path:
            messagebox.showerror("Error", "Please select a folder.")
            return

        try:
            time_value = self.time_minutes.get()
            if time_value <= 0:
                raise ValueError
        except (ValueError, tk.TclError):
            messagebox.showerror("Error", "Please enter a valid time (a number greater than 0).")
            return

        self.save_cache()
        self.master.destroy()
        
        main_root = tk.Tk()
        main_root.attributes('-fullscreen', True)
        ImageViewer(main_root, self.folder_path, time_value)
        main_root.mainloop()

# ... (rest of the code remains the same)

if __name__ == "__main__":
    print("Launching Setup Screen...")
    setup_root = tk.Tk()
    app = SetupScreen(setup_root)
    setup_root.mainloop()