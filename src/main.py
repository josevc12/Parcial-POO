import flet as ft
from controller.tournament_controller import TournamentController
from view.app_view import TournamentApp


def main(page: ft.Page):
    page.title = "SmartTournament Manager"
    page.window_width = 1400
    page.window_height = 900
    page.window_min_width = 1000
    page.window_min_height = 700
    page.window_maximized = True
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    
    page.theme = ft.Theme(
        color_scheme_seed="amber",
    )
    
    controller = TournamentController()
    
    app = TournamentApp(controller, page)
    
    page.add(app.contenedor_principal)
    
    page.update()


if __name__ == "__main__":
    ft.app(target=main)
