import os
import sqlite3
import hashlib
import secrets

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup

Window.clearcolor = (0.015, 0.035, 0.085, 1)

GOLD = (1, 0.72, 0.20, 1)
BLUE = (0.04, 0.12, 0.25, 1)
WHITE = (0.94, 0.96, 1, 1)
GREY = (0.65, 0.72, 0.82, 1)

DB = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "aip_database.db"
)

LESSONS = {
    "Introduction to Aviation":
        "Aviation is the operation and development of aircraft.",
    "Principles of Flight":
        "The four forces of flight are lift, weight, thrust and drag.",
    "Aircraft Components":
        "Aircraft components include wings, fuselage, tail and landing gear.",
    "Air Traffic Control":
        "ATC helps aircraft operate safely and efficiently.",
    "Aviation Weather":
        "Pilots study wind, visibility, clouds and pressure."
}

DICTIONARY = {
    "Aircraft": "A machine designed to fly.",
    "Airport": "A place where aircraft take off and land.",
    "Altitude": "Vertical distance above a reference level.",
    "Runway": "A prepared surface for aircraft takeoff and landing.",
    "Pilot": "A person trained to operate an aircraft.",
    "Cockpit": "The area where pilots control an aircraft.",
    "ATC": "Air Traffic Control.",
    "CPL": "Commercial Pilot Licence.",
    "PPL": "Private Pilot Licence.",
    "VFR": "Visual Flight Rules.",
    "IFR": "Instrument Flight Rules."
}

QUESTIONS = [
    ("What are the four forces of flight?",
     ["Lift, weight, thrust and drag", "Fuel, rain and wind"], 0),
    ("What does ATC mean?",
     ["Air Traffic Control", "Aircraft Training Centre"], 0),
    ("What is a runway used for?",
     ["Aircraft takeoff and landing", "Parking cars"], 0),
    ("What does CPL mean?",
     ["Commercial Pilot Licence", "Captain Pilot Level"], 0)
]


def db_connection():
    return sqlite3.connect(DB)


def initialize_database():
    with db_connection() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS posts(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS likes(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL,
                username TEXT NOT NULL,
                UNIQUE(post_id, username),
                FOREIGN KEY(post_id) REFERENCES posts(id)
            )
        """)


def make_hash(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        200000
    ).hex()


def label(text, size=16, color=WHITE, height=50):
    item = Label(
        text=text,
        font_size=dp(size),
        color=color,
        size_hint_y=None,
        height=dp(height),
        halign="left",
        valign="middle"
    )
    item.bind(
        width=lambda obj, value:
        setattr(obj, "text_size", (value, None))
    )
    return item


def button(text, callback, color=BLUE):
    item = Button(
        text=text,
        size_hint_y=None,
        height=dp(50),
        background_normal="",
        background_color=color,
        color=WHITE,
        font_size=dp(14),
        bold=True
    )
    item.bind(on_release=callback)
    return item


def input_field(hint, password=False):
    return TextInput(
        hint_text=hint,
        password=password,
        multiline=False,
        size_hint_y=None,
        height=dp(50),
        background_color=BLUE,
        foreground_color=WHITE,
        hint_text_color=GREY
    )


def message(title, text):
    box = BoxLayout(
        orientation="vertical",
        padding=dp(12),
        spacing=dp(10)
    )
    box.add_widget(label(text, 14, WHITE, 100))
    close = button("OK", lambda *_: popup.dismiss())
    box.add_widget(close)

    popup = Popup(
        title=title,
        content=box,
        size_hint=(0.85, 0.35)
    )
    popup.open()


class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(22),
            spacing=dp(12)
        )

        layout.add_widget(label("✈ AIP", 32, GOLD, 65))
        layout.add_widget(label("AVIATION IS POSSIBLE", 16, WHITE, 45))
        layout.add_widget(label("WELCOME BACK", 21, GOLD, 50))

        self.username = input_field("Username")
        self.password = input_field("Password", True)

        layout.add_widget(self.username)
        layout.add_widget(self.password)
        layout.add_widget(button("LOGIN", self.login, GOLD))
        layout.add_widget(button("CREATE ACCOUNT", self.register))

        self.add_widget(layout)

    def login(self, *_):
        username = self.username.text.strip()
        password = self.password.text

        if not username or not password:
            message("Login", "Enter your username and password.")
            return

        with db_connection() as con:
            row = con.execute(
                "SELECT salt, password_hash FROM users WHERE username=?",
                (username,)
            ).fetchone()

        if not row:
            message("Login", "Account not found.")
            return

        salt, saved_hash = row

        if not secrets.compare_digest(make_hash(password, salt), saved_hash):
            message("Login", "Incorrect password.")
            return

        app = App.get_running_app()
        app.current_user = username
        self.username.text = ""
        self.password.text = ""
        self.manager.current = "dashboard"

    def register(self, *_):
        self.manager.current = "register"


class RegisterScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation="vertical",
            padding=dp(22),
            spacing=dp(12)
        )

        layout.add_widget(label("CREATE AIP ACCOUNT", 21, GOLD, 60))

        self.username = input_field("Choose username")
        self.password = input_field("Choose password", True)
        self.confirm = input_field("Confirm password", True)

        layout.add_widget(self.username)
        layout.add_widget(self.password)
        layout.add_widget(self.confirm)
        layout.add_widget(button("REGISTER", self.create_account, GOLD))
        layout.add_widget(button("BACK TO LOGIN", self.back))

        self.add_widget(layout)

    def create_account(self, *_):
        username = self.username.text.strip()
        password = self.password.text

        if not username or not password or not self.confirm.text:
            message("Register", "Fill in all fields.")
            return

        if len(username) < 3:
            message("Register", "Username needs at least 3 characters.")
            return

        if len(password) < 8:
            message("Register", "Password needs at least 8 characters.")
            return

        if password != self.confirm.text:
            message("Register", "Passwords do not match.")
            return

        salt = secrets.token_hex(16)
        hashed = make_hash(password, salt)

        try:
            with db_connection() as con:
                con.execute(
                    "INSERT INTO users(username,salt,password_hash) VALUES(?,?,?)",
                    (username, salt, hashed)
                )

            message("Success", "Your AIP account has been created.")
            self.username.text = ""
            self.password.text = ""
            self.confirm.text = ""
            self.manager.current = "login"

        except sqlite3.IntegrityError:
            message("Register", "That username already exists.")

    def back(self, *_):
        self.manager.current = "login"


class DashboardScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.main = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(8)
        )

        header = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(65)
        )
        header.add_widget(label("✈ AIP", 23, GOLD, 35))
        header.add_widget(label("AVIATION IS POSSIBLE", 11, GREY, 25))

        self.main.add_widget(header)

        self.body = BoxLayout(
            orientation="vertical",
            spacing=dp(8)
        )
        self.main.add_widget(self.body)

        nav = GridLayout(
            cols=4,
            size_hint_y=None,
            height=dp(52),
            spacing=dp(4)
        )

        for name, action in [
            ("HOME", self.home),
            ("ACADEMY", self.academy),
            ("COMMUNITY", self.community),
            ("PROFILE", self.profile)
        ]:
            nav.add_widget(button(name, action, GOLD))

        self.main.add_widget(nav)
        self.add_widget(self.main)

    def clear(self):
        self.body.clear_widgets()

    def content(self):
        scroll = ScrollView()
        box = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            padding=dp(5),
            size_hint_y=None
        )
        box.bind(minimum_height=box.setter("height"))
        scroll.add_widget(box)
        self.body.add_widget(scroll)
        return box

    def home(self, *_):
        self.clear()
        box = self.content()

        username = App.get_running_app().current_user

        box.add_widget(label("WELCOME TO AIP", 23, GOLD, 55))
        box.add_widget(label("Hello, " + username, 17, WHITE, 45))
        box.add_widget(label("Your aviation learning journey starts here.", 14, GREY, 60))

        for name, action in [
            ("AVIATION ACADEMY", self.academy),
            ("AVIATION DICTIONARY", self.dictionary),
            ("AVIATION QUIZ", self.quiz),
            ("SCHOLARSHIPS", self.scholarships),
            ("COMMUNITY", self.community),
            ("MY PROFILE", self.profile)
        ]:
            box.add_widget(button(name, action))

        box.add_widget(label("LEARN • CONNECT • FLY", 16, GOLD, 55))

    def academy(self, *_):
        self.clear()
        box = self.content()
        box.add_widget(label("AVIATION ACADEMY", 22, GOLD, 55))

        for title, description in LESSONS.items():
            box.add_widget(label(title, 17, GOLD, 40))
            box.add_widget(label(description, 14, WHITE, 85))

    def dictionary(self, *_):
        self.clear()
        box = self.content()
        box.add_widget(label("AVIATION DICTIONARY", 21, GOLD, 55))

        search = input_field("Search aviation terms")
        box.add_widget(search)

        results = BoxLayout(
            orientation="vertical",
            spacing=dp(5),
            size_hint_y=None
        )
        results.bind(minimum_height=results.setter("height"))
        box.add_widget(results)

        def display(query=""):
            results.clear_widgets()
            for word, meaning in DICTIONARY.items():
                if query.lower() in word.lower():
                    results.add_widget(label(word, 17, GOLD, 35))
                    results.add_widget(label(meaning, 14, WHITE, 50))

        search.bind(text=lambda obj, value: display(value))
        display()

    def quiz(self, *_):
        self.clear()
        box = self.content()
        self.quiz_index = 0
        self.score = 0
        self.show_question(box)

    def show_question(self, box):
        box.clear_widgets()

        if self.quiz_index >= len(QUESTIONS):
            box.add_widget(label("QUIZ COMPLETED!", 23, GOLD, 60))
            box.add_widget(
                label(f"Your score: {self.score}/{len(QUESTIONS)}", 20, WHITE, 60)
            )
            box.add_widget(button("TRY AGAIN", self.quiz))
            return

        question, options, answer = QUESTIONS[self.quiz_index]

        box.add_widget(
            label(f"QUESTION {self.quiz_index + 1}", 18, GOLD, 45)
        )
        box.add_widget(label(question, 16, WHITE, 85))

        for index, option in enumerate(options):
            def choose(instance, selected=index):
                if selected == answer:
                    self.score += 1
                self.quiz_index += 1
                self.show_question(box)

            box.add_widget(button(option, choose))

    def community(self, *_):
        self.clear()
        box = self.content()

        box.add_widget(label("AIP COMMUNITY", 22, GOLD, 55))
        box.add_widget(label("Share your aviation ideas.", 14, GREY, 40))

        self.post_input = TextInput(
            hint_text="Write your post...",
            multiline=True,
            size_hint_y=None,
            height=dp(100),
            background_color=BLUE,
            foreground_color=WHITE
        )
        box.add_widget(self.post_input)
        box.add_widget(button("PUBLISH POST", self.publish_post, GOLD))
        box.add_widget(label("LATEST POSTS", 18, GOLD, 45))

        with db_connection() as con:
            posts = con.execute(
                "SELECT id, username, content, created_at FROM posts ORDER BY id DESC LIMIT 50"
            ).fetchall()

            counts = dict(con.execute(
                "SELECT post_id, COUNT(*) FROM likes GROUP BY post_id"
            ).fetchall())

        if not posts:
            box.add_widget(label("No posts yet. Be the first!", 14, GREY, 55))

        for post_id, username, content, created in posts:
            box.add_widget(label(username + " | " + created, 13, GOLD, 35))
            box.add_widget(label(content, 14, WHITE, 85))
            count = counts.get(post_id, 0)
            box.add_widget(
                button(
                    f"LIKE ({count})",
                    lambda instance, pid=post_id: self.like_post(pid)
                )
            )

    def publish_post(self, *_):
        text = self.post_input.text.strip()

        if not text:
            message("Community", "Write a post first.")
            return

        if len(text) > 1000:
            message("Community", "Maximum post length is 1000 characters.")
            return

        username = App.get_running_app().current_user

        with db_connection() as con:
            con.execute(
                "INSERT INTO posts(username,content) VALUES(?,?)",
                (username, text)
            )

        self.community()

    def like_post(self, post_id):
        username = App.get_running_app().current_user

        try:
            with db_connection() as con:
                con.execute(
                    "INSERT INTO likes(post_id,username) VALUES(?,?)",
                    (post_id, username)
                )
        except sqlite3.IntegrityError:
            message("Community", "You already liked this post.")

        self.community()

    def scholarships(self, *_):
        self.clear()
        box = self.content()

        box.add_widget(label("AVIATION SCHOLARSHIPS", 21, GOLD, 55))
        box.add_widget(label(
            "Explore opportunities for aviation education and pilot training.",
            15, WHITE, 90
        ))
        box.add_widget(label("FUNDING RESEARCH", 18, GOLD, 45))
        box.add_widget(label(
            "Research flight schools, scholarships, government sponsorships and education loans.",
            14, WHITE, 100
        ))
        box.add_widget(label("Verify opportunities through official organisations.", 14, GREY, 70))

    def profile(self, *_):
        self.clear()
        box = self.content()

        username = App.get_running_app().current_user

        with db_connection() as con:
            row = con.execute(
                "SELECT created_at FROM users WHERE username=?",
                (username,)
            ).fetchone()

        box.add_widget(label("MY PROFILE", 23, GOLD, 55))
        box.add_widget(label("Username: " + username, 17, WHITE, 50))
        box.add_widget(label(
            "Member since: " + (row[0] if row else "Unknown"),
            13, GREY, 45
        ))
        box.add_widget(label("AVIATION IS POSSIBLE", 17, GOLD, 60))
        box.add_widget(button("LOG OUT", self.logout, (0.65, 0.12, 0.12, 1)))

    def logout(self, *_):
        App.get_running_app().current_user = None
        self.manager.current = "login"


class AIPApp(App):
    current_user = None

    def build(self):
        self.title = "AIP - Aviation Is Possible"
        initialize_database()

        manager = ScreenManager()
        manager.add_widget(LoginScreen(name="login"))
        manager.add_widget(RegisterScreen(name="register"))
        manager.add_widget(DashboardScreen(name="dashboard"))

        return manager


if __name__ == "__main__":
    AIPApp().run()