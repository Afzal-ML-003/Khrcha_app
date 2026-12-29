import sqlite3, webbrowser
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

DB = sqlite3.connect("afzal.db")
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
        self.name, self.pack = inp("Item ka naam, maslan Berger Weather Coat"), inp("Pack, maslan 14.56 Ltr / 1 Gallon")
        self.rate, self.stock = inp("Rate"), inp("Stock quantity")
        for w in [self.name, self.pack, self.rate, self.stock]:
            lay.add_widget(w)
        lay.add_widget(btn("Item Save Karo", self.save))
        self.list = Label(text="", valign="top", size_hint_y=None)
        self.list.bind(texture_size=lambda i, s: setattr(i, "height", s[1]))
        sv = ScrollView(); sv.add_widget(self.list); lay.add_widget(sv)
        lay.add_widget(btn("Wapas", lambda: setattr(self.manager, "current", "home")))
        self.add_widget(lay)
    def on_enter(self): self.show()
    def save(self):
        try:
            DB.execute("INSERT INTO items(name,pack,rate,stock) VALUES(?,?,?,?)",
                       (self.name.text, self.pack.text, float(self.rate.text or 0), float(self.stock.text or 0)))
            DB.commit()
            self.name.text = self.pack.text = self.rate.text = self.stock.text = ""
            self.show()
        except Exception as e:
            self.list.text = "Ghalti: " + str(e)
    def show(self):
        rows = DB.execute("SELECT name,pack,rate,stock FROM items ORDER BY name").fetchall()
        self.list.text = "\n".join(f"{n} | {p} | Rate {r:.0f} | Stock {s:g}" for n, p, r, s in rows) or "Abhi koi item nahi"

class Customers(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = page("Customers / Udhaar")
        self.name, self.phone = inp("Customer ka naam"), inp("Mobile number (WhatsApp wala)")
        lay.add_widget(self.name); lay.add_widget(self.phone)
        lay.add_widget(btn("Customer Save Karo", self.save))
        self.list = Label(text="", valign="top", size_hint_y=None)
        self.list.bind(texture_size=lambda i, s: setattr(i, "height", s[1]))
        sv = ScrollView(); sv.add_widget(self.list); lay.add_widget(sv)
        lay.add_widget(btn("Wapas", lambda: setattr(self.manager, "current", "home")))
        self.add_widget(lay)
    def on_enter(self): self.show()
    def save(self):
        if self.name.text.strip():
            DB.execute("INSERT INTO customers(name,phone) VALUES(?,?)", (self.name.text.strip(), self.phone.text.strip()))
            DB.commit(); self.name.text = self.phone.text = ""; self.show()
    def show(self):
        rows = DB.execute("SELECT name,phone,balance FROM customers ORDER BY name").fetchall()
        self.list.text = "\n".join(f"{n} | {p} | Udhaar {b:.0f}" for n, p, b in rows) or "Abhi koi customer nahi"

class Sale(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.cart = []
        lay = page("Naya Bill")
        self.cust = Spinner(text="Customer chuno", size_hint_y=None, height=55, font_size=18)
        self.item = Spinner(text="Item chuno", size_hint_y=None, height=55, font_size=18)
        self.qty, self.rate = inp("Quantity"), inp("Rate (khali choro to item wala rate)")
        self.paid = inp("Kitne paisay mile (cash)")
        for w in [self.cust, self.item, self.qty, self.rate, self.paid]:
            lay.add_widget(w)
        lay.add_widget(btn("Bill Mein Shamil Karo", self.add))
        self.list = Label(text="", valign="top", size_hint_y=None)
        self.list.bind(texture_size=lambda i, s: setattr(i, "height", s[1]))
        sv = ScrollView(); sv.add_widget(self.list); lay.add_widget(sv)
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
            self.list.text = "Pehle item chuno"; return
        qty = float(self.qty.text or 0)
        rate = float(self.rate.text) if self.rate.text else row[2]
        if qty <= 0:
            self.list.text = "Quantity likho"; return
        if qty > row[3]:
            self.list.text = f"Stock sirf {row[3]:g} hai"; return
        self.cart.append((row[0], name, row[1], qty, rate))
        self.qty.text = self.rate.text = ""; self.show()
    def total(self):
        return sum(q * r for _, _, _, q, r in self.cart)
    def show(self):
        lines = [f"{n} {p} x {q:g} @ {r:.0f} = {q*r:.0f}" for _, n, p, q, r in self.cart]
        lines.append(f"\nTOTAL: {self.total():.0f}")
        self.list.text = "\n".join(lines)
    def finish(self, whatsapp):
        if not self.cart or self.cust.text == "Customer chuno":
            self.list.text = "Customer aur item zaroor chuno"; return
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
        self.list.text = "Bill save ho gaya\n\n" + text
        if whatsapp:
            num = "".join(c for c in phone if c.isdigit())
            if num.startswith("0"): num = "92" + num[1:]
            webbrowser.open(f"https://wa.me/{num}?text={quote(text)}")

class Bills(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        lay = page("Purane Bill")
        self.list = Label(text="", valign="top", size_hint_y=None)
        self.list.bind(texture_size=lambda i, s: setattr(i, "height", s[1]))
        sv = ScrollView(); sv.add_widget(self.list); lay.add_widget(sv)
        lay.add_widget(btn("Wapas", lambda: setattr(self.manager, "current", "home")))
        self.add_widget(lay)
    def on_enter(self):
        rows = DB.execute("SELECT id,customer,total,paid,date FROM sales ORDER BY id DESC").fetchall()
        self.list.text = "\n".join(f"Bill {i} | {d} | {c} | Total {t:.0f} | Mile {p:.0f}" for i, c, t, p, d in rows) or "Abhi koi bill nahi"

class AfzalApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(Home(name="home")); sm.add_widget(Items(name="items"))
        sm.add_widget(Customers(name="customers")); sm.add_widget(Sale(name="sale"))
        sm.add_widget(Bills(name="bills"))
        return sm

AfzalApp().run()
