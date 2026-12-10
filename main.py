
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Line, Ellipse
from kivy.storage.jsonstore import JsonStore
from kivy.metrics import dp
from kivy.core.window import Window
import random

COLS = 20
ROWS = 20
SPEED = 0.16

Window.clearcolor = (0.025, 0.04, 0.10, 1)


# =========================
# SKINS
# =========================

SKINS = {
    "GREEN": {
        "head": (0.1, 1, 0.55, 1),
        "body": (0.05, 0.72, 0.38, 1),
        "food": (1, 0.25, 0.25, 1),
        "background": (0.025, 0.045, 0.12, 1),
        "grid": (0.12, 0.20, 0.34, 1),
        "eyes": (1, 0, 0, 1)
    },

    "BLUE": {
        "head": (0.2, 0.75, 1, 1),
        "body": (0.05, 0.4, 0.85, 1),
        "food": (1, 0.75, 0.1, 1),
        "background": (0.015, 0.04, 0.16, 1),
        "grid": (0.1, 0.25, 0.5, 1),
        "eyes": (1, 0.9, 0.1, 1)
    },

    "PURPLE": {
        "head": (0.85, 0.4, 1, 1),
        "body": (0.55, 0.15, 0.8, 1),
        "food": (1, 0.4, 0.65, 1),
        "background": (0.09, 0.025, 0.15, 1),
        "grid": (0.3, 0.1, 0.4, 1),
        "eyes": (1, 0.3, 0.8, 1)
    },

    "FIRE": {
        "head": (1, 0.8, 0.1, 1),
        "body": (1, 0.35, 0.05, 1),
        "food": (0.2, 1, 0.5, 1),
        "background": (0.12, 0.025, 0.015, 1),
        "grid": (0.4, 0.12, 0.04, 1),
        "eyes": (1, 1, 1, 1)
    },

    "ICE": {
        "head": (0.8, 1, 1, 1),
        "body": (0.25, 0.75, 0.9, 1),
        "food": (1, 0.25, 0.35, 1),
        "background": (0.65, 0.85, 1, 1),
        "grid": (0.45, 0.68, 0.85, 1),
        "eyes": (0.02, 0.15, 0.35, 1)
    },

    "GOLD": {
        "head": (1, 0.9, 0.25, 1),
        "body": (0.85, 0.55, 0.05, 1),
        "food": (1, 0.2, 0.3, 1),
        "background": (0.1, 0.07, 0.015, 1),
        "grid": (0.4, 0.3, 0.08, 1),
        "eyes": (0.65, 0.02, 0.02, 1)
    }
}


# =========================
# GAME BOARD
# =========================

class GameBoard(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.snake = []
        self.food = (10, 10)
        self.direction = (1, 0)
        self.game_active = False
        self.clock_event = None
        self.score = 0

        self.bind(size=self.draw_game, pos=self.draw_game)
        self.reset_game()

    def reset_game(self):
        self.snake = [(10, 10), (9, 10), (8, 10)]
        self.direction = (1, 0)
        self.score = 0
        self.food = self.create_food()
        self.draw_game()

    def create_food(self):
        while True:
            food = (
                random.randint(0, COLS - 1),
                random.randint(0, ROWS - 1)
            )

            if food not in self.snake:
                return food

    def stop_game(self):
        self.game_active = False

        if self.clock_event is not None:
            self.clock_event.cancel()
            self.clock_event = None

    def start_game(self):
        self.stop_game()
        self.reset_game()
        self.game_active = True

        app = App.get_running_app()
        app.update_score(0)

        self.clock_event = Clock.schedule_interval(
            self.move_snake, SPEED
        )

    def set_direction(self, direction):
        if not self.game_active:
            return

        directions = {
            "UP": (0, 1),
            "DOWN": (0, -1),
            "LEFT": (-1, 0),
            "RIGHT": (1, 0)
        }

        new_direction = directions[direction]

        if (
            new_direction[0] == -self.direction[0]
            and new_direction[1] == -self.direction[1]
        ):
            return

        self.direction = new_direction
        self.draw_game()

    def move_snake(self, dt):
        if not self.game_active:
            return

        x, y = self.snake[0]

        new_head = (
            x + self.direction[0],
            y + self.direction[1]
        )

        if (
            new_head[0] < 0 or new_head[0] >= COLS
            or new_head[1] < 0 or new_head[1] >= ROWS
        ):
            self.end_game()
            return

        eating = new_head == self.food
        body = self.snake if eating else self.snake[:-1]

        if new_head in body:
            self.end_game()
            return

        self.snake.insert(0, new_head)

        if eating:
            self.score += 1
            self.food = self.create_food()
            App.get_running_app().update_score(self.score)
        else:
            self.snake.pop()

        self.draw_game()

    def end_game(self):
        self.stop_game()
        App.get_running_app().game_over()

    # =========================
    # DRAW GAME
    # =========================

    def draw_game(self, *args):
        self.canvas.clear()

        cell_w = self.width / COLS
        cell_h = self.height / ROWS

        skin = App.get_running_app().current_skin

        with self.canvas:

            # BACKGROUND
            Color(*skin["background"])
            Rectangle(pos=self.pos, size=self.size)

            # GRID
            Color(*skin["grid"])

            for x in range(COLS + 1):
                px = self.x + x * cell_w
                Line(
                    points=[
                        px, self.y,
                        px, self.y + self.height
                    ],
                    width=0.5
                )

            for y in range(ROWS + 1):
                py = self.y + y * cell_h
                Line(
                    points=[
                        self.x, py,
                        self.x + self.width, py
                    ],
                    width=0.5
                )

            # FOOD
            fx, fy = self.food

            Color(*skin["food"])
            Rectangle(
                pos=(
                    self.x + fx * cell_w + 2,
                    self.y + fy * cell_h + 2
                ),
                size=(cell_w - 4, cell_h - 4)
            )

            # SNAKE
            for index, (sx, sy) in enumerate(self.snake):

                if index == 0:
                    Color(*skin["head"])
                else:
                    Color(*skin["body"])

                Rectangle(
                    pos=(
                        self.x + sx * cell_w + 2,
                        self.y + sy * cell_h + 2
                    ),
                    size=(cell_w - 4, cell_h - 4)
                )

                # EYES
                if index == 0:

                    Color(*skin["eyes"])

                    eye_size = cell_w * 0.16

                    if self.direction == (1, 0):
                        positions = [
                            (0.65, 0.68),
                            (0.65, 0.22)
                        ]

                    elif self.direction == (-1, 0):
                        positions = [
                            (0.18, 0.68),
                            (0.18, 0.22)
                        ]

                    elif self.direction == (0, 1):
                        positions = [
                            (0.22, 0.65),
                            (0.68, 0.65)
                        ]

                    else:
                        positions = [
                            (0.22, 0.18),
                            (0.68, 0.18)
                        ]

                    for ex, ey in positions:
                        Ellipse(
                            pos=(
                                self.x + sx * cell_w + cell_w * ex,
                                self.y + sy * cell_h + cell_h * ey
                            ),
                            size=(eye_size, eye_size)
                        )


# =========================
# GAME SCREEN
# =========================

class GameScreen(Screen):

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)

        self.app = app

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(8)
        )

        title = Label(
            text="[b]SNAKE GAME[/b]",
            markup=True,
            font_size="27sp",
            color=(0.2, 1, 0.65, 1),
            size_hint_y=None,
            height=dp(45)
        )

        layout.add_widget(title)

        score_layout = BoxLayout(
            size_hint_y=None,
            height=dp(35)
        )

        self.score_label = Label(
            text="SCORE: 0",
            font_size="17sp",
            color=(1, 1, 1, 1)
        )

        self.best_label = Label(
            text=f"BEST: {app.best_score}",
            font_size="17sp",
            color=(1, 0.85, 0.2, 1)
        )

        score_layout.add_widget(self.score_label)
        score_layout.add_widget(self.best_label)

        layout.add_widget(score_layout)

        self.board = GameBoard()
        layout.add_widget(self.board)

        controls = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(125),
            spacing=dp(5)
        )

        up_button = self.make_button("UP")
        up_button.bind(
            on_press=lambda instance:
            self.board.set_direction("UP")
        )

        controls.add_widget(up_button)

        middle = BoxLayout(spacing=dp(5))

        for direction in ["LEFT", "DOWN", "RIGHT"]:
            button = self.make_button(direction)

            button.bind(
                on_press=lambda instance, d=direction:
                self.board.set_direction(d)
            )

            middle.add_widget(button)

        controls.add_widget(middle)
        layout.add_widget(controls)

        bottom = BoxLayout(
            size_hint_y=None,
            height=dp(55),
            spacing=dp(8)
        )

        self.action_button = self.make_button("START")
        self.action_button.bind(on_press=self.start_game)

        menu_button = self.make_button("MENU")
        menu_button.bind(on_press=self.go_menu)

        bottom.add_widget(self.action_button)
        bottom.add_widget(menu_button)

        layout.add_widget(bottom)

        self.add_widget(layout)

    def make_button(self, text):
        return Button(
            text=text,
            font_size="17sp",
            bold=True,
            background_normal="",
            background_color=(0.08, 0.25, 0.48, 1)
        )

    def start_game(self, instance):
        self.app.close_popup()
        self.board.start_game()
        self.action_button.text = "RESTART"

    def go_menu(self, instance):
        self.board.stop_game()
        self.app.close_popup()
        self.app.sm.current = "menu"


# =========================
# MAIN MENU
# =========================

class MenuScreen(Screen):

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)

        self.app = app

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(25),
            spacing=dp(18)
        )

        layout.add_widget(Widget())

        title = Label(
            text="[b]SNAKE[/b]",
            markup=True,
            font_size="48sp",
            color=(0.1, 1, 0.55, 1),
            size_hint_y=None,
            height=dp(80)
        )

        subtitle = Label(
            text="THE CLASSIC SNAKE GAME",
            font_size="15sp",
            color=(0.65, 0.8, 1, 1),
            size_hint_y=None,
            height=dp(35)
        )

        layout.add_widget(title)
        layout.add_widget(subtitle)

        play = self.make_button(
            "PLAY",
            (0.05, 0.65, 0.35, 1)
        )
        play.bind(on_press=self.play_game)

        skins = self.make_button(
            "SKINS",
            (0.12, 0.3, 0.65, 1)
        )
        skins.bind(
            on_press=lambda instance:
            setattr(self.app.sm, "current", "skins")
        )

        layout.add_widget(play)
        layout.add_widget(skins)

        best = Label(
            text=f"BEST SCORE: {app.best_score}",
            font_size="16sp",
            color=(1, 0.85, 0.2, 1),
            size_hint_y=None,
            height=dp(40)
        )

        layout.add_widget(best)
        layout.add_widget(Widget())

        self.add_widget(layout)

    def make_button(self, text, color):
        return Button(
            text=text,
            font_size="23sp",
            bold=True,
            size_hint_y=None,
            height=dp(65),
            background_normal="",
            background_color=color
        )

    def play_game(self, instance):
        self.app.play_game()


# =========================
# SKINS SCREEN
# =========================

class SkinsScreen(Screen):

    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)

        self.app = app

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(12)
        )

        title = Label(
            text="[b]CHOOSE YOUR SKIN[/b]",
            markup=True,
            font_size="25sp",
            color=(0.2, 1, 0.65, 1),
            size_hint_y=None,
            height=dp(65)
        )

        layout.add_widget(title)

        self.selected_label = Label(
            text=f"SELECTED: {app.selected_skin}",
            font_size="18sp",
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=dp(40)
        )

        layout.add_widget(self.selected_label)

        for name, skin in SKINS.items():

            button = Button(
                text=name,
                font_size="19sp",
                bold=True,
                size_hint_y=None,
                height=dp(55),
                background_normal="",
                background_color=skin["body"]
            )

            button.bind(
                on_press=lambda instance, n=name:
                self.choose_skin(n)
            )

            layout.add_widget(button)

        back = Button(
            text="BACK TO MENU",
            font_size="18sp",
            size_hint_y=None,
            height=dp(55),
            background_normal="",
            background_color=(0.08, 0.25, 0.48, 1)
        )

        back.bind(
            on_press=lambda instance:
            setattr(self.app.sm, "current", "menu")
        )

        layout.add_widget(back)

        self.add_widget(layout)

    def choose_skin(self, name):
        self.app.selected_skin = name
        self.app.current_skin = SKINS[name]

        self.selected_label.text = f"SELECTED: {name}"

        self.app.game_screen.board.draw_game()


# =========================
# MAIN APP
# =========================

class SnakeGameApp(App):

    def build(self):

        self.store = JsonStore("snake_data.json")

        if self.store.exists("record"):
            self.best_score = self.store.get("record")["score"]
        else:
            self.best_score = 0

        self.selected_skin = "GREEN"
        self.current_skin = SKINS[self.selected_skin]

        self.game_popup = None

        self.sm = ScreenManager()

        with self.sm.canvas.before:
            Color(0,0,0,1)
            self.bg_rect = Rectangle(
                pos=self.sm.pos,
                size=self.sm.size
            )

        self.sm.bind(
            pos=lambda instance, value:
            setattr(self.bg_rect, "pos", value),
            size=lambda instance, value:
            setattr(self.bg_rect, "size", value)
        )

        self.menu_screen = MenuScreen(self, name="menu")
        self.game_screen = GameScreen(self, name="game")
        self.skins_screen = SkinsScreen(self, name="skins")

        self.sm.add_widget(self.menu_screen)
        self.sm.add_widget(self.game_screen)
        self.sm.add_widget(self.skins_screen)

        self.sm.current = "menu"

        return self.sm

    def play_game(self):
        self.sm.current = "game"
        self.game_screen.start_game(None)

    def close_popup(self):
        if self.game_popup is not None:
            self.game_popup.dismiss()
            self.game_popup = None

    def update_score(self, score):
        self.game_screen.score_label.text = f"SCORE: {score}"

        if score > self.best_score:
            self.best_score = score

            self.game_screen.best_label.text = (
                f"BEST: {self.best_score}"
            )

            self.store.put(
                "record",
                score=self.best_score
            )

    def game_over(self):

        if self.game_popup is not None:
            return

        content = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(10)
        )

        message = Label(
            text=f"GAME OVER\nYour Score: {self.game_screen.board.score}",
            font_size="24sp",
            color=(1, 0.3, 0.3, 1)
        )

        retry = Button(
            text="PLAY AGAIN",
            size_hint_y=None,
            height=dp(50),
            background_normal="",
            background_color=(0.05, 0.65, 0.35, 1)
        )

        content.add_widget(message)
        content.add_widget(retry)

        self.game_popup = Popup(
            title="GAME OVER",
            content=content,
            size_hint=(0.85, 0.45),
            auto_dismiss=False
        )

        retry.bind(on_press=self.restart_game)

        self.game_popup.open()

    def restart_game(self, instance):
        self.close_popup()

        self.sm.current = "game"
        self.game_screen.start_game(None)


if __name__ == "__main__":
    SnakeGameApp().run()
