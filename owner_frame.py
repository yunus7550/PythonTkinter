import tkinter as tk
from tkinter import ttk, messagebox
from db_setup import get_db_connection
from datetime import datetime
from PIL import Image, ImageTk

class OwnerFrame(tk.Frame):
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
        tk.Label(self, text="Owner Dashboard",
                 font=("Helvetica", 28, "bold"),
                 bg="#f0f2f5", fg="#333").pack(pady=20)

        # ---------- Top Buttons Frame ----------
        self.top_buttons = tk.Frame(self, bg="#f0f2f5")
        self.top_buttons.pack(side="top", fill="x", pady=10)

        btn_style = {"width": 20, "height": 2, "bg": "#2196F3", "fg": "white",
                     "font": ("Helvetica", 12, "bold"), "bd": 0, "activebackground": "#1976D2"}

        self.create_button(self.top_buttons, "View All Orders", self.show_orders_screen, btn_style)
        self.create_button(self.top_buttons, "Save Sales Report", self.save_sales, btn_style)

        back_style = {"width": 20, "height": 2, "bg": "#f44336", "fg": "white",
                      "font": ("Helvetica", 12, "bold"), "bd": 0, "activebackground": "#da190b"}
        self.create_button(self.top_buttons, "Back to Login",
                           lambda: master.show_frame(master.login_frame_class), back_style)

        # ---------- Orders Frame ----------
        self.orders_frame = tk.Frame(self, bg="#ffffff")
        self.orders_frame.pack(fill="both", expand=True, padx=10, pady=(0,10))

        # Treeview for orders
        columns = ("order_id", "date", "user_id", "item", "qty", "total", "status")
        self.tree = ttk.Treeview(self.orders_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=120, anchor="center")
        self.tree.pack(expand=True, fill="both", padx=20, pady=10)

        # Buttons for Delete/Update
        self.btn_frame = tk.Frame(self.orders_frame, bg="#ffffff")
        self.btn_frame.pack(pady=10)

        self.create_button(self.btn_frame, "Delete Selected Order", self.delete_order,
                           {"width":18, "height":2, "bg":"#f44336","fg":"white",
                            "font":("Helvetica",12,"bold"), "bd":0, "activebackground":"#da190b"})
        self.create_button(self.btn_frame, "Update Selected Order", self.update_order,
                           {"width":18, "height":2, "bg":"#4CAF50","fg":"white",
                            "font":("Helvetica",12,"bold"), "bd":0, "activebackground":"#45a049"})

        # Single button to update status (added beside the Update Selected Order button)
        self.create_button(self.btn_frame, "Update Order Status", self.update_order_status,
                           {"width":18, "height":2, "bg":"#FFC107", "fg":"white",
                            "font":("Helvetica",12,"bold"), "bd":0, "activebackground":"#FF9800"})

        # Hide orders_frame initially
        self.orders_frame.lower()

    # ---------- Helper to create buttons ----------
    def create_button(self, parent, text, command, style):
        btn = tk.Button(parent, text=text, command=command, **style)
        btn.pack(side="left", padx=5)
        btn.bind("<Enter>", lambda e: btn.config(bg=style.get("activebackground")))
        btn.bind("<Leave>", lambda e: btn.config(bg=style.get("bg")))

    # ---------- Load orders into Treeview ----------
    def load_orders(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        conn, cursor = get_db_connection()
        cursor.execute("SELECT order_id, order_date, user_id, menu_item, total_item, total_payment, status FROM custorder")
        rows = cursor.fetchall()
        conn.close()

        for i, r in enumerate(rows):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.tree.insert("", "end", values=r)

    # ---------- Update the order status in the database ----------
    def update_order_status(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select an order to update status")
            return
        order = self.tree.item(selected)["values"]
        order_id = order[0]
        current_status = order[6]  # Assuming status is in the 7th column (index 6)

        # Set status to Complete if it's currently Pending, else set to Pending
        new_status = "Complete" if current_status == "Pending" else "Pending"

        # Update the status in the database
        conn, cursor = get_db_connection()
        cursor.execute("UPDATE custorder SET status=? WHERE order_id=?", (new_status, order_id))
        conn.commit()
        conn.close()

        # Show confirmation message
        messagebox.showinfo("Status Updated", f"Order {order_id} status updated to {new_status}")

        # Refresh the orders in the Treeview to show the updated status
        self.load_orders()

        # Automatically refresh the sales report after the status change
        self.save_sales()

    def show_orders_screen(self):
        self.load_orders()
        self.orders_frame.lift()

    # ---------- Delete order ----------
    def delete_order(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select an order to delete")
            return
        order_id = self.tree.item(selected)["values"][0]
        if messagebox.askyesno("Confirm", f"Delete order {order_id}?"):
            conn, cursor = get_db_connection()
            cursor.execute("DELETE FROM custorder WHERE order_id=?", (order_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Deleted", "Order deleted")
            self.load_orders()

    # ---------- Update order ----------
    def update_order(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select an order to update")
            return
        order = self.tree.item(selected)["values"]
        order_id = order[0]

        update_win = tk.Toplevel(self)
        update_win.title(f"Update Order {order_id}")
        update_win.geometry("300x200")

        tk.Label(update_win, text="New Quantity").pack(pady=10)
        qty_var = tk.StringVar(value=order[4])
        qty_entry = tk.Entry(update_win, textvariable=qty_var)
        qty_entry.pack(pady=5)

        def save_update():
            try:
                new_qty = int(qty_var.get())
                if new_qty <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Error", "Invalid quantity")
                return

            old_qty = int(order[4])      # convert from string to int
            old_total = float(order[5])  # convert from string to float
            new_total = new_qty * old_total / old_qty  # recalc total

            conn, cursor = get_db_connection()
            cursor.execute("UPDATE custorder SET total_item=?, total_payment=? WHERE order_id=?",
                           (new_qty, new_total, order_id))
            conn.commit()
            conn.close()
            messagebox.showinfo("Updated", "Order updated")
            update_win.destroy()
            self.load_orders()

        tk.Button(update_win, text="Save", command=save_update, bg="#4CAF50", fg="white",
                  font=("Helvetica",12,"bold")).pack(pady=10)

    # ---------- Save sales report ----------
    def save_sales(self):
        # Modify the query to only fetch orders with "Complete" status
        conn, cursor = get_db_connection()
        cursor.execute("SELECT menu_item, SUM(total_item), SUM(total_payment) FROM custorder WHERE status='Complete' GROUP BY menu_item")
        sales = cursor.fetchall()
        conn.close()

        if not sales:
            messagebox.showinfo("Owner", "No completed sales yet.")
            return

        # Save the report to a file
        with open('sales_complete.txt', 'w') as f:
            f.write(f"{'Item':<25}{'Sales Count':<15}{'Total':<10}\n")
            for item, count, total in sales:
                f.write(f"{item:<25}{count:<15}RM{total:<10.2f}\n")

        messagebox.showinfo("Owner", "Sales report for completed orders saved to sales_complete.txt")
