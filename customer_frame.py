import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from db_setup import get_db_connection
from menu_reader import read_menu
from PIL import Image, ImageTk

menu_data = read_menu()

class CustomerFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.current_price = 0.0

        # Load wallpaper image
        self.bg_image = Image.open("wallpaper2.jpg")
        self.bg_image = self.bg_image.resize((900, 600), Image.Resampling.LANCZOS)
        self.bg_photo = ImageTk.PhotoImage(self.bg_image)

        # Frames for sections
        self.dashboard_frame = tk.Frame(self, bg="#f0f2f5")
        self.order_frame = tk.Frame(self, bg="#ffffff")
        self.view_frame = tk.Frame(self, bg="#ffffff")

        for f in (self.dashboard_frame, self.order_frame, self.view_frame):
            f.place(relwidth=1, relheight=1)

        # Create screens
        self.create_dashboard()
        self.create_order_screen()
        self.create_view_screen()

        # Add background to all screens
        self.add_background(self.dashboard_frame)
        self.add_background(self.order_frame)
        self.add_background(self.view_frame)

        # Show dashboard by default
        self.show_dashboard()

    # ================= HELPER =================
    def add_background(self, frame):
        bg = tk.Label(frame, image=self.bg_photo)
        bg.place(relwidth=1, relheight=1)
        bg.lower()

    def create_button(self, parent, text, command, style, pady=5):
        btn = tk.Button(parent, text=text, command=command, **style)
        btn.pack(pady=pady)
        btn.bind("<Enter>", lambda e: btn.config(bg=style.get("activebackground")))
        btn.bind("<Leave>", lambda e: btn.config(bg=style.get("bg")))

    # ================= DASHBOARD =================
    def create_dashboard(self):
        tk.Label(
            self.dashboard_frame,
            text="Customer Dashboard",
            font=("Helvetica", 26, "bold"),
            bg="#f0f2f5",
            fg="#333"
        ).pack(pady=50)

        btn_style = {
            "width": 30, "height": 2, "bg": "#4CAF50", "fg": "white",
            "font": ("Helvetica", 14, "bold"), "bd": 0, "activebackground": "#45a049", "relief": "flat"
        }

        self.create_button(self.dashboard_frame, "Place Order", self.show_order_screen, btn_style, pady=15)
        self.create_button(self.dashboard_frame, "View Orders", self.show_view_screen, btn_style, pady=15)

        tk.Button(self.dashboard_frame, text="Logout",
                  command=lambda: self.master.show_frame(self.master.login_frame_class),
                  bg="#f44336", fg="white", font=("Helvetica", 14, "bold"),
                  width=30, height=2, bd=0, activebackground="#da190b", relief="flat").pack(pady=15)

    # ================= PLACE ORDER =================
    def create_order_screen(self):
        tk.Label(self.order_frame, text="Place Order",
                 font=("Helvetica", 24, "bold"), bg="#fff").pack(pady=20)

        form = tk.Frame(self.order_frame, bg="#fff")
        form.pack(pady=10)

        tk.Label(form, text="Category", bg="#fff", font=("Helvetica", 12)).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.category_var = tk.StringVar()
        self.category_box = ttk.Combobox(form, values=list(menu_data.keys()),
                                         textvariable=self.category_var, state="readonly",
                                         font=("Helvetica", 12), width=25)
        self.category_box.grid(row=0, column=1, padx=5, pady=5)
        self.category_box.bind("<<ComboboxSelected>>", self.load_items)

        tk.Label(form, text="Item", bg="#fff", font=("Helvetica", 12)).grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.item_var = tk.StringVar()
        self.item_box = ttk.Combobox(form, textvariable=self.item_var, state="readonly",
                                     font=("Helvetica", 12), width=25)
        self.item_box.grid(row=1, column=1, padx=5, pady=5)
        self.item_box.bind("<<ComboboxSelected>>", self.update_price)

        tk.Label(form, text="Quantity", bg="#fff", font=("Helvetica", 12)).grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.qty_entry = tk.Entry(form, font=("Helvetica", 12), validate="key",
                                  validatecommand=(self.register(lambda P: P.isdigit() or P==""), "%P"))
        self.qty_entry.grid(row=2, column=1, padx=5, pady=5)
        self.qty_entry.bind("<KeyRelease>", self.update_total)

        self.price_label = tk.Label(self.order_frame, text="Price: RM 0.00", font=("Helvetica", 14), bg="#fff")
        self.price_label.pack(pady=5)

        self.total_label = tk.Label(self.order_frame, text="Total: RM 0.00",
                                    font=("Helvetica", 16, "bold"), bg="#fff", fg="#4CAF50")
        self.total_label.pack(pady=5)

        btn_style = {
            "width": 30, "height": 2, "bg": "#2196F3", "fg": "white",
            "font": ("Helvetica", 12, "bold"), "bd": 0, "activebackground": "#1976D2", "relief": "flat"
        }
        # Save confirm button as instance variable for updating orders
        self.order_confirm_btn = tk.Button(self.order_frame, text="Confirm Order", command=self.save_order, **btn_style)
        self.order_confirm_btn.pack(pady=10)
        self.order_confirm_btn.bind("<Enter>", lambda e: self.order_confirm_btn.config(bg=btn_style.get("activebackground")))
        self.order_confirm_btn.bind("<Leave>", lambda e: self.order_confirm_btn.config(bg=btn_style.get("bg")))

        self.create_button(self.order_frame, "Back", self.show_dashboard, btn_style, pady=5)

    # ================= PLACE ORDER LOGIC =================
    def load_items(self, event):
        category = self.category_var.get()
        items = [name for name, price in menu_data[category]]
        self.item_box["values"] = items
        self.item_var.set("")
        self.current_price = 0.0
        self.price_label.config(text="Price: RM 0.00")
        self.total_label.config(text="Total: RM 0.00")

    def update_price(self, event):
        category = self.category_var.get()
        item = self.item_var.get()
        for name, price in menu_data[category]:
            if name == item:
                self.current_price = price
                self.price_label.config(text=f"Price: RM {price:.2f}")
                self.update_total()
                break

    def update_total(self, event=None):
        try:
            qty = int(self.qty_entry.get())
            total = qty * self.current_price
            self.total_label.config(text=f"Total: RM {total:.2f}")
        except ValueError:
            self.total_label.config(text="Total: RM 0.00")

    def save_order(self):
        category = self.category_var.get()
        item = self.item_var.get()
        if not category or not item:
            messagebox.showerror("Error", "Please select category and item")
            return
        try:
            qty = int(self.qty_entry.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid quantity")
            return

        total = round(qty * self.current_price, 2)

        conn, cursor = get_db_connection()
        cursor.execute(""" 
            INSERT INTO custorder 
            (order_date, menu_cat, menu_item, total_item, total_payment, status, user_id) 
            VALUES (?, ?, ?, ?, ?, ?, ?) 
        """, (datetime.now().strftime("%Y-%m-%d %H:%M"),
            category, item, qty, total, "Pending", self.master.user_id))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", f"Order placed!\nTotal Payment: RM {total:.2f}")
        self.reset_order_form()
        self.show_dashboard()

    def reset_order_form(self):
        self.category_var.set("")
        self.item_var.set("")
        self.qty_entry.delete(0, tk.END)
        self.current_price = 0.0
        self.price_label.config(text="Price: RM 0.00")
        self.total_label.config(text="Total: RM 0.00")
        # Reset confirm button if it was in "Update" mode
        self.order_confirm_btn.config(text="Confirm Order", command=self.save_order)
        if hasattr(self, "selected_order_id"):
            del self.selected_order_id

    # ================= VIEW ORDERS =================
    def create_view_screen(self):
        tk.Label(self.view_frame, text="My Orders", font=("Helvetica", 22, "bold"), bg="#fff").pack(pady=20)

        columns = ("id", "date", "cat", "item", "qty", "total", "status")
        self.tree = ttk.Treeview(self.view_frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=120, anchor="center")
        self.tree.pack(expand=True, fill="both", padx=20, pady=10)

        scrollbar = ttk.Scrollbar(self.view_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure('oddrow', background="#f9f9f9")
        self.tree.tag_configure('evenrow', background="#e0e0e0")

        btn_style_red = {
            "width": 25, "height": 2, "bg": "#f44336", "fg": "white",
            "font": ("Helvetica", 12, "bold"), "bd": 0, "activebackground": "#da190b", "relief": "flat"
        }
        btn_style_blue = {
            "width": 25, "height": 2, "bg": "#2196F3", "fg": "white",
            "font": ("Helvetica", 12, "bold"), "bd": 0, "activebackground": "#1976D2", "relief": "flat"
        }

        self.create_button(self.view_frame, "Update Selected Order", self.load_selected_order, btn_style_blue, pady=10)
        self.create_button(self.view_frame, "Cancel Selected Order", self.cancel_order_confirm, btn_style_red, pady=10)
        self.create_button(self.view_frame, "Back", self.show_dashboard, btn_style_red, pady=5)

    def show_view_screen(self):
        self.load_orders()
        self.view_frame.tkraise()

    def load_orders(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        conn, cursor = get_db_connection()
        cursor.execute(""" 
            SELECT order_id, order_date, menu_cat, menu_item, total_item, total_payment, status 
            FROM custorder 
            WHERE user_id = ? 
        """, (self.master.user_id,))
        rows = cursor.fetchall()
        conn.close()
        for i, r in enumerate(rows):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=r, tags=(tag,))

    def cancel_order_confirm(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select an order to cancel")
            return
        if messagebox.askyesno("Confirm", "Cancel selected order?"):
            self.cancel_order(selected)

    def cancel_order(self, selected):
        order_id = self.tree.item(selected)["values"][0]
        conn, cursor = get_db_connection()
        cursor.execute("DELETE FROM custorder WHERE order_id=?", (order_id,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Cancelled", "Order cancelled")
        self.load_orders()

    # ================= UPDATE ORDER =================
    def load_selected_order(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select an order to update")
            return

        order = self.tree.item(selected)["values"]
        order_id, order_date, category, item, qty, total, status = order

        if status != "Pending":
            messagebox.showinfo("Info", "Only pending orders can be updated")
            return

        self.category_var.set(category)
        self.load_items(None)
        self.item_var.set(item)
        self.update_price(None)
        self.qty_entry.delete(0, tk.END)
        self.qty_entry.insert(0, qty)
        self.update_total()

        self.selected_order_id = order_id
        self.order_confirm_btn.config(text="Update Order", command=self.update_order)
        self.show_order_screen()

    def update_order(self):
        if not hasattr(self, "selected_order_id"):
            messagebox.showerror("Error", "No order selected to update")
            return

        category = self.category_var.get()
        item = self.item_var.get()
        try:
            qty = int(self.qty_entry.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid quantity")
            return

        total = round(qty * self.current_price, 2)

        conn, cursor = get_db_connection()
        cursor.execute("""
            UPDATE custorder
            SET menu_cat=?, menu_item=?, total_item=?, total_payment=?, order_date=?
            WHERE order_id=?
        """, (category, item, qty, total, datetime.now().strftime("%Y-%m-%d %H:%M"), self.selected_order_id))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", f"Order updated!\nTotal Payment: RM {total:.2f}")
        self.reset_order_form()
        self.show_dashboard()

    # ================= NAVIGATION =================
    def show_dashboard(self):
        self.dashboard_frame.tkraise()

    def show_order_screen(self):
        self.order_frame.tkraise()
