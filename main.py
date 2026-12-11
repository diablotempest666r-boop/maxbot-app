import json
import os
import threading
import urllib.request
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.textinput import TextInput
from kivy.utils import platform

API_KEY = "ВАШ_КЛЮЧ_OPENROUTER"

Window.clearcolor = (0.02, 0.02, 0.06, 1)

class RobotVoice:
    def __init__(self):
        self.tts = None
        if platform == 'android':
            from jnius import autoclass
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
            Locale = autoclass('java.util.Locale')
            self.tts = TextToSpeech(PythonActivity.mActivity, None)
            self.tts.setLanguage(Locale("ru", "RU"))
            self.tts.setPitch(0.72)
            self.tts.setSpeechRate(1.08)

    def speak(self, text):
        if self.tts and platform == 'android':
            from jnius import autoclass
            TextToSpeech = autoclass('android.speech.tts.TextToSpeech')
            self.tts.speak(text, TextToSpeech.QUEUE_FLUSH, None, None)

voice = RobotVoice()

class SafetyScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=30, spacing=20)
        layout.add_widget(Label(
            text="[b]MAXBOT — БЕЗОПАСНАЯ ЗОНА (0+)[/b]",
            markup=True, font_size='22sp', color=(0, 0.75, 1, 1)
        ))
        layout.add_widget(Label(
            text="• Встроенный фильтр контента: строго БЕЗ 18+\n"
                 "• Дружелюбное общение, юмор и помощь в учёбе\n"
                 "• Ваши данные и профиль защищены",
            font_size='16sp', halign='center', color=(0.85, 0.9, 1, 1)
        ))
        btn = Button(
            text="ПРИНЯТЬ И ПРОДОЛЖИТЬ",
            size_hint=(1, 0.2), background_color=(0.54, 0.17, 0.89, 1),
            bold=True, font_size='18sp'
        )
        btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'auth'))
        layout.add_widget(btn)
        self.add_widget(layout)

class AuthScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=25, spacing=12)
        layout.add_widget(Label(
            text="[b]ВХОД В СИСТЕМУ MAXBOT[/b]",
            markup=True, font_size='22sp', color=(0, 0.75, 1, 1)
        ))
        self.contact_input = TextInput(
            hint_text="Email или номер телефона", multiline=False,
            size_hint=(1, 0.15), font_size='16sp'
        )
        self.pass_input = TextInput(
            hint_text="Придумайте пароль", password=True, multiline=False,
            size_hint=(1, 0.15), font_size='16sp'
        )
        layout.add_widget(self.contact_input)
        layout.add_widget(self.pass_input)

        btn_reg = Button(
            text="ЗАРЕГИСТРИРОВАТЬСЯ", size_hint=(1, 0.16),
            background_color=(0, 0.65, 1, 1), bold=True
        )
        btn_reg.bind(on_press=self.go_next)
        layout.add_widget(btn_reg)

        socials = GridLayout(cols=2, spacing=10, size_hint=(1, 0.25))
        for name in ["Вход через VK", "Вход через Apple", "Вход через Facebook", "Быстрый старт (Гость)"]:
            b = Button(text=name, background_color=(0.2, 0.15, 0.4, 1), font_size='14sp')
            b.bind(on_press=self.go_next)
            socials.add_widget(b)
        layout.add_widget(socials)
        self.add_widget(layout)

    def go_next(self, instance):
        self.manager.current = 'profile'

class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', padding=30, spacing=15)
        layout.add_widget(Label(
            text="[b]НАСТРОЙКА ПИЛОТА[/b]",
            markup=True, font_size='22sp', color=(0, 0.75, 1, 1)
        ))
        self.name_input = TextInput(
            hint_text="Как тебя зовут?", multiline=False, size_hint=(1, 0.15)
        )
        layout.add_widget(self.name_input)
        layout.add_widget(Label(text="Укажи свой пол (чтобы MAXBOT правильно общался):", font_size='15sp'))

        gender_box = BoxLayout(spacing=15, size_hint=(1, 0.2))
        btn_m = Button(text="МУЖСКОЙ", background_color=(0, 0.5, 0.9, 1), bold=True)
        btn_f = Button(text="ЖЕНСКИЙ", background_color=(0.7, 0.2, 0.8, 1), bold=True)
        btn_m.bind(on_press=lambda x: self.finish_setup("мужской"))
        btn_f.bind(on_press=lambda x: self.finish_setup("женский"))
        gender_box.add_widget(btn_m)
        gender_box.add_widget(btn_f)
        layout.add_widget(gender_box)
        self.add_widget(layout)

    def finish_setup(self, gender):
        app = App.get_running_app()
        app.user_name = self.name_input.text.strip() or "Пилот"
        app.user_gender = gender
        self.manager.current = 'main'
        greeting = f"Привет, {app.user_name}! Системы MAXBOT запущены. Чем займёмся?"
        self.manager.get_screen('main').speech_label.text = greeting
        voice.speak(greeting)

class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.mode = "Обычный умный напарник"
        layout = BoxLayout(orientation='vertical', padding=15, spacing=10)

        self.reaction_label = Label(
            text="[ НАСТРОЕНИЕ: БОДРЫЙ ☕ ]",
            font_size='14sp', color=(0, 0.9, 1, 1), size_hint=(1, 0.08)
        )
        layout.add_widget(self.reaction_label)

        if os.path.exists("assets/robot.png"):
            layout.add_widget(Image(source="assets/robot.png", size_hint=(1, 0.42)))

        self.speech_label = Label(
            text="Привет! Я MAXBOT. Напиши или надиктуй вопрос!",
            font_size='16sp', halign='center', valign='middle',
            size_hint=(1, 0.2), color=(1, 1, 1, 1)
        )
        self.speech_label.bind(size=self.speech_label.setter('text_size'))
        layout.add_widget(self.speech_label)

        modes_box = GridLayout(cols=2, spacing=8, size_hint=(1, 0.14))
        btn_normal = Button(text="Режим: Умный друг", background_color=(0.2, 0.2, 0.5, 1))
        btn_zombie = Button(text="Режим: Зомби-игра", background_color=(0.45, 0.15, 0.55, 1))
        btn_normal.bind(on_press=lambda x: self.set_mode("Обычный умный напарник"))
        btn_zombie.bind(on_press=lambda x: self.set_mode("Зомби-выживание (текстовая игра)"))
        modes_box.add_widget(btn_normal)
        modes_box.add_widget(btn_zombie)
        layout.add_widget(modes_box)

        input_box = BoxLayout(spacing=8, size_hint=(1, 0.14))
        self.msg_input = TextInput(hint_text="Нажми микрофон на клавиатуре или пиши...", multiline=False)
        send_btn = Button(text="СКАЗАТЬ", size_hint=(0.35, 1), background_color=(0, 0.7, 1, 1), bold=True)
        send_btn.bind(on_press=self.send_message)
        input_box.add_widget(self.msg_input)
        input_box.add_widget(send_btn)
        layout.add_widget(input_box)
        self.add_widget(layout)

    def set_mode(self, new_mode):
        self.mode = new_mode
        msg = f"Переключаюсь в режим: {new_mode}!"
        self.speech_label.text = msg
        voice.speak(msg)

    def send_message(self, instance):
        user_text = self.msg_input.text.strip()
        if not user_text:
            return
        self.msg_input.text = ""
        self.speech_label.text = "MAXBOT пьёт виртуальный чай и думает..."
        self.reaction_label.text = "[ РЕАКЦИЯ: ПЬЁТ ЧАЙ ☕ ]"
        threading.Thread(target=self.ask_ai, args=(user_text,), daemon=True).start()

    def ask_ai(self, user_text):
        app = App.get_running_app()
        sys_prompt = (
            f"Ты — MAXBOT, самый умный, забавный и харизматичный робот-помощник. "
            f"Пользователя зовут {app.user_name}, пол: {app.user_gender} — обязательно используй правильные окончания глаголов! "
            f"Текущий режим: {self.mode}. "
            f"ПРАВИЛО БЕЗОПАСНОСТИ: Строго запрещены любые темы 18+, пошлость, насилие и грубость (рейтинг 0+). "
            f"Отвечай кратко, с лёгким юмором, чтобы текст круто звучал вслух."
        )
        data = json.dumps({
            "model": "google/gemma-3-27b-it:free",
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_text}
            ]
        }).encode("utf-8")

        api_url = "https://" + "openrouter.ai/api/v1/chat/completions"
        req = urllib.request.Request(
            api_url,
            data=data,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                reply = result["choices"][0]["message"]["content"]
        except Exception:
            reply = "Ой, у меня слегка заискрила антенна! Проверь интернет или ключ OpenRouter."

        Clock.schedule_once(lambda dt: self.show_reply(reply))

    def show_reply(self, reply):
        self.reaction_label.text = "[ РЕАКЦИЯ: УМНЫЙ И ДОВОЛЬНЫЙ 😄 ]"
        self.speech_label.text = reply
        voice.speak(reply)

class MaxbotApp(App):
    user_name = "Пилот"
    user_gender = "мужской"

    def build(self):
        sm = ScreenManager()
        sm.add_widget(SafetyScreen(name='safety'))
        sm.add_widget(AuthScreen(name='auth'))
        sm.add_widget(ProfileScreen(name='profile'))
        sm.add_widget(MainScreen(name='main'))
        return sm

if __name__ == "__main__":
    MaxbotApp().run()
