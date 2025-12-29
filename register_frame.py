import tkinter as tk
from tkinter import messagebox
from db_setup import get_db_connection
from PIL import Image, ImageTk

class RegisterFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.config(bg="#f0f2f5")
        
         # Set wallpaper
        self.bg_image = Image.open("wallpaper2.jpg")  # Ensure wallpaper.jpg is in the same directory as your main.py file
        self.bg_image = self.bg_image.resize((900, 600), Image.Resampling.LANCZOS)  # Resize to fit the window
        self.bg_photo = ImageTk.PhotoImage(self.bg_image)

        # Create a label to display the wallpaper
        self.bg_label = tk.Label(self, image=self.bg_photo)
        self.bg_label.place(relwidth=1, relheight=1)  # Make the background cover the entire frame

        # Title
        tk.Label(self, text="Register New Customer",
                 font=("Helvetica", 28, "bold"),
                 bg="#f0f2f5", fg="#333").pack(pady=40)

        # Form frame
        form_frame = tk.Frame(self, bg="#f0f2f5")
        form_frame.pack(pady=20)

        # Labels and Entries
        self.name_entry = self.create_labeled_entry(form_frame, "Name", 0)
        self.username_entry = self.create_labeled_entry(form_frame, "Username", 1)
        self.password_entry = self.create_labeled_entry(form_frame, "Password", 2, show="*")
        self.mobile_entry = self.create_labeled_entry(form_frame, "Mobile", 3)

        # Buttons
        btn_style = {"width": 25, "height": 2, "bg": "#4CAF50", "fg": "white",
                     "font": ("Helvetica", 12, "bold"), "bd": 0, "activebackground": "#45a049"}

        self.create_button(self, "Register", self.register, btn_style, pady=15)
        self.create_button(self, "Back to Login", lambda: master.show_frame(master.login_frame_class),
                           {"width": 25, "height": 2, "bg": "#f44336", "fg": "white",
                            "font": ("Helvetica", 12, "bold"), "bd": 0, "activebackground": "#da190b"}, pady=10)

    # Helper: create labeled entry
    def create_labeled_entry(self, parent, text, row, show=None):
        tk.Label(parent, text=text, bg="#f0f2f5", font=("Helvetica", 12)).grid(row=row, column=0, sticky="w", padx=5, pady=10)
        entry = tk.Entry(parent, font=("Helvetica", 12), show=show)
        entry.grid(row=row, column=1, padx=5, pady=10)
        return entry

    # Helper: create button with hover effect
    def create_button(self, parent, text, command, style, pady=5):
        btn = tk.Button(parent, text=text, command=command, **style)
        btn.pack(pady=pady)
        btn.bind("<Enter>", lambda e: btn.config(bg=style.get("activebackground")))
        btn.bind("<Leave>", lambda e: btn.config(bg=style.get("bg")))

    # Register logic
    def register(self):
        name = self.name_entry.get()
        username = self.username_entry.get()
        password = self.password_entry.get()
        mobile = self.mobile_entry.get()

        if not all([name, username, password, mobile]):
            messagebox.showerror("Error", "All fields are required")
            return

        conn, cursor = get_db_connection()
        try:
            cursor.execute(
                "INSERT INTO customer(name, username, password, mobilehp) VALUES (?, ?, ?, ?)",
                (name, username, password, mobile)
            )
            conn.commit()
            messagebox.showinfo("Success", "Customer registered successfully")
            self.master.show_frame(self.master.login_frame_class)
        except Exception as e:
            messagebox.showerror("Error", f"{str(e)}")
        conn.close()
