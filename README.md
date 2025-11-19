# SmartTournament

Sistema de gestión de torneos deportivos con simulación probabilística.

## Arquitectura
- **Patrón**: MVC (Modelo-Vista-Controlador)
- **Lenguaje**: Python 3.10+
- **UI**: Flet
- **Datos**: Pandas

## 1. Descripción general
- Aplicación de escritorio construida con Flet que implementa una interfaz moderna para gestionar torneos de liga y utilizar simulación probabilística de resultados.
- Automatiza la generación de fixtures Round Robin, evita cálculos manuales de puntos/diferencias y administra todo el ciclo del campeonato (registro, simulación, tabla final).
- Dirigido a estudiantes de ingeniería de software, organizadores de torneos amateur y docentes que requieren un caso de estudio completo de MVC + POO.

## 2. Objetivos del proyecto
### Objetivo general
- Implementar una solución de gestión deportiva que aplique arquitectura MVC, principios sólidos de POO y librerías externas (Flet, pandas) para ofrecer simulación probabilística y administración integral de ligas.

## 3. Funcionalidades principales
- [x] Registro de equipos con atributos personalizados de fuerza de ataque y defensa (manuales o aleatorios controlados).
- [x] Generación automática del fixture Round Robin (doble vuelta, manejando números pares/impares de equipos).
- [x] Simulación de jornadas completas, cálculo de resultados, estadísticas y tabla de posiciones con apoyo de pandas.

## 4. Arquitectura del software (MVC + POO)
### 4.1 Diseño MVC
**Modelo (Model)**
- Clases ubicadas en `model/`: `Participante`, `Equipo`, `Partido`, `Torneo` y `TorneoLiga`.
- Representan entidades deportivas: participantes genéricos, equipos con atributos, partidos con resultados probabilísticos y torneos que orquestan fixtures.
- Gestionan reglas de negocio como validación de fuerzas (1-100), cálculo de puntos (3/1/0), diferencia de goles, simular marcadores usando Poisson y seguimiento de jornadas.

**Vista (View)**
- Basada en Flet (`view/app_view.py`), utiliza componentes como `Tabs`, `DataTable`, `ProgressBar`, `SnackBar`, sliders y formularios responsivos.
- Renderiza la configuración de equipos, fixture con tarjetas de partidos y tabla de posiciones en tiempo real.
- No ejecuta lógica de negocio: se limita a capturar eventos, actualizar widgets y delegar acciones al controlador.

**Controlador (Controller)**
- `controller/tournament_controller.py` sincroniza la vista con el modelo.
- Flujo ejemplo: el usuario presiona "Simular Jornada" → el controlador recibe el evento (`simular_jornada_especifica`) → invoca `TorneoLiga.simular_jornada()` → obtiene nuevos datos con pandas → notifica a la vista para refrescar el fixture y la DataTable.

### 4.2 Aplicación de los pilares de POO
**Encapsulamiento**
- `Equipo` mantiene atributos privados (`_fuerza_ataque`, `_puntos`, `_goles_favor`, etc.) expuestos solo mediante `@property`, asegurando control de lectura y mutaciones a través de métodos como `actualizar_stats`.

**Abstracción**
- `Participante` y `Torneo` son clases abstractas (`ABC`) que definen métodos obligatorios (`obtener_info`, `generar_fixture`, `obtener_total_jornadas`), obligando a las subclases a cumplir contratos claros.

**Herencia**
- `Equipo` hereda de `Participante` y especializa la entidad con estadísticas deportivas; `TorneoLiga` hereda de `Torneo` para implementar la liga Round Robin y el manejo de jornadas.

**Polimorfismo**
- `Torneo.generar_fixture()` se declara abstracto y `TorneoLiga` provee la implementación concreta que crea ida/vuelta, maneja equipos fantasmas y precalcula diccionarios por jornada.

## 5. Librerías de Python utilizadas
- **flet**: framework UI para levantar la app de escritorio, gestionar tabs, formularios y notificaciones.
- **pandas**: construcción y ordenamiento de la tabla de posiciones, cálculos de estadísticas globales (goles, promedios, ranking) y exportaciones.
- **random**: soporte a la simulación (selección de fuerzas aleatorias en modo "Modo Aleatorio" y generación de goles en el modelo probabilístico).

## 6. Instalación y ejecución
```bash
git clone https://github.com/usuario/smart-tournament.git
cd smart-tournament
pip install -r requirements.txt
python -m src.main
