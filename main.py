import os
import tkinter as tk
from tkinter import filedialog
import random
from PIL import Image, ImageTk

GLOBAL_TIME = 5 * 60

# Set the folder path containing images
FOLDER_PATH = filedialog.askdirectory(title="Select folder containing images")
if not FOLDER_PATH:
    print("No folder selected.")
    exit()

# Supported image extensions
EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".bmp")

class ImageViewer:
    def __init__(self, master, folder):
        self.master = master
        self.folder = folder
        self.files = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(EXTENSIONS)]
        self.index =  random.randint(0, len(self.files) - 1)
        self.played_indices = [self.index]
        self.image_number = 0
        self.pause_not_active = True
        self.auto_next = False
        self.timer_id = None

        
        if not self.files:
            print("No images found in the folder.")
            return
        

        self.label = tk.Label(master)
        self.label.pack()

        btn_prev = tk.Button(master, text="Previous", command=self.prev_image)
        btn_prev.pack(side="left")

        btn_pause = tk.Button(master, text="Pause/Unpause", command=self.toggle_pause)
        btn_pause.pack(side="right", padx=5)

        self.btn_auto = tk.Button(master, text="Auto", command=self.toggle_auto, bg="red", activebackground="red")
        self.btn_auto.pack(side="right", padx=5)

        btn_next = tk.Button(master, text="Next", command=self.next_image)
        btn_next.pack(side="right")

        # Bind left and right arrow keys to navigation methods
        master.bind("<Left>", lambda event: self.prev_image())
        master.bind("<Right>", lambda event: self.next_image())

        # Timer variables
        self.gesture_time = GLOBAL_TIME
        self.time_left = self.gesture_time  # 5 minutes in seconds
        self.overtime = 0

        # Timer label at the bottom
        self.timer_label = tk.Label(master, text="05:00", font=("Helvetica", 14))
        self.timer_label.pack(side="bottom", padx=5)
        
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
        # Cancel any existing timer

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
            # Store the ID of the new timer
            self.timer_id = self.master.after(1000, self.update_timer_overtime)
        
        if self.auto_next:
            self.next_image()

            
    def show_image(self, idx):
        display_width = self.master.winfo_width()
        display_height = self.master.winfo_height() - 60  # Subtracting for button area

        # Open and get original image dimensions
        image = Image.open(self.files[idx])
        original_width, original_height = image.size

        # Calculate the ratio for scaling
        ratio = min(display_width / original_width, display_height / original_height)
        new_width = int(original_width * ratio)
        new_height = int(original_height * ratio)

        # Resize the image to fit the new dimensions
        resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        tk_image = ImageTk.PhotoImage(resized_image)

        # Update the label with the resized image
        self.label.config(image=tk_image)
        self.label.image = tk_image

    def next_image(self):
        # Move to the next image in the played list if available
        if self.image_number < len(self.played_indices) - 1:
            self.image_number += 1
            self.index = self.played_indices[self.image_number]
        else:
            # Get a list of unplayed indices
            unplayed = [i for i in range(len(self.files)) if i not in self.played_indices]
            
            if not unplayed:
                # All images have been played, so reset the list
                self.played_indices = []
                unplayed = [i for i in range(len(self.files))]

            # Select a random index from the unplayed list
            self.index = random.choice(unplayed)
            self.played_indices.append(self.index)
            self.image_number = len(self.played_indices) - 1
            
        self.show_image(self.index)
        self.time_left = self.gesture_time
        # Restart the timer after changing the image
        if self.auto_next:
            if self.timer_id:
                self.master.after_cancel(self.timer_id)
            self.timer_id = self.master.after(1000, self.update_timer)

    def prev_image(self):
        # Check if there is a previous image to go back to
        if self.image_number > 0:
            self.image_number -= 1
            self.index = self.played_indices[self.image_number]
            self.show_image(self.index)
        self.time_left = self.gesture_time

    def start_viewer(self):
        # This method is called after the window is drawn
        self.show_image(self.index)

        # Start countdown
        self.update_timer()

if __name__ == "__main__":
    print("Select Folder")
    root = tk.Tk()
    root.attributes('-fullscreen', True)
    viewer = ImageViewer(root, FOLDER_PATH)
    root.mainloop()
