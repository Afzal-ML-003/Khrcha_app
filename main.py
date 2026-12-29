import sqlite3, webbrowser, os, traceback
from urllib.parse import quote
from datetime import datetime
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView

DB = None

def open_db(folder):
    global DB
    DB = sqlite3.connect(os.path.join(folder, "afzal.db"))
    DB.execute("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY,name TEXT,pack TEXT,rate REAL,stock REAL)")
    DB.execute("CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY,name TEXT,phone TEXT,balance REAL DEFAULT 0)")
    DB.execute("CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY,customer TEXT,total REAL,paid REAL,date TEXT,detail TEXT)")
    DB.commit()

def inp(hint, text=""):
    return TextInput(hint_text=hint, text=text, multiline=False, size_hint_y=None, height=55, font_size=18)

def btn(text, fn):
    b = Button(text=text, size_hint_y=None, height=60, font_size=19)
    b.bind(on_press=lambda x: fn())
    return b

def page(title):
    lay = BoxLayout(orientation="vertical", padding=12, spacing=10)
    lay.add_widget(Label(text=title, font_size=24, size_hint_y=None, height=45))
    return lay

class Home(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = page("Afzal Workshop Material")
        lay.add_widget(btn("Naya Bill (Sale)", lambda: setattr(self.manager, "current", "sale")))
        lay.add_widget(btn("Items / Stock", lambda: setattr(self.manager, "current", "items")))
        lay.add_widget(btn("Customers / Udhaar", lambda: setattr(self.manager, "current", "customers")))
        lay.add_widget(btn("Purane Bill", lambda: setattr(self.manager, "current", "bills")))
        self.add_widget(lay)

class Items(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = page("Items / Stock")
        self.f_name = inp("Item ka naam, maslan Berger Weather Coat")
        self.f_pack = inp("Pack, maslan 14.56 Ltr / 1 Gallon")
        self.f_rate = inp("Rate")
        self.f_stock = inp("Stock quantity")
        for w in [self.f_name, self.f_pack, self.f_rate, self.f_stock]:
            lay.add_widget(w)
        lay.add_widget(btn("Item Save Karo", self.save))
        self.out = Label(text="", valign="top", size_hint_y=None)
        self.out.bind(texture_size=lambda i, s: setattr(i, "height", s[1]))
        sv = ScrollView(); sv.add_widget(self.out); lay.add_widget(sv)
        lay.add_widget(btn("Wapas", lambda: setattr(self.manager, "current", "home")))
        self.add_widget(lay)
    def on_enter(self): self.show()
    def save(self):
        try:
            DB.execute("INSERT INTO items(name,pack,rate,stock) VALUES(?,?,?,?)",
                       (self.f_name.text, self.f_pack.text, float(self.f_rate.text or 0), float(self.f_stock.text or 0)))
            DB.commit()
            self.f_name.text = self.f_pack.text = self.f_rate.text = self.f_stock.text = ""
            self.show()
        except Exception as e:
            self.out.text = "Ghalti: " + str(e)
    def show(self):
        rows = DB.execute("SELECT name,pack,rate,stock FROM items ORDER BY name").fetchall()
        self.out.text = "\n".join(f"{n} | {p} | Rate {r:.0f} | Stock {s:g}" for n, p, r, s in rows) or "Abhi koi item nahi"

class Customers(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = page("Customers / Udhaar")
        self.f_name = inp("Customer ka naam")
        self.f_phone = inp("Mobile number (WhatsApp wala)")
        lay.add_widget(self.f_name); lay.add_widget(self.f_phone)
        lay.add_widget(btn("Customer Save Karo", self.save))
        self.out = Label(text="", valign="top", size_hint_y=None)
        self.out.bind(texture_size=lambda i, s: setattr(i, "height", s[1]))
        sv = ScrollView(); sv.add_widget(self.out); lay.add_widget(sv)
        lay.add_widget(btn("Wapas", lambda: setattr(self.manager, "current", "home")))
        self.add_widget(lay)
    def on_enter(self): self.show()
    def save(self):
        if self.f_name.text.strip():
            DB.execute("INSERT INTO customers(name,phone) VALUES(?,?)", (self.f_name.text.strip(), self.f_phone.text.strip()))
            DB.commit(); self.f_name.text = self.f_phone.text = ""; self.show()
    def show(self):
        rows = DB.execute("SELECT name,phone,balance FROM customers ORDER BY name").fetchall()
        self.out.text = "\n".join(f"{n} | {p} | Udhaar {b:.0f}" for n, p, b in rows) or "Abhi koi customer nahi"

class Sale(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.cart = []
        lay = page("Naya Bill")
        self.cust = Spinner(text="Customer chuno", size_hint_y=None, height=55, font_size=18)
        self.item = Spinner(text="Item chuno", size_hint_y=None, height=55, font_size=18)
        self.qty = inp("Quantity")
        self.rate = inp("Rate (khali choro to item wala rate)")
        self.paid = inp("Kitne paisay mile (cash)")
        for w in [self.cust, self.item, self.qty, self.rate, self.paid]:
            lay.add_widget(w)
        lay.add_widget(btn("Bill Mein Shamil Karo", self.add))
        self.out = Label(text="", valign="top", size_hint_y=None)
        self.out.bind(texture_size=lambda i, s: setattr(i, "height", s[1]))
        sv = ScrollView(); sv.add_widget(self.out); lay.add_widget(sv)
        lay.add_widget(btn("Bill Save + WhatsApp Bhejo", lambda: self.finish(True)))
        lay.add_widget(btn("Sirf Bill Save Karo", lambda: self.finish(False)))
        lay.add_widget(btn("Wapas", lambda: setattr(self.manager, "current", "home")))
        self.add_widget(lay)
    def on_enter(self):
        self.cust.values = [r[0] for r in DB.execute("SELECT name FROM customers ORDER BY name")]
        self.item.values = [f"{r[0]} ({r[1]})" for r in DB.execute("SELECT name,pack FROM items ORDER BY name")]
        self.show()
    def add(self):
        name = self.item.text.rsplit(" (", 1)[0]
        row = DB.execute("SELECT id,pack,rate,stock FROM items WHERE name=?", (name,)).fetchone()
        if not row:
            self.out.text = "Pehle item chuno"; return
        qty = float(self.qty.text or 0)
        rate = float(self.rate.text) if self.rate.text else row[2]
        if qty <= 0:
            self.out.text = "Quantity likho"; return
        if qty > row[3]:
            self.out.text = f"Stock sirf {row[3]:g} hai"; return
        self.cart.append((row[0], name, row[1], qty, rate))
        self.qty.text = self.rate.text = ""; self.show()
    def total(self):
        return sum(q * r for _, _, _, q, r in self.cart)
    def show(self):
        lines = [f"{n} {p} x {q:g} @ {r:.0f} = {q*r:.0f}" for _, n, p, q, r in self.cart]
        lines.append(f"\nTOTAL: {self.total():.0f}")
        self.out.text = "\n".join(lines)
    def finish(self, whatsapp):
        if not self.cart or self.cust.text == "Customer chuno":
            self.out.text = "Customer aur item zaroor chuno"; return
        total, paid = self.total(), float(self.paid.text or 0)
        detail = "\n".join(f"{n} {p} x {q:g} @ {r:.0f} = {q*r:.0f}" for _, n, p, q, r in self.cart)
        for iid, _, _, q, _ in self.cart:
            DB.execute("UPDATE items SET stock=stock-? WHERE id=?", (q, iid))
        DB.execute("UPDATE customers SET balance=balance+? WHERE name=?", (total - paid, self.cust.text))
        cur = DB.execute("INSERT INTO sales(customer,total,paid,date,detail) VALUES(?,?,?,?,?)",
                         (self.cust.text, total, paid, datetime.now().strftime("%d-%m-%Y %I:%M %p"), detail))
        DB.commit()
        bal = DB.execute("SELECT balance FROM customers WHERE name=?", (self.cust.text,)).fetchone()[0]
        phone = DB.execute("SELECT phone FROM customers WHERE name=?", (self.cust.text,)).fetchone()[0]
        text = (f"*Afzal Workshop Material*\nBill No: {cur.lastrowid}\nCustomer: {self.cust.text}\n"
                f"----------------\n{detail}\n----------------\nTotal: {total:.0f}\nMile: {paid:.0f}\n"
                f"Is bill ka baqi: {total-paid:.0f}\nKul udhaar: {bal:.0f}")
        self.cart = []; self.paid.text = ""; self.show()
        self.out.text = "Bill save ho gaya\n\n" + text
        if whatsapp:
            num = "".join(c for c in phone if c.isdigit())
            if num.startswith("0"): num = "92" + num[1:]
            webbrowser.open(f"https://wa.me/{num}?text={quote(text)}")

class Bills(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = page("Purane Bill")
        self.out = Label(text="", valign="top", size_hint_y=None)
        self.out.bind(texture_size=lambda i, s: setattr(i, "height", s[1]))
        sv = ScrollView(); sv.add_widget(self.out); lay.add_widget(sv)
        lay.add_widget(btn("Wapas", lambda: setattr(self.manager, "current", "home")))
        self.add_widget(lay)
    def on_enter(self):
        rows = DB.execute("SELECT id,customer,total,paid,date FROM sales ORDER BY id DESC").fetchall()
        self.out.text = "\n".join(f"Bill {i} | {d} | {c} | Total {t:.0f} | Mile {p:.0f}" for i, c, t, p, d in rows) or "Abhi koi bill nahi"

class AfzalApp(App):
    def build(self):
        try:
            open_db(self.user_data_dir)
            sm = ScreenManager()
            sm.add_widget(Home(name="home")); sm.add_widget(Items(name="items"))
            sm.add_widget(Customers(name="customers")); sm.add_widget(Sale(name="sale"))
            sm.add_widget(Bills(name="bills"))
            return sm
        except Exception:
            return Label(text=traceback.format_exc())

AfzalApp().run()
