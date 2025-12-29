import tkinter as tk
from db_setup import create_tables
from login_frame import LoginFrame
from register_frame import RegisterFrame
from customer_frame import CustomerFrame
from owner_frame import OwnerFrame
from PIL import Image, ImageTk  # For handling the wallpaper

create_tables()  # ensure DB exists

class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gourmet Chicken System")
        self.geometry("900x600")
        self.resizable(False, False)
        self.user_id = None
        self.username = None

        # Set wallpaper
        self.bg_image = Image.open("wallpaper2.jpg")  # Make sure wallpaper.jpg is in the same directory as your main.py file
        self.bg_image = self.bg_image.resize((900, 600), Image.Resampling.LANCZOS)  # Resize to fit the window
        self.bg_photo = ImageTk.PhotoImage(self.bg_image)

        # Create a label to display the wallpaper
        self.bg_label = tk.Label(self, image=self.bg_photo)
        self.bg_label.place(relwidth=1, relheight=1)

        # Store references for frame switching
        self.login_frame_class = LoginFrame

        # Initialize frames
        self.frames = {}
        for F in (LoginFrame, RegisterFrame, CustomerFrame, OwnerFrame):
            frame = F(self)
            self.frames[F] = frame
            frame.place(relwidth=1, relheight=1)

        self.show_frame(LoginFrame)

    def show_frame(self, frame_class):
        frame = self.frames[frame_class]
        frame.tkraise()

if __name__ == "__main__":
    app = MainApp()
    app.mainloop()
