import tkinter as tk
from tkinter import messagebox
from db_setup import get_db_connection
from customer_frame import CustomerFrame
from register_frame import RegisterFrame
from owner_frame import OwnerFrame
import tkinter.simpledialog
from PIL import Image, ImageTk  # For handling the wallpaper

class LoginFrame(tk.Frame):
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
        tk.Label(self, text="Gourmet Chicken Login",
                 font=("Helvetica", 28, "bold"),
                 bg="#f0f2f5", fg="#333").pack(pady=40)

        # Form frame
        form_frame = tk.Frame(self, bg="#f0f2f5")
        form_frame.pack(pady=20)

        tk.Label(form_frame, text="Username", bg="#f0f2f5",
                 font=("Helvetica", 12)).grid(row=0, column=0, sticky="w", padx=5, pady=10)
        self.username_entry = tk.Entry(form_frame, font=("Helvetica", 12))
        self.username_entry.grid(row=0, column=1, padx=5, pady=10)

        tk.Label(form_frame, text="Password", bg="#f0f2f5",
                 font=("Helvetica", 12)).grid(row=1, column=0, sticky="w", padx=5, pady=10)
        self.password_entry = tk.Entry(form_frame, show="*", font=("Helvetica", 12))
        self.password_entry.grid(row=1, column=1, padx=5, pady=10)

        # Button style
        btn_style = {"width": 25, "height": 2, "bg": "#4CAF50", "fg": "white",
                     "font": ("Helvetica", 12, "bold"), "bd": 0, "activebackground": "#45a049"}

        self.create_button(self, "Login", self.login, btn_style, pady=15)
        self.create_button(self, "Register", lambda: master.show_frame(RegisterFrame), 
                           {"width": 25, "height": 2, "bg": "#2196F3", "fg": "white",
                            "font": ("Helvetica", 12, "bold"), "bd": 0, "activebackground": "#1976D2"}, pady=10)
        self.create_button(self, "Owner Dashboard", self.ask_owner_password,
                           {"width": 25, "height": 2, "bg": "#f44336", "fg": "white",
                            "font": ("Helvetica", 12, "bold"), "bd": 0, "activebackground": "#da190b"}, pady=10)

    # Modern button with hover
    def create_button(self, parent, text, command, style, pady=5):
        btn = tk.Button(parent, text=text, command=command, **style)
        btn.pack(pady=pady)
        btn.bind("<Enter>", lambda e: btn.config(bg=style.get("activebackground")))
        btn.bind("<Leave>", lambda e: btn.config(bg=style.get("bg")))

    # Login logic
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        conn, cursor = get_db_connection()
        cursor.execute("SELECT user_id FROM customer WHERE username=? AND password=?", (username, password))
        result = cursor.fetchone()
        conn.close()
        if result:
            self.master.user_id = result[0]
            self.master.username = username
            messagebox.showinfo("Login Success", f"Welcome {username}")
            self.master.show_frame(CustomerFrame)
        else:
            messagebox.showerror("Error", "Invalid username or password")
    
    # Function to ask for owner password
    def ask_owner_password(self):
        password = tk.simpledialog.askstring("Owner Password", "Enter owner password:")
        if password == "Crispy":  # Replace with your real password
            self.master.show_frame(OwnerFrame)
        else:
            messagebox.showerror("Error", "Incorrect password!")
