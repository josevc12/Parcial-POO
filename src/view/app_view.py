import flet as ft
import random  
from typing import Optional
from controller.tournament_controller import TournamentController


class TournamentApp:
    def __init__(self, controller: TournamentController, page: ft.Page):
        self.controller = controller
        self.page = page
        
        self.controller.registrar_callback_actualizacion(self.actualizar_vista)
        
        self.lista_equipos: Optional[ft.Column] = None
        self.tabla_posiciones: Optional[ft.DataTable] = None
        self.fixture_container: Optional[ft.Column] = None
        self.info_torneo: Optional[ft.Text] = None
        self.dropdown_jornadas: Optional[ft.Dropdown] = None
        self.boton_simular: Optional[ft.ElevatedButton] = None
        self.boton_iniciar_torneo: Optional[ft.ElevatedButton] = None
        self.texto_contador_equipos: Optional[ft.Text] = None
        self.boton_ver_tabla: Optional[ft.ElevatedButton] = None
        self.texto_info_jornadas: Optional[ft.Text] = None
        self.progreso_jornadas: Optional[ft.ProgressBar] = None
        self.texto_resumen_torneo: Optional[ft.Text] = None
        
        self.campo_nombre: Optional[ft.TextField] = None
        self.slider_ataque: Optional[ft.Slider] = None
        self.slider_defensa: Optional[ft.Slider] = None
        self.texto_valor_ataque: Optional[ft.Text] = None
        self.texto_valor_defensa: Optional[ft.Text] = None
        self.checkbox_modo_aleatorio: Optional[ft.Checkbox] = None
        
        self.contenedor_principal = self.build()
    
    def build(self):
        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[
                ft.Tab(
                    text="⚙️ Configuración",
                    icon="settings",
                    content=self._crear_pestaña_configuracion()
                ),
                ft.Tab(
                    text="📅 Fixture",
                    icon="calendar_month",
                    content=self._crear_pestaña_fixture()
                ),
                ft.Tab(
                    text="🏆 Posiciones",
                    icon="emoji_events",
                    content=self._crear_pestaña_posiciones()
                ),
            ],
            expand=1,
        )
        
        return ft.Container(
            content=ft.Column(
                [
                    self._crear_encabezado(),
                    
                    self.tabs,
                ],
                spacing=20,
                expand=True,
            ),
            padding=20,
            expand=True,
        )
    
    def _crear_encabezado(self) -> ft.Container:
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon("sports_soccer", size=50, color="amber500"),
                    ft.Column(
                        [
                            ft.Text(
                                "SmartTournament Manager",
                                size=36,
                                weight=ft.FontWeight.BOLD,
                                color="amber500",
                            ),
                            ft.Text(
                                "Sistema de gestión de torneos con simulación probabilística",
                                size=14,
                                color="grey400",
                                italic=True,
                            ),
                        ],
                        spacing=0,
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            bgcolor="surfacevariant",
            border_radius=15,
            padding=20,
        )
    

    def _crear_pestaña_configuracion(self) -> ft.Container:
        """Crea la pestaña de configuración de equipos"""
        
        self.campo_nombre = ft.TextField(
            label="Nombre del Equipo",
            hint_text="Ej: Real Madrid",
            prefix_icon="sports",
            border_color="amber700",
            focused_border_color="amber500",
            max_length=30,
            on_submit=self._on_agregar_equipo_click, 
            expand=True,
        )
        
        self.checkbox_modo_aleatorio = ft.Checkbox(
            label="Modo Aleatorio",
            value=False,
            on_change=self._on_modo_aleatorio_change,
        )
        
        self.texto_valor_ataque = ft.Text("50", size=20, weight=ft.FontWeight.BOLD)
        self.slider_ataque = ft.Slider(
            min=1,
            max=100,
            value=50,
            divisions=99,
            label="{value}",
            active_color="red400",
            on_change=self._on_slider_ataque_change,
        )
        
        self.texto_valor_defensa = ft.Text("50", size=20, weight=ft.FontWeight.BOLD)
        self.slider_defensa = ft.Slider(
            min=1,
            max=100,
            value=50,
            divisions=99,
            label="{value}",
            active_color="blue400",
            on_change=self._on_slider_defensa_change,
        )
        
        # Formulario de agregar equipo
        formulario = ft.Container(
            content=ft.Column(
                [
                    ft.Text("➕ Agregar Nuevo Equipo", size=20, weight=ft.FontWeight.BOLD),
                    ft.Row(
                        [
                            self.campo_nombre,
                            ft.ElevatedButton(
                                "Agregar Equipo",
                                icon="add_circle",
                                on_click=self._on_agregar_equipo_click,
                                bgcolor="amber700",
                                color="black",
                                height=50,
                                width=180,
                            ),
                        ],
                        spacing=15,
                        vertical_alignment=ft.CrossAxisAlignment.END,
                    ),
                    ft.Text(
                        "Consejo: también puedes presionar Enter para agregar",
                        size=12,
                        color="grey400",
                    ),
                    
                    ft.Divider(height=10, color="transparent"),
                    self.checkbox_modo_aleatorio,
                    ft.Divider(height=10, color="transparent"),
                    
                    ft.Row(
                        [
                            ft.Icon("sports_handball", color="red400"),
                            ft.Text("Fuerza de Ataque:", size=16),
                            self.texto_valor_ataque,
                        ],
                        alignment=ft.MainAxisAlignment.START,
                    ),
                    self.slider_ataque,
                    
                    ft.Divider(height=10, color="transparent"),
                    
                    ft.Row(
                        [
                            ft.Icon("shield", color="blue400"),
                            ft.Text("Fuerza de Defensa:", size=16),
                            self.texto_valor_defensa,
                        ],
                        alignment=ft.MainAxisAlignment.START,
                    ),
                    self.slider_defensa,
                    
                    ft.Divider(height=15, color="transparent"),
                ],
                spacing=8,
                scroll=ft.ScrollMode.ADAPTIVE,
            ),
            bgcolor="surfacevariant",
            border_radius=15,
            padding=25,
            expand=True,
        )
        
        self.lista_equipos = ft.Column(spacing=10)
        
        self.texto_contador_equipos = ft.Text(
            "Equipos: 0 / 20 (mínimo: 2)",
            size=14,
            weight=ft.FontWeight.BOLD,
            color="grey400",
        )
        
        lista_container = ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Text("📋 Equipos Registrados", size=20, weight=ft.FontWeight.BOLD),
                            self.texto_contador_equipos,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Container(
                        content=ft.Column(
                            [self.lista_equipos],
                            scroll=ft.ScrollMode.ADAPTIVE,
                        ),
                        expand=True,
                    ),
                ],
                spacing=15,
            ),
            bgcolor="surfacevariant",
            border_radius=15,
            padding=25,
            expand=True,
        )
        
        self.boton_iniciar_torneo = ft.ElevatedButton(
            "🚀 Iniciar Torneo",
            icon="play_arrow",
            on_click=self._on_iniciar_torneo_click,
            bgcolor="green700",
            color="white",
            width=250,
            height=60,
            disabled=True,
        )
        
        self.texto_info_jornadas = ft.Text(
            "",
            size=13,
            color="grey400",
            italic=True,
            text_align=ft.TextAlign.CENTER,
        )
        
        boton_reiniciar_todo = ft.ElevatedButton(
            "🔄 Reiniciar Todo",
            icon="delete_sweep",
            on_click=self._on_reiniciar_todo_click,
            bgcolor="red700",
            color="white",
            width=250,
            height=50,
        )
        
        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Container(content=formulario, expand=1),
                                ft.Container(content=lista_container, expand=1),
                            ],
                            spacing=20,
                        ),
                        expand=True,
                    ),
                    ft.Divider(height=5, color="transparent"),
                    ft.Container(
                        content=ft.Row(
                            [
                                self.boton_iniciar_torneo,
                                boton_reiniciar_todo,
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=15,
                        ),
                        padding=5,
                    ),
                    ft.Container(
                        content=self.texto_info_jornadas,
                        padding=ft.padding.only(top=5, bottom=5),
                    ),
                ],
                spacing=5,
                expand=True,
            ),
            padding=15,
            expand=True,
        )
    
    def _actualizar_lista_equipos(self):
        """Actualiza la lista visual de equipos registrados"""
        equipos = self.controller.obtener_equipos()
        cantidad = len(equipos)
        
        if cantidad >= 20:
            self.texto_contador_equipos.value = f"Equipos: {cantidad} / 20 (MÁXIMO ALCANZADO)"
            self.texto_contador_equipos.color = "red400"
        elif cantidad >= 2:
            self.texto_contador_equipos.value = f"Equipos: {cantidad} / 20"
            self.texto_contador_equipos.color = "green400"
        else:
            self.texto_contador_equipos.value = f"Equipos: {cantidad} / 20 (mínimo: 2)"
            self.texto_contador_equipos.color = "orange400"
        
        self.lista_equipos.controls.clear()
        
        if not equipos:
            self.lista_equipos.controls.append(
                ft.Text(
                    "No hay equipos registrados",
                    color="grey500",
                    italic=True,
                )
            )
            self.boton_iniciar_torneo.disabled = True
        else:
            for equipo in equipos:
                self.lista_equipos.controls.append(
                    self._crear_tarjeta_equipo(
                        equipo['nombre'],
                        equipo['ataque'],
                        equipo['defensa']
                    )
                )
            
            self.boton_iniciar_torneo.disabled = cantidad < 2
        
        if cantidad >= 2:
            equipos_calculo = cantidad if cantidad % 2 == 0 else cantidad + 1
            jornadas_una_vuelta = equipos_calculo - 1
            jornadas_doble_vuelta = jornadas_una_vuelta * 2
            partidos_por_jornada = equipos_calculo // 2
            total_partidos = partidos_por_jornada * jornadas_doble_vuelta
            
            self.texto_info_jornadas.value = (
                f"⚽ Con {cantidad} equipos se jugarán {jornadas_doble_vuelta} jornadas "
                f"({jornadas_una_vuelta} ida + {jornadas_una_vuelta} vuelta) | "
                f"{partidos_por_jornada} partidos por jornada | {total_partidos} partidos totales"
            )
            self.texto_info_jornadas.color = "amber400"
        else:
            self.texto_info_jornadas.value = ""
        
        self.page.update()
    
    def _crear_tarjeta_equipo(self, nombre: str, ataque: int, defensa: int) -> ft.Card:
        """Crea una tarjeta visual para un equipo"""
        return ft.Card(
            content=ft.Container(
                content=ft.Row(
                    [
                        ft.Icon("sports_soccer", size=30, color="amber400"),
                        ft.Column(
                            [
                                ft.Text(nombre, size=16, weight=ft.FontWeight.BOLD),
                                ft.Row(
                                    [
                                        ft.Icon("sports_handball", size=14, color="red400"),
                                        ft.Text(f"ATQ: {ataque}", size=12),
                                        ft.Icon("shield", size=14, color="blue400"),
                                        ft.Text(f"DEF: {defensa}", size=12),
                                    ],
                                    spacing=5,
                                ),
                            ],
                            spacing=5,
                            expand=True,
                        ),
                        ft.IconButton(
                            icon="delete",
                            icon_color="red400",
                            tooltip="Eliminar equipo",
                            on_click=lambda e, n=nombre: self._on_eliminar_equipo_click(n),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=15,
            ),
            elevation=2,
        )
    
    
    def _crear_pestaña_fixture(self) -> ft.Container:
        """Crea la pestaña del fixture/calendario"""
        
        self.dropdown_jornadas = ft.Dropdown(
            label="Seleccionar Jornada",
            hint_text="Elige una jornada",
            width=220,
            border_color="amber700",
            on_change=self._on_jornada_change,
        )
        
        self.boton_simular = ft.ElevatedButton(
            "▶️ Simular Jornada",
            icon="play_circle",
            on_click=self._on_simular_jornada_click,
            bgcolor="orange700",
            color="white",
            height=45,
            disabled=True,
        )
        
        boton_simular_todo = ft.ElevatedButton(
            "⏩ Simular Todo",
            icon="fast_forward",
            on_click=self._on_simular_todo_click,
            bgcolor="deeporange700",
            color="white",
            height=45,
        )
        
        boton_resetear = ft.ElevatedButton(
            "🔄 Resetear Torneo",
            icon="restart_alt",
            on_click=self._on_resetear_torneo_click,
            bgcolor="purple700",
            color="white",
            height=45,
        )
        
        self.boton_ver_tabla = ft.ElevatedButton(
            "🏆 Ver Tabla de Posiciones",
            icon="emoji_events",
            on_click=self._on_ver_tabla_click,
            bgcolor="amber700",
            color="black",
            height=45,
            visible=False,  
        )
        
        self.info_torneo = ft.Text(
            "No hay torneo activo",
            size=16,
            color="grey400",
            italic=True,
        )

        self.progreso_jornadas = ft.ProgressBar(width=400, value=0)
        self.texto_resumen_torneo = ft.Text("", size=12, color="grey400")

        
        self.fixture_container = ft.Column(
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )
        
        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Column(
                            [
                                self.info_torneo,
                                ft.Row(
                                    [
                                        self.dropdown_jornadas,
                                        self.boton_simular,
                                        boton_simular_todo,
                                        boton_resetear,
                                    ],
                                    spacing=10,
                                    wrap=True,
                                    alignment=ft.MainAxisAlignment.START,
                                ),
                                ft.Row([
                                    self.progreso_jornadas,
                                    ft.Text("Progreso Jornadas", size=12, color="grey400"),
                                ], spacing=10),
                                self.texto_resumen_torneo,
                                ft.Container(
                                    content=self.boton_ver_tabla,
                                    alignment=ft.alignment.center,
                                ),
                            ],
                            spacing=10,
                        ),
                        bgcolor="surfacevariant",
                        border_radius=15,
                        padding=20,
                    ),
                    
                    ft.Container(
                        content=ft.Column(
                            [self.fixture_container],
                            scroll=ft.ScrollMode.AUTO,
                            expand=True,
                        ),
                        bgcolor="surfacevariant",
                        border_radius=15,
                        padding=20,
                        expand=True,
                    ),
                ],
                spacing=15,
                expand=True,
            ),
            padding=15,
            expand=True,
        )
    
    def _actualizar_fixture(self):
        """Actualiza la visualización del fixture"""
        if not self.controller.existe_torneo():
            self.fixture_container.controls.clear()
            self.fixture_container.controls.append(
                ft.Text(
                    "No hay torneo activo. Ve a Configuración para crear uno.",
                    size=16,
                    color="grey500",
                    italic=True,
                )
            )
            self.dropdown_jornadas.options = []
            self.dropdown_jornadas.disabled = True
            self.boton_simular.disabled = True
            self.boton_ver_tabla.visible = False
            self.progreso_jornadas.value = 0
            self.texto_resumen_torneo.value = ""
            self.page.update()
            return
        
        jornadas = self.controller.obtener_jornadas_disponibles()
        self.dropdown_jornadas.options = [
            ft.dropdown.Option(str(j), f"Jornada {j}") for j in jornadas
        ]
        self.dropdown_jornadas.disabled = False
        
        jornada_actual = self.controller.obtener_jornada_actual()
        jornada_mostrar = min(jornada_actual + 1, len(jornadas))
        self.dropdown_jornadas.value = str(jornada_mostrar)
        
        info = self.controller.obtener_info_torneo()
        if info:
            self.info_torneo.value = (
                f"🏆 {info['nombre']} | "
                f"Jornada {info['jornada_actual']}/{info['total_jornadas']} | "
                f"⚽ {info['total_goles']} goles"
            )
            self.info_torneo.color = "amber400"
            self.info_torneo.italic = False

            total_j = info['total_jornadas']
            actual_j = info['jornada_actual']
            self.progreso_jornadas.value = (actual_j / total_j) if total_j > 0 else 0
            self.texto_resumen_torneo.value = (
                f"Líder: {info['lider']} ({info['puntos_lider']} pts) | Promedio goles: {info['promedio_goles']}"
                if info['lider'] else ""
            )

            
            if info['jornada_actual'] >= info['total_jornadas']:
                self.boton_ver_tabla.visible = True
            else:
                self.boton_ver_tabla.visible = False
        
        self._mostrar_partidos_jornada(jornada_mostrar)
        
        self.page.update()
    
    def _mostrar_partidos_jornada(self, numero_jornada: int):
        """Muestra los partidos de una jornada específica"""
        partidos = self.controller.obtener_partidos_por_jornada(numero_jornada)
        self.fixture_container.controls.clear()
        
        if not partidos:
            self.fixture_container.controls.append(
                ft.Text("No hay partidos en esta jornada", color="grey500")
            )
            self.boton_simular.disabled = True
        else:
            self.fixture_container.controls.append(
                ft.Text(
                    f"📅 Jornada {numero_jornada}",
                    size=22,
                    weight=ft.FontWeight.BOLD,
                    color="amber400",
                )
            )
            
            todos_simulados = True
            for partido in partidos:
                self.fixture_container.controls.append(
                    self._crear_tarjeta_partido(partido)
                )
                if partido['estado'] == 'Pendiente':
                    todos_simulados = False
            
            # Habilitar botón solo si hay partidos pendientes
            self.boton_simular.disabled = todos_simulados
        
        self.page.update()
    
    def _crear_tarjeta_partido(self, partido: dict) -> ft.Card:
        """Crea una tarjeta visual para un partido"""
        es_finalizado = partido['estado'] == 'Finalizado'
        
        # Colores según estado
        bg_color = "green900" if es_finalizado else "bluegrey900"
        
        if es_finalizado:
            # Partido jugado
            contenido = ft.Row(
                [
                    ft.Container(
                        content=ft.Text(
                            partido['local'],
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            text_align=ft.TextAlign.RIGHT,
                        ),
                        expand=2,
                        alignment=ft.alignment.center_right,
                    ),
                    ft.Container(
                        content=ft.Text(
                            str(partido['goles_local']),
                            size=28,
                            weight=ft.FontWeight.BOLD,
                            color="amber400",
                        ),
                        width=40,
                        alignment=ft.alignment.center,
                    ),
                    ft.Text("-", size=20, color="grey500"),
                    ft.Container(
                        content=ft.Text(
                            str(partido['goles_visitante']),
                            size=28,
                            weight=ft.FontWeight.BOLD,
                            color="amber400",
                        ),
                        width=40,
                        alignment=ft.alignment.center,
                    ),
                    ft.Container(
                        content=ft.Text(
                            partido['visitante'],
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            text_align=ft.TextAlign.LEFT,
                        ),
                        expand=2,
                        alignment=ft.alignment.center_left,
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            )
        else:
            # Partido pendiente
            contenido = ft.Row(
                [
                    ft.Text(
                        partido['local'],
                        size=16,
                        weight=ft.FontWeight.BOLD,
                        expand=1,
                        text_align=ft.TextAlign.RIGHT,
                    ),
                    ft.Text("vs", size=14, color="grey500"),
                    ft.Text(
                        partido['visitante'],
                        size=16,
                        weight=ft.FontWeight.BOLD,
                        expand=1,
                        text_align=ft.TextAlign.LEFT,
                    ),
                    ft.Container(
                        content=ft.Text("⏳", size=20),
                        width=40,
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            )
        
        return ft.Card(
            content=ft.Container(
                content=contenido,
                padding=20,
                bgcolor=bg_color,
            ),
            elevation=3,
        )
    

    def _crear_pestaña_posiciones(self) -> ft.Container:
        """Crea la pestaña de tabla de posiciones"""
        
        self.tabla_posiciones = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Pos", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Equipo", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Pts", weight=ft.FontWeight.BOLD), numeric=True),
                ft.DataColumn(ft.Text("PJ", weight=ft.FontWeight.BOLD), numeric=True),
                ft.DataColumn(ft.Text("PG", weight=ft.FontWeight.BOLD), numeric=True),
                ft.DataColumn(ft.Text("PE", weight=ft.FontWeight.BOLD), numeric=True),
                ft.DataColumn(ft.Text("PP", weight=ft.FontWeight.BOLD), numeric=True),
                ft.DataColumn(ft.Text("GF", weight=ft.FontWeight.BOLD), numeric=True),
                ft.DataColumn(ft.Text("GC", weight=ft.FontWeight.BOLD), numeric=True),
                ft.DataColumn(ft.Text("DIF", weight=ft.FontWeight.BOLD), numeric=True),
            ],
            rows=[],
            border=ft.border.all(1, "grey800"),
            border_radius=10,
            vertical_lines=ft.border.BorderSide(1, "grey800"),
            horizontal_lines=ft.border.BorderSide(1, "grey800"),
            heading_row_color="amber900",
            heading_row_height=50,
            data_row_min_height=45,
        )
        
        return ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        "📊 Tabla de Posiciones",
                        size=24,
                        weight=ft.FontWeight.BOLD,
                        color="amber400",
                    ),
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Container(
                                    content=self.tabla_posiciones,
                                    padding=10,
                                ),
                            ],
                            scroll=ft.ScrollMode.AUTO,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        bgcolor="surfacevariant",
                        border_radius=15,
                        padding=20,
                        expand=True,
                    ),
                ],
                spacing=20,
                expand=True,
            ),
            padding=15,
            expand=True,
        )
    
    def _actualizar_tabla_posiciones(self):
        """Actualiza la tabla de posiciones con datos del controlador"""
        if not self.controller.existe_torneo():
            self.tabla_posiciones.rows = [
                ft.DataRow(
                    cells=[ft.DataCell(ft.Text("No hay torneo activo", colspan=10))]
                )
            ]
            self.page.update()
            return
        
        filas_datos = self.controller.obtener_tabla_posiciones_filas()
        self.tabla_posiciones.rows.clear()
        
        for idx, fila in enumerate(filas_datos):
            color = None
            if idx == 0:
                color = "amber900"  # Campeón
            elif idx == 1:
                color = "grey800"   # Subcampeón
            elif idx == 2:
                color = "brown800"  # Tercero
            
            self.tabla_posiciones.rows.append(
                ft.DataRow(
                    cells=[ft.DataCell(ft.Text(str(valor))) for valor in fila],
                    color=color,
                )
            )
        
        self.page.update()
    
    
    def _on_modo_aleatorio_change(self, e):
        """Maneja el cambio del checkbox de modo aleatorio"""
        modo_aleatorio = self.checkbox_modo_aleatorio.value
        
        self.slider_ataque.disabled = modo_aleatorio
        self.slider_defensa.disabled = modo_aleatorio
        
        if modo_aleatorio:
            self.slider_ataque.value = 50
            self.slider_defensa.value = 50
            self.texto_valor_ataque.value = "50"
            self.texto_valor_defensa.value = "50"
        
        self.page.update()
    
    def _on_slider_ataque_change(self, e):
        """Actualiza el texto del valor de ataque"""
        self.texto_valor_ataque.value = str(int(e.control.value))
        self.page.update()
    
    def _on_slider_defensa_change(self, e):
        """Actualiza el texto del valor de defensa"""
        self.texto_valor_defensa.value = str(int(e.control.value))
        self.page.update()
    
    def _on_agregar_equipo_click(self, e):
        """Maneja el click en agregar equipo - DELEGA al Controller"""
        nombre = self.campo_nombre.value
        
        if self.controller.obtener_cantidad_equipos() >= 20:
            self.campo_nombre.value = ""
            self.campo_nombre.focus()
            self._mostrar_snackbar("❌ Máximo 20 equipos permitidos", "red700")
            return

        nombre_formateado = nombre.strip().title() if nombre else ""
        valido, mensaje_error = self.controller.validar_nombre_equipo(nombre_formateado)
        if not valido:
            self.campo_nombre.value = ""
            self.campo_nombre.focus()
            self._mostrar_snackbar(f"❌ {mensaje_error}", "red700")
            return

        if self.checkbox_modo_aleatorio.value:
            ataque = random.randint(1, 100)
            defensa = random.randint(1, 100)
        else:
            ataque = int(self.slider_ataque.value)
            defensa = int(self.slider_defensa.value)
        
        exito = self.controller.agregar_equipo(nombre_formateado, ataque, defensa)
        
        if exito:
            self._mostrar_snackbar(f"✅ Equipo '{nombre_formateado}' agregado", "green700")
            self.campo_nombre.value = ""
            self.campo_nombre.focus() 
            
            self.slider_ataque.value = 50
            self.slider_defensa.value = 50
            self.texto_valor_ataque.value = "50"
            self.texto_valor_defensa.value = "50"
        else:
            self.campo_nombre.value = ""
            self.campo_nombre.focus()
            self._mostrar_snackbar(f"❌ Error al agregar el equipo", "red700")
        
    
    def _on_eliminar_equipo_click(self, nombre: str):
        exito = self.controller.eliminar_equipo(nombre)
        if exito:
            self._mostrar_snackbar(f"🗑️ Equipo '{nombre}' eliminado", "orange700")
    
    def _on_iniciar_torneo_click(self, e):
        cantidad = self.controller.obtener_cantidad_equipos()
        
        if cantidad < 2:
            self._mostrar_snackbar("❌ Se necesitan al menos 2 equipos", "red700")
            return
        
        exito = self.controller.crear_liga("Liga SmartTournament", doble_vuelta=True)
        
        if exito:
            self.tabs.selected_index = 1
            self.page.update()
            self._mostrar_snackbar("🎉 ¡Torneo iniciado! Ve la pestaña Fixture para simular partidos", "green700")
        else:
            self._mostrar_snackbar("❌ Error al crear el torneo", "red700")
    
    def _on_jornada_change(self, e):
        if e.control.value:
            self._mostrar_partidos_jornada(int(e.control.value))
    
    def _on_simular_jornada_click(self, e):
        if not self.dropdown_jornadas.value:
            self._mostrar_snackbar("❌ Selecciona una jornada", "red700")
            return
        
        jornada = int(self.dropdown_jornadas.value)
        exito = self.controller.simular_jornada_especifica(jornada)
        
        if exito:
            self._mostrar_snackbar(f"⚽ Jornada {jornada} simulada", "green700")
        else:
            self._mostrar_snackbar("ℹ️ Esta jornada ya fue simulada", "blue700")
    
    def _on_simular_todo_click(self, e):
        if not self.controller.existe_torneo():
            self._mostrar_snackbar("❌ No hay torneo activo", "red700")
            return
        
        exito = self.controller.simular_torneo_completo()
        
        if exito:
            self._mostrar_snackbar("🏁 ¡Torneo completado!", "green700")
            self.boton_ver_tabla.visible = True
            self.page.update()

            self.texto_resumen_torneo.value = ""
    
    def _on_ver_tabla_click(self, e):
        self.tabs.selected_index = 2
        self.page.update()
    
    def _on_resetear_torneo_click(self, e):
        if not self.controller.existe_torneo():
            self._mostrar_snackbar("❌ No hay torneo activo", "red700")
            return
        
        exito = self.controller.resetear_torneo()
        
        if exito:
            self._mostrar_snackbar("🔄 Torneo reseteado exitosamente", "blue700")
        else:
            self._mostrar_snackbar("❌ Error al resetear el torneo", "red700")
    
    def _on_reiniciar_todo_click(self, e):
        if self.controller.obtener_cantidad_equipos() == 0:
            self._mostrar_snackbar("ℹ️ No hay equipos para eliminar", "blue700")
            return
        
        self.controller.limpiar_equipos()
        self._mostrar_snackbar("🗑️ Todos los equipos y torneo eliminados", "orange700")
    
    
    def actualizar_vista(self):
        self._actualizar_lista_equipos()
        self._actualizar_fixture()
        self._actualizar_tabla_posiciones()
    
    def _mostrar_snackbar(self, mensaje: str, bgcolor):
        if self.page:
            snackbar = ft.SnackBar(
                content=ft.Text(mensaje, color="white"),
                bgcolor=bgcolor,
                duration=3000,
            )
            self.page.snack_bar = snackbar
            snackbar.open = True
            self.page.update()
