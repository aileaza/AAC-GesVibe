import os
import tkinter as tk
from tkinter import filedialog
import random
from PIL import Image, ImageTk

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
        self.index = 0
        self.played_indices = []
        self.image_number = 0
        
        if not self.files:
            print("No images found in the folder.")
            return

        self.label = tk.Label(master)
        self.label.pack()
        self.show_image(self.index)

        btn_prev = tk.Button(master, text="Previous", command=self.prev_image)
        btn_prev.pack(side="left")

        btn_next = tk.Button(master, text="Next", command=self.next_image)
        btn_next.pack(side="right")

        # Bind left and right arrow keys to navigation methods
        master.bind("<Left>", lambda event: self.prev_image())
        master.bind("<Right>", lambda event: self.next_image())
        

    def show_image(self, idx):
        # Estimate navigation button area - e.g. 60 pixels height for bottom buttons
        button_area_height = 60  # adjust based on button size/layout

        # Get available area for the image
        display_width = self.master.winfo_width()
        display_height = self.master.winfo_height() - button_area_height
        if display_width < 100 or display_height < 100:
            display_width, display_height = 800, 540  # reserve button space

        image = Image.open(self.files[idx])
        image.thumbnail((display_width, display_height), Image.Resampling.LANCZOS)
        tk_image = ImageTk.PhotoImage(image)
        self.label.config(image=tk_image)
        self.label.image = tk_image

    def next_image(self):
        try:
            while self.index in self.played_indices:
                self.index = random.randint(0, len(self.files) - 1)
            self.played_indices.append(self.index)
            self.show_image(self.played_indices[self.image_number])
            self.image_number += 1
            print(self.image_number)
        except:
            print("Exception")
            print(self.image_number)
    
    def prev_image(self):
        if self.image_number > 0:
            self.image_number = (self.image_number - 1) 
        self.show_image(self.played_indices[self.image_number])

if __name__ == "__main__":
    root = tk.Tk()
    viewer = ImageViewer(root, FOLDER_PATH)
    root.mainloop()
