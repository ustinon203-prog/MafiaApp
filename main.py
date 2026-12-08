import random
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup

# Тёмный фон приложения (RGBA: значения от 0.0 до 1.0)
Window.clearcolor = (0.07, 0.08, 0.11, 1)


def assign_roles(players):
    """Распределяет роли по количеству игроков."""
    count = len(players)
    if count == 0:
        return {}

    mafia_count = max(1, count // 3)
    pool = ["Мафия"] * mafia_count

    if count >= 4:
        pool.append("Шериф")
    if count >= 5:
        pool.append("Доктор")

    while len(pool) < count:
        pool.append("Мирный")

    random.shuffle(pool)
    return {name: role for name, role in zip(players, pool)}


class MafiaGameScreen(BoxLayout):
    """Главный экран шаблона игры Мафия."""

    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=14, spacing=10, **kwargs)
        self.players = []
        self.roles = {}
        self.phase = "Лобби"
        self.day_number = 0

        self.header_lbl = Label(
            text="МАФИЯ • ЛОББИ",
            font_size="22sp",
            bold=True,
            size_hint_y=None,
            height=44,
            color=(0.95, 0.28, 0.32, 1),
        )
        self.add_widget(self.header_lbl)

        self.status_lbl = Label(
            text="Добавь игроков (от 4 человек) и начни игру",
            font_size="14sp",
            size_hint_y=None,
            height=34,
            color=(0.75, 0.78, 0.85, 1),
        )
        self.add_widget(self.status_lbl)

        add_bar = BoxLayout(size_hint_y=None, height=46, spacing=8)
        self.name_input = TextInput(
            hint_text="Имя игрока...",
            multiline=False,
            font_size="16sp",
            background_color=(0.14, 0.16, 0.22, 1),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.55, 0.58, 0.65, 1),
        )
        add_btn = Button(
            text="+ Добавить",
            size_hint_x=0.36,
            background_normal="",
            background_color=(0.20, 0.55, 0.35, 1),
            bold=True,
        )
        add_btn.bind(on_press=self.add_player)
        add_bar.add_widget(self.name_input)
        add_bar.add_widget(add_btn)
        self.add_widget(add_bar)

        scroll = ScrollView(size_hint=(1, 1))
        self.list_layout = GridLayout(cols=1, spacing=8, size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter("height"))
        scroll.add_widget(self.list_layout)
        self.add_widget(scroll)

        controls = BoxLayout(size_hint_y=None, height=52, spacing=8)
        self.start_btn = Button(
            text="Раздать роли / Старт",
            background_normal="",
            background_color=(0.78, 0.18, 0.24, 1),
            bold=True,
        )
        self.start_btn.bind(on_press=self.start_game)

        self.next_phase_btn = Button(
            text="След. фаза",
            background_normal="",
            background_color=(0.22, 0.38, 0.68, 1),
            bold=True,
            disabled=True,
        )
        self.next_phase_btn.bind(on_press=self.next_phase)

        controls.add_widget(self.start_btn)
        controls.add_widget(self.next_phase_btn)
        self.add_widget(controls)

        self.refresh_players()

    def show_popup(self, title, message):
        content = BoxLayout(orientation="vertical", padding=12, spacing=10)
        lbl = Label(text=message, font_size="16sp", halign="center", valign="middle")
        lbl.bind(size=lbl.setter("text_size"))
        btn = Button(text="Закрыть", size_hint_y=None, height=44)
        content.add_widget(lbl)
        content.add_widget(btn)
        popup = Popup(title=title, content=content, size_hint=(0.82, 0.42))
        btn.bind(on_press=popup.dismiss)
        popup.open()

    def add_player(self, _instance):
        name = self.name_input.text.strip()
        if not name:
            return
        if name in self.players or name in self.roles:
            self.show_popup("Внимание", f"Игрок «{name}» уже есть в списке.")
            return
        self.players.append(name)
        self.name_input.text = ""
        self.refresh_players()

    def start_game(self, _instance):
        if len(self.players) < 4:
            self.show_popup("Мало игроков", "Для старта нужно минимум 4 игрока.")
            return
        self.roles = assign_roles(self.players)
        self.day_number = 1
        self.phase = "Ночь"
        self.next_phase_btn.disabled = False
        self.update_header()
        self.refresh_players()
        self.show_popup(
            "Роли розданы",
            "Нажми на имя игрока, чтобы посмотреть его роль.",
        )

    def next_phase(self, _instance):
        if self.phase == "Ночь":
            self.phase = "День"
        else:
            self.phase = "Ночь"
            self.day_number += 1
        self.update_header()
        self.check_win_condition()

    def eliminate_player(self, name):
        if name in self.players:
            self.players.remove(name)
            self.refresh_players()
            self.show_popup("Выбывание", f"Игрок «{name}» выбыл из игры.")
            self.check_win_condition()

    def check_win_condition(self):
        mafia_alive = sum(1 for p in self.players if self.roles.get(p) == "Мафия")
        town_alive = len(self.players) - mafia_alive
        if len(self.players) == 0:
            return
        if mafia_alive == 0:
            self.show_popup("Победа города!", "Вся мафия раскрыта и выбыла.")
            self.next_phase_btn.disabled = True
        elif mafia_alive >= town_alive:
            self.show_popup("Победа мафии!", "Мафии стало не меньше, чем мирных жителей.")
            self.next_phase_btn.disabled = True

    def update_header(self):
        if self.phase == "Лобби":
            self.header_lbl.text = "МАФИЯ • ЛОББИ"
            self.status_lbl.text = f"Игроков: {len(self.players)}"
        else:
            icon = "🌙" if self.phase == "Ночь" else "☀️"
            self.header_lbl.text = f"{icon} ДЕНЬ {self.day_number} — {self.phase.upper()}"
            mafia_alive = sum(1 for p in self.players if self.roles.get(p) == "Мафия")
            self.status_lbl.text = f"Живых: {len(self.players)} | Мафии в игре: {mafia_alive}"

    def refresh_players(self):
        self.list_layout.clear_widgets()
        self.update_header()
        for name in self.players:
            row = BoxLayout(size_hint_y=None, height=48, spacing=8)
            role_btn = Button(
                text=f"{name}  [показать роль]",
                background_normal="",
                background_color=(0.15, 0.18, 0.25, 1),
                halign="left",
            )
            role_btn.bind(
                on_press=lambda _btn, p=name: self.show_popup(
                    f"Роль: {p}",
                    f"Твоя роль: {self.roles.get(p, 'Роль ещё не выдана')}",
                )
            )
            kick_btn = Button(
                text="Выгнать",
                size_hint_x=0.28,
                background_normal="",
                background_color=(0.45, 0.16, 0.18, 1),
            )
            kick_btn.bind(on_press=lambda _btn, p=name: self.eliminate_player(p))
            row.add_widget(role_btn)
            row.add_widget(kick_btn)
            self.list_layout.add_widget(row)


class MafiaApp(App):
    def build(self):
        self.title = "Мафия ВК"
        return MafiaGameScreen()


if __name__ == "__main__":
    MafiaApp().run()
