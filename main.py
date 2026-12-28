import json
import os
from datetime import date
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Ellipse, RoundedRectangle, Line

Window.clearcolor = (1, 0.96, 0.88, 1)

HARA = (0, 0.65, 0.35, 1)
NEELA = (0.1, 0.45, 0.9, 1)
NARANGI = (0.95, 0.55, 0.1, 1)
JAMNI = (0.55, 0.3, 0.85, 1)
SURMAI = (0.45, 0.45, 0.5, 1)
LAAL = (0.85, 0.2, 0.2, 1)
KAALA_TEXT = (0.12, 0.12, 0.3, 1)

def gol_design(widget, *args):
    widget.canvas.before.clear()
    rang = widget.background_color
    daba_hua = widget.state == "down"
    neeche = 4 if daba_hua else 10
    gehra = 0.8 if daba_hua else 1
    with widget.canvas.before:
        Color(0, 0, 0, 0.28)
        RoundedRectangle(pos=(widget.x, widget.y - neeche), size=widget.size, radius=[38])
        Color(rang[0] * gehra, rang[1] * gehra, rang[2] * gehra, 1)
        RoundedRectangle(pos=(widget.x, widget.y + (0 if daba_hua else 6)), size=widget.size, radius=[38])
        Color(1, 1, 1, 0.28)
        RoundedRectangle(pos=(widget.x + 18, widget.top - 52 + (0 if daba_hua else 6)),
                         size=(widget.width - 36, 38), radius=[19])

class GolButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.bold = True
        self.bind(pos=gol_design, size=gol_design, state=gol_design, background_color=gol_design)

class GolSpinner(Spinner):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.bold = True
        self.bind(pos=gol_design, size=gol_design, state=gol_design, background_color=gol_design)

class DesignLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self.design_banao, size=self.design_banao)
    def design_banao(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(1, 0.96, 0.88, 1)
            Rectangle(pos=self.pos, size=self.size)
            Color(0.55, 0.3, 0.85, 0.18)
            Rectangle(pos=(self.x, self.top - 140), size=(self.width, 140))
            Color(0.1, 0.45, 0.9, 0.16)
            Ellipse(pos=(self.right - 420, self.top - 420), size=(560, 560))
            Color(0.95, 0.55, 0.1, 0.15)
            Ellipse(pos=(self.x - 260, self.top - 560), size=(460, 460))
            Color(0, 0.65, 0.35, 0.15)
            Ellipse(pos=(self.x - 300, self.y - 300), size=(620, 620))
            Color(0.85, 0.2, 0.2, 0.12)
            Ellipse(pos=(self.right - 340, self.y + 180), size=(480, 480))
            Color(0, 0.65, 0.35, 0.20)
            RoundedRectangle(pos=(self.x + 40, self.y + 40), size=(self.width - 80, 36), radius=[18])

class BaraOption(SpinnerOption):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.font_size = 56
        self.height = 180
        self.background_normal = ""
        self.background_color = NEELA
        self.color = (1, 1, 1, 1)
        self.bold = True

class KharchaApp(App):
    def build(self):
        self.load_data()
        self.reset_confirm = False
        self.pending_total = 0
        self.item_delete_confirm = False
        self.pending_item = ""
        self.manager = ScreenManager()
        self.manager.add_widget(self.home_screen())
        self.manager.add_widget(self.add_screen())
        self.manager.add_widget(self.list_screen())
        self.manager.add_widget(self.items_screen())
        self.manager.add_widget(self.reset_screen())
        self.manager.add_widget(self.paisa_screen())
        self.manager.add_widget(self.report_screen())
        return self.manager

    def bara_button(self, text, kaam, rang=HARA):
        button = GolButton(text=text, font_size=60, size_hint_y=None, height=190,
                           background_color=rang, color=(1, 1, 1, 1))
        button.bind(on_press=kaam)
        return button

    def bara_label(self, text, height):
        label = Label(text=text, font_size=64, size_hint_y=None, height=height,
                      color=KAALA_TEXT, halign="center", valign="middle", markup=True)
        label.bind(size=label.setter("text_size"))
        return label

    def bara_input(self, hint, sirf_number=False):
        return TextInput(hint_text=hint, multiline=False, size_hint_y=None, height=180,
                         font_size=56, input_filter="int" if sirf_number else None,
                         background_normal="", background_color=(1, 1, 1, 0.92),
                         foreground_color=(0, 0, 0, 1), hint_text_color=(0.5, 0.5, 0.5, 1))

    def jao(self, screen_name):
        self.update_all()
        self.manager.current = screen_name

    def card_row(self, naam, naam_rang, raqam_size=64):
        row = BoxLayout(orientation="horizontal", size_hint_y=None, height=105)
        left = Label(text=naam, font_size=56, bold=True, color=naam_rang,
                     size_hint_x=0.34, halign="left", valign="middle")
        left.bind(size=left.setter("text_size"))
        right = Label(text="", font_size=raqam_size, bold=True, color=naam_rang,
                      size_hint_x=0.66, halign="right", valign="middle",
                      max_lines=1)
        right.bind(size=right.setter("text_size"))
        row.add_widget(left)
        row.add_widget(right)
        return row, right

    def home_card(self):
        card = BoxLayout(orientation="vertical", size_hint_y=None, height=430,
                         padding=[55, 35, 55, 35], spacing=8)
        def card_design(widget, *args):
            widget.canvas.before.clear()
            with widget.canvas.before:
                Color(0, 0, 0, 0.20)
                RoundedRectangle(pos=(widget.x, widget.y - 10), size=widget.size, radius=[42])
                Color(1, 1, 1, 0.96)
                RoundedRectangle(pos=widget.pos, size=widget.size, radius=[42])
                Color(0.1, 0.45, 0.9, 0.9)
                RoundedRectangle(pos=(widget.x, widget.top - 26), size=(widget.width, 26), radius=[13])
        card.bind(pos=card_design, size=card_design)
        row1, self.balance_amount = self.card_row("Balance", NEELA)
        row2, self.kharcha_amount = self.card_row("Kharcha", LAAL)
        line = Widget(size_hint_y=None, height=4)
        def line_design(widget, *args):
            widget.canvas.before.clear()
            with widget.canvas.before:
                Color(0, 0, 0, 0.15)
                Rectangle(pos=widget.pos, size=widget.size)
        line.bind(pos=line_design, size=line_design)
        row3, self.baqi_amount = self.card_row("Baqi", HARA, 92)
        row3.height = 140
        card.add_widget(row1)
        card.add_widget(row2)
        card.add_widget(line)
        card.add_widget(row3)
        self.card_update()
        return card

    def card_update(self):
        total = self.total_kharcha()
        baqi = self.balance - total
        self.balance_amount.text = f"Rs {self.balance:,}"
        self.kharcha_amount.text = f"Rs {total:,}"
        self.baqi_amount.text = f"Rs {baqi:,}"
        self.baqi_amount.color = HARA if baqi >= 0 else LAAL
        for label, bara_font in [(self.balance_amount, 64),
                                 (self.kharcha_amount, 64),
                                 (self.baqi_amount, 92)]:
            lambai = len(label.text)
            if lambai <= 9:
                label.font_size = bara_font
            elif lambai <= 11:
                label.font_size = bara_font - 16
            elif lambai <= 13:
                label.font_size = bara_font - 28
            else:
                label.font_size = bara_font - 38

    def home_screen(self):
        screen = Screen(name="home")
        layout = DesignLayout(orientation="vertical", padding=40, spacing=28)
        layout.add_widget(self.home_card())
        layout.add_widget(self.bara_button("Kharcha Add Karo", lambda x: self.jao("add"), HARA))
        layout.add_widget(self.bara_button("Paise Add Karo", lambda x: self.jao("paisa"), NEELA))
        layout.add_widget(self.bara_button("List Dekho", lambda x: self.jao("list"), NEELA))
        layout.add_widget(self.bara_button("Report Dekho", lambda x: self.jao("report"), LAAL))
        layout.add_widget(self.bara_button("Items Add Karo", lambda x: self.jao("items"), NARANGI))
        layout.add_widget(self.bara_button("Naya Hisab", lambda x: self.jao("reset"), JAMNI))
        layout.add_widget(Widget())
        screen.add_widget(layout)
        return screen

    def paisa_screen(self):
        screen = Screen(name="paisa")
        layout = DesignLayout(orientation="vertical", padding=40, spacing=30)
        self.paisa_label = self.bara_label(
            "[b][size=72][color=1a73e6]Paise Add Karo[/color][/size][/b]\n"
            "[b][color=00a659]Balance barh jayega,[/color][/b]\n"
            "[b][color=00a659]kharchay delete nahi honge[/color][/b]", 500)
        self.paisa_input = self.bara_input("Kitne paise add karne hain?", True)
        layout.add_widget(self.paisa_label)
        layout.add_widget(self.paisa_input)
        layout.add_widget(self.bara_button("Paise Add Karo", self.paisa_add, NEELA))
        layout.add_widget(self.bara_button("Wapas", lambda x: self.jao("home"), SURMAI))
        layout.add_widget(Widget())
        screen.add_widget(layout)
        return screen

    def paisa_add(self, instance):
        text = self.paisa_input.text.strip()
        if text == "" or int(text) == 0:
            self.paisa_label.text = "[b][color=d93333]Pehle raqam likho![/color][/b]"
            return
        self.balance = self.balance + int(text)
        self.save_data()
        self.paisa_input.text = ""
        self.update_all()
        self.paisa_label.text = (
            f"[b][color=00a659]{text} add ho gaye![/color][/b]\n"
            f"[b][size=80][color=1a73e6]Balance: {self.balance:,}[/color][/size][/b]")

    def add_screen(self):
        screen = Screen(name="add")
        layout = DesignLayout(orientation="vertical", padding=40, spacing=28)
        self.add_label = self.bara_label("[b][color=00a659]Kharcha Add Karo[/color][/b]", 330)
        self.spinner = GolSpinner(text="Item Chuno", values=self.items, font_size=56,
                                  size_hint_y=None, height=180, option_cls=BaraOption,
                                  background_color=NEELA, color=(1, 1, 1, 1))
        self.spinner.bind(text=self.item_chuna)
        self.name_input = self.bara_input("Kharcha kis par? Misal: Chai")
        self.amount_input = self.bara_input("Kitne paise? Misal: 100", True)
        self.date_input = self.bara_input("Tareekh")
        self.date_input.text = str(date.today())
        layout.add_widget(self.add_label)
        layout.add_widget(self.spinner)
        layout.add_widget(self.name_input)
        layout.add_widget(self.amount_input)
        layout.add_widget(self.date_input)
        layout.add_widget(self.bara_button("Add Karo", self.add_kharcha, HARA))
        layout.add_widget(self.bara_button("Wapas", lambda x: self.jao("home"), SURMAI))
        layout.add_widget(Widget())
        screen.add_widget(layout)
        return screen

    def cell(self, text, hisa, rang, align="left"):
        label = Label(text=text, font_size=50, bold=True, color=rang, markup=True,
                      size_hint_x=hisa, halign=align, valign="middle")
        label.bind(size=label.setter("text_size"))
        return label

    def table_row(self, pehla, doosra, teesra, number):
        row = BoxLayout(orientation="horizontal", size_hint_y=None, height=105,
                        padding=[25, 0, 25, 0], spacing=15)
        def pichla_rang(widget, *args):
            widget.canvas.before.clear()
            with widget.canvas.before:
                if number == -1:
                    Color(0.55, 0.3, 0.85, 0.95)
                elif number % 2 == 0:
                    Color(1, 1, 1, 0.92)
                else:
                    Color(0.1, 0.45, 0.9, 0.14)
                RoundedRectangle(pos=widget.pos, size=widget.size, radius=[24])
        row.bind(pos=pichla_rang, size=pichla_rang)
        if number == -1:
            row.add_widget(self.cell(pehla, 0.42, (1, 1, 1, 1)))
            row.add_widget(self.cell(doosra, 0.26, (1, 1, 1, 1), "center"))
            row.add_widget(self.cell(teesra, 0.32, (1, 1, 1, 1), "right"))
        else:
            row.add_widget(self.cell(self.safe_name(pehla), 0.42, (0.1, 0.45, 0.9, 1)))
            row.add_widget(self.cell(str(doosra), 0.26, (0.45, 0.45, 0.5, 1), "center"))
            row.add_widget(self.cell(str(teesra), 0.32, (0, 0.65, 0.35, 1), "right"))
        return row

    def patti(self, hisa, rang):
        bar = Widget(size_hint_y=None, height=42)
        def banao(widget, *args):
            widget.canvas.before.clear()
            with widget.canvas.before:
                Color(0, 0, 0, 0.08)
                RoundedRectangle(pos=widget.pos, size=widget.size, radius=[21])
                Color(rang[0], rang[1], rang[2], 0.95)
                RoundedRectangle(pos=widget.pos,
                                 size=(max(widget.width * hisa, 60), widget.height), radius=[21])
        bar.bind(pos=banao, size=banao)
        return bar

    def list_banao(self):
        self.list_box.clear_widgets()
        search = self.search_input.text.strip().lower()
        if search == "":
            self.list_heading.text = "[b][size=68][color=8c4dd9]Kahan kharch hua:[/color][/size][/b]"
            dikhao = self.kharchay
        else:
            self.list_heading.text = f"[b][size=68][color=8c4dd9]{self.safe_name(search)} ke kharchay:[/color][/size][/b]"
            dikhao = [x for x in self.kharchay
                      if isinstance(x, list) and search in x[0].lower()]
        self.list_box.add_widget(self.table_row("Item", "Kharcha", "Date", -1))
        if len(dikhao) == 0:
            self.list_box.add_widget(Label(text="[b][color=d93333]Kuch nahi mila[/color][/b]",
                                           font_size=56, size_hint_y=None, height=120, markup=True))
            return
        number = 0
        for x in reversed(dikhao):
            if isinstance(x, list):
                tareekh = x[2] if len(x) > 2 else ""
                self.list_box.add_widget(self.table_row(x[0], x[1], tareekh, number))
            else:
                self.list_box.add_widget(self.table_row("Purana kharcha", x, "", number))
            number = number + 1

    def list_screen(self):
        screen = Screen(name="list")
        layout = DesignLayout(orientation="vertical", padding=40, spacing=26)
        self.search_input = self.bara_input("Kharcha dhoondho, misal: Petrol")
        self.search_input.bind(text=lambda w, v: self.list_banao())
        self.list_heading = Label(text="", font_size=64, size_hint_y=None, height=100,
                                  halign="left", valign="middle", color=KAALA_TEXT, markup=True)
        self.list_heading.bind(size=self.list_heading.setter("text_size"))
        scroll = ScrollView()
        self.list_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=12)
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        scroll.add_widget(self.list_box)
        row = BoxLayout(orientation="horizontal", spacing=30, size_hint_y=None, height=180)
        refresh_button = GolButton(text="Refresh", font_size=56, background_color=NEELA, color=(1,1,1,1))
        refresh_button.bind(on_press=self.refresh)
        delete_button = GolButton(text="Aakhri Delete", font_size=56, background_color=LAAL, color=(1,1,1,1))
        delete_button.bind(on_press=self.delete_last)
        row.add_widget(refresh_button)
        row.add_widget(delete_button)
        layout.add_widget(self.search_input)
        layout.add_widget(self.list_heading)
        layout.add_widget(scroll)
        layout.add_widget(row)
        layout.add_widget(self.bara_button("Wapas", lambda x: self.jao("home"), SURMAI))
        screen.add_widget(layout)
        self.list_banao()
        return screen

    def report_banao(self):
        self.report_box.clear_widgets()
        totals = {}
        counts = {}
        for x in self.kharchay:
            if isinstance(x, list):
                name, amount = x[0], x[1]
            else:
                name, amount = "Purana kharcha", x
            totals[name] = totals.get(name, 0) + amount
            counts[name] = counts.get(name, 0) + 1
        self.report_box.add_widget(self.table_row("Item", "Dafa", "Total", -1))
        if len(totals) == 0:
            self.report_box.add_widget(Label(text="[b][color=d93333]Abhi koi kharcha nahi[/color][/b]",
                                             font_size=56, size_hint_y=None, height=120, markup=True))
            return
        sab_se_zyada = max(totals.values())
        rang_list = [NARANGI, NEELA, HARA, JAMNI, LAAL]
        number = 0
        for name in sorted(totals, key=lambda n: -totals[n]):
            self.report_box.add_widget(self.table_row(name, counts[name], f"{totals[name]:,}", number))
            self.report_box.add_widget(self.patti(totals[name] / sab_se_zyada,
                                                 rang_list[number % len(rang_list)]))
            number = number + 1

    def report_screen(self):
        screen = Screen(name="report")
        layout = DesignLayout(orientation="vertical", padding=40, spacing=26)
        self.report_heading = Label(
            text="[b][size=72][color=d93333]Report:[/color][/size][/b]\n"
                 "[b][color=666666]kis par sab se zyada kharch[/color][/b]",
            font_size=58, size_hint_y=None, height=190, halign="left", valign="middle",
            color=KAALA_TEXT, markup=True)
        self.report_heading.bind(size=self.report_heading.setter("text_size"))
        scroll = ScrollView()
        self.report_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=12)
        self.report_box.bind(minimum_height=self.report_box.setter("height"))
        scroll.add_widget(self.report_box)
        row = BoxLayout(orientation="horizontal", spacing=30, size_hint_y=None, height=180)
        b1 = GolButton(text="Backup Banao", font_size=50, background_color=NARANGI, color=(1,1,1,1))
        b1.bind(on_press=self.backup_banao)
        b2 = GolButton(text="Backup Lao", font_size=50, background_color=SURMAI, color=(1,1,1,1))
        b2.bind(on_press=self.backup_lao)
        row.add_widget(b1)
        row.add_widget(b2)
        layout.add_widget(self.report_heading)
        layout.add_widget(scroll)
        layout.add_widget(row)
        layout.add_widget(self.bara_button("Wapas", lambda x: self.jao("home"), SURMAI))
        screen.add_widget(layout)
        self.report_banao()
        return screen

    def backup_banao(self, instance):
        with open("backup.json", "w") as f:
            json.dump({"balance": self.balance, "kharchay": self.kharchay, "items": self.items}, f)
        self.report_heading.text = "[b][size=72][color=00a659]Backup ban gaya![/color][/size][/b]"

    def backup_lao(self, instance):
        if not os.path.exists("backup.json"):
            self.report_heading.text = "[b][size=72][color=d93333]Koi backup nahi mila![/color][/size][/b]"
            return
        with open("backup.json", "r") as f:
            data = json.load(f)
        self.balance = data.get("balance", self.balance)
        self.kharchay = data.get("kharchay", [])
        self.items = data.get("items", self.items)
        self.save_data()
        self.update_all()
        self.report_heading.text = "[b][size=72][color=00a659]Backup wapas aa gaya![/color][/size][/b]"

    def items_screen(self):
        screen = Screen(name="items")
        layout = DesignLayout(orientation="vertical", padding=40, spacing=30)
        self.items_label = Label(text=self.items_text(), font_size=58, size_hint_y=None, height=600,
                                 halign="left", valign="top", color=KAALA_TEXT, markup=True)
        self.items_label.bind(size=self.items_label.setter("text_size"))
        self.new_item_input = self.bara_input("Naya item, misal: Doodh, Atta")
        self.delete_spinner = GolSpinner(text="Delete ke liye item chuno", values=self.items,
                                         font_size=52, size_hint_y=None, height=180,
                                         option_cls=BaraOption, background_color=LAAL, color=(1, 1, 1, 1))
        self.delete_spinner.bind(text=self.delete_item_chuna)
        layout.add_widget(self.items_label)
        layout.add_widget(self.new_item_input)
        layout.add_widget(self.bara_button("Item Save Karo", self.save_item, NARANGI))
        layout.add_widget(self.delete_spinner)
        layout.add_widget(self.bara_button("Item Delete Karo", self.delete_item, LAAL))
        layout.add_widget(self.bara_button("Wapas", lambda x: self.jao("home"), SURMAI))
        layout.add_widget(Widget())
        screen.add_widget(layout)
        return screen

    def reset_screen(self):
        screen = Screen(name="reset")
        layout = DesignLayout(orientation="vertical", padding=40, spacing=30)
        self.reset_label = self.bara_label(
            "[b][size=72][color=8c4dd9]Naya Hisab[/color][/size][/b]\n"
            "[b][color=1a73e6]Naya hisab kis raqam se[/color][/b]\n"
            "[b][color=1a73e6]shuru karna hai?[/color][/b]", 500)
        self.total_input = self.bara_input("Naya total? Misal: 8000", True)
        layout.add_widget(self.reset_label)
        layout.add_widget(self.total_input)
        layout.add_widget(self.bara_button("Naya Hisab Shuru Karo", self.reset_data, JAMNI))
        layout.add_widget(self.bara_button("Wapas", lambda x: self.jao("home"), SURMAI))
        layout.add_widget(Widget())
        screen.add_widget(layout)
        return screen

    def load_data(self):
        self.balance = 500
        self.kharchay = []
        self.items = ["Chai", "Roti", "Petrol", "Sabzi"]
        if not os.path.exists("data.json"):
            return
        try:
            with open("data.json", "r") as f:
                data = json.load(f)
        except:
            return
        self.items = data.get("items", self.items)
        if "kharchay" in data:
            self.balance = data.get("balance", 500)
            self.kharchay = data.get("kharchay", [])
        elif "expenses" in data:
            self.kharchay = []
            total = 0
            for e in data.get("expenses", []):
                self.kharchay.append([e.get("item", "Kharcha"), e.get("amount", 0), e.get("date", "")])
                total = total + e.get("amount", 0)
            self.balance = data.get("balance", 0) + total
            self.save_data()

    def save_data(self):
        with open("data.json", "w") as f:
            json.dump({"balance": self.balance, "kharchay": self.kharchay, "items": self.items}, f)

    def update_all(self):
        self.card_update()
        self.list_banao()
        self.report_banao()
        self.items_label.text = self.items_text()
        self.spinner.values = self.items
        self.delete_spinner.values = self.items

    def item_chuna(self, spinner, text):
        if text != "Item Chuno":
            self.name_input.text = text

    def delete_item_chuna(self, spinner, text):
        self.item_delete_confirm = False

    def save_item(self, instance):
        self.item_delete_confirm = False
        text = self.new_item_input.text.strip()
        if text == "":
            self.items_label.text = "[b][color=d93333]Pehle naya item likho![/color][/b]\n\n" + self.items_text()
            return
        naye_items = []
        for name in text.split(","):
            name = name.strip()
            if name != "" and name not in self.items:
                self.items.append(name)
                naye_items.append(name)
        if len(naye_items) == 0:
            self.items_label.text = "[b][color=d93333]Ye item pehle se list mein hain[/color][/b]\n\n" + self.items_text()
            return
        self.save_data()
        self.new_item_input.text = ""
        self.update_all()
        self.items_label.text = f"[b][color=00a659]Save ho gaye: {', '.join(naye_items)}[/color][/b]\n\n" + self.items_text()

    def delete_item(self, instance):
        name = self.delete_spinner.text
        if name == "Delete ke liye item chuno":
            self.item_delete_confirm = False
            self.items_label.text = "[b][color=d93333]Pehle delete wala item chuno![/color][/b]\n\n" + self.items_text()
            return
        if self.item_delete_confirm == False or self.pending_item != name:
            self.item_delete_confirm = True
            self.pending_item = name
            self.items_label.text = f"[b][color=d93333]Pakka? {name} delete ho jayega!\nItem Delete dobara dabayen[/color][/b]\n\n" + self.items_text()
            return
        self.item_delete_confirm = False
        self.items.remove(name)
        self.save_data()
        self.delete_spinner.text = "Delete ke liye item chuno"
        if self.spinner.text == name:
            self.spinner.text = "Item Chuno"
            self.name_input.text = ""
        self.update_all()
        self.items_label.text = f"[b][color=00a659]{name} delete ho gaya[/color][/b]\n\n" + self.items_text()

    def total_kharcha(self):
        total = 0
        for x in self.kharchay:
            if isinstance(x, list):
                total = total + x[1]
            else:
                total = total + x
        return total

    def safe_name(self, name):
        return str(name).replace("[", "(").replace("]", ")")

    def items_text(self):
        if len(self.items) == 0:
            return "[b][color=8c4dd9]Abhi koi item nahi hai[/color][/b]"
        lines = ["[b][size=68][color=f28c1a]Mere Items:[/color][/size][/b]"]
        for name in self.items:
            lines.append(f"[color=00a659][b]*[/b][/color] [b][color=1a73e6]{self.safe_name(name)}[/color][/b]")
        return "\n".join(lines)

    def refresh(self, instance):
        self.load_data()
        self.update_all()

    def delete_last(self, instance):
        if len(self.kharchay) == 0:
            self.list_heading.text = "[b][color=d93333]Delete karne ko kuch nahi hai[/color][/b]"
            return
        self.kharchay.pop()
        self.save_data()
        self.update_all()

    def reset_data(self, instance):
        total_text = self.total_input.text.strip()
        if total_text == "":
            self.reset_confirm = False
            self.reset_label.text = "[b][color=d93333]Pehle naya total likho![/color][/b]"
            return
        new_total = int(total_text)
        if new_total == 0:
            self.reset_confirm = False
            self.reset_label.text = "[b][color=d93333]Total 0 nahi ho sakta![/color][/b]"
            return
        if self.reset_confirm == False or self.pending_total != new_total:
            self.reset_confirm = True
            self.pending_total = new_total
            self.reset_label.text = (
                f"[b][color=d93333]Pakka? Naya hisab[/color][/b]\n"
                f"[b][size=80][color=8c4dd9]{new_total:,}[/color][/size][/b]\n"
                f"[b][color=d93333]se shuru hoga, purane[/color][/b]\n"
                f"[b][color=d93333]kharchay delete ho jayenge![/color][/b]\n"
                f"[b][color=f28c1a]Dobara dabayen[/color][/b]")
            return
        self.reset_confirm = False
        self.balance = new_total
        self.kharchay = []
        self.save_data()
        self.total_input.text = ""
        self.reset_label.text = "[b][color=00a659]Naya hisab shuru ho gaya![/color][/b]"
        self.update_all()
        self.jao("home")

    def add_kharcha(self, instance):
        name = self.name_input.text.strip()
        amount_text = self.amount_input.text.strip()
        if name == "" or amount_text == "":
            self.add_label.text = "[b][color=d93333]Pehle naam aur paise\ndono likho![/color][/b]"
            return
        amount = int(amount_text)
        tareekh = self.date_input.text.strip()
        if tareekh == "":
            tareekh = str(date.today())
        self.kharchay.append([name, amount, tareekh])
        self.save_data()
        self.name_input.text = ""
        self.amount_input.text = ""
        self.date_input.text = str(date.today())
        self.spinner.text = "Item Chuno"
        baqi = self.balance - self.total_kharcha()
        baqi_rang = "00a659" if baqi >= 0 else "d93333"
        self.add_label.text = (
            f"[b][color=1a73e6]{self.safe_name(name)} ka {amount:,}[/color][/b]\n"
            f"[b][color=00a659]add ho gaya[/color][/b]\n"
            f"[b][size=80][color={baqi_rang}]Baqi: {baqi:,}[/color][/size][/b]")
        self.update_all()

KharchaApp().run()
