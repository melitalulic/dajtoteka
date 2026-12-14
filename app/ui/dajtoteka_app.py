from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import ScreenManager


from ui.screens.home_screen import HomeScreen

class DajtotekaApp(App):

    def build(self):
        self.title = "Dajtoteka"

        manager = ScreenManager()
        manager.add_widget(HomeScreen(name="home"))

        return manager