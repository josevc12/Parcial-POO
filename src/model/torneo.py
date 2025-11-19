from abc import ABC, abstractmethod
from typing import List, Optional
import pandas as pd
from .participante import Equipo
from .partido import Partido


class Torneo(ABC):
    def __init__(self, nombre: str, equipos: List[Equipo]):
        if not equipos or len(equipos) < 2:
            raise ValueError("Un torneo debe tener al menos 2 equipos")
        self._nombre = nombre
        self._equipos = equipos
        self._partidos: List[Partido] = []
        self._jornada_actual = 0

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def equipos(self) -> List[Equipo]:
        return self._equipos.copy()

    @property
    def partidos(self) -> List[Partido]:
        return self._partidos.copy()

    @property
    def jornada_actual(self) -> int:
        return self._jornada_actual

    @abstractmethod
    def generar_fixture(self) -> None:
        pass

    @abstractmethod
    def obtener_total_jornadas(self) -> int:
        pass

    def resetear_torneo(self) -> None:
        self._partidos.clear()
        self._jornada_actual = 0
        for equipo in self._equipos:
            equipo.resetear_stats()

    def __str__(self) -> str:
        return f"{self._nombre} ({len(self._equipos)} equipos)"

    def __repr__(self) -> str:
        return f"Torneo(nombre='{self._nombre}', equipos={len(self._equipos)})"


class TorneoLiga(Torneo):
    def __init__(self, nombre: str, equipos: List[Equipo], doble_vuelta: bool = True):
        super().__init__(nombre, equipos)
        self._doble_vuelta = doble_vuelta
        self._partidos_por_jornada: dict = {}

    def generar_fixture(self) -> None:
        equipos_fixture = self._equipos.copy()
        if len(equipos_fixture) % 2 != 0:
            equipos_fixture.append(None)
        n = len(equipos_fixture)
        jornada = 1
        for ronda in range(n - 1):
            partidos_jornada = []
            for i in range(n // 2):
                equipo_local = equipos_fixture[i]
                equipo_visitante = equipos_fixture[n - 1 - i]
                if equipo_local is not None and equipo_visitante is not None:
                    partido = Partido(equipo_local, equipo_visitante, jornada)
                    self._partidos.append(partido)
                    partidos_jornada.append(partido)
            self._partidos_por_jornada[jornada] = partidos_jornada
            jornada += 1
            equipos_fixture = [equipos_fixture[0]] + [equipos_fixture[-1]] + equipos_fixture[1:-1]
        # Segunda vuelta: espejo directo de cada jornada (evita errores de agrupación en impares)
        if self._doble_vuelta:
            jornadas_primera_vuelta = jornada - 1  # número de jornadas generadas en la ida
            for j in range(1, jornadas_primera_vuelta + 1):
                partidos_ida = self._partidos_por_jornada.get(j, [])
                jornada_vuelta = j + jornadas_primera_vuelta
                self._partidos_por_jornada[jornada_vuelta] = []
                for partido_original in partidos_ida:
                    partido_vuelta = Partido(
                        partido_original.equipo_visitante,
                        partido_original.equipo_local,
                        jornada_vuelta
                    )
                    self._partidos.append(partido_vuelta)
                    self._partidos_por_jornada[jornada_vuelta].append(partido_vuelta)

    def obtener_total_jornadas(self) -> int:
        n = len(self._equipos)
        if n % 2 != 0:
            n += 1
        jornadas = n - 1
        if self._doble_vuelta:
            jornadas *= 2
        return jornadas

    def obtener_partidos_jornada(self, numero_jornada: int) -> List[Partido]:
        # Acceso O(1) directo usando diccionario precalculado
        return self._partidos_por_jornada.get(numero_jornada, [])

    def simular_jornada(self, numero_jornada: int) -> bool:
        if numero_jornada < 1 or numero_jornada > self.obtener_total_jornadas():
            raise ValueError(f"Jornada {numero_jornada} fuera de rango")
        partidos_jornada = self.obtener_partidos_jornada(numero_jornada)
        if all(p.esta_simulado for p in partidos_jornada):
            return False
        for partido in partidos_jornada:
            if not partido.esta_simulado:
                partido.simular_resultado()
        if numero_jornada == self._jornada_actual + 1:
            self._jornada_actual = numero_jornada
        return True

    def simular_todas_jornadas(self) -> None:
        total_jornadas = self.obtener_total_jornadas()
        for jornada in range(1, total_jornadas + 1):
            self.simular_jornada(jornada)

    def obtener_tabla_posiciones(self) -> pd.DataFrame:
        datos = [equipo.obtener_stats_completas() for equipo in self._equipos]
        df = pd.DataFrame(datos)
        df = df.sort_values(by=['puntos', 'dif', 'gf', 'nombre'], ascending=[False, False, False, True]).reset_index(drop=True)
        df.insert(0, 'pos', range(1, len(df) + 1))
        return df

    def obtener_estadisticas_torneo(self) -> dict:
        df_tabla = self.obtener_tabla_posiciones()
        partidos_simulados = sum(1 for p in self._partidos if p.esta_simulado)
        total_partidos = len(self._partidos)
        total_goles = df_tabla['gf'].sum()
        return {
            'total_jornadas': self.obtener_total_jornadas(),
            'jornada_actual': self._jornada_actual,
            'partidos_jugados': partidos_simulados,
            'total_partidos': total_partidos,
            'progreso': f"{partidos_simulados}/{total_partidos}",
            'total_goles': int(total_goles),
            'promedio_goles': round(total_goles / partidos_simulados, 2) if partidos_simulados > 0 else 0,
            'lider': df_tabla.iloc[0]['nombre'] if len(df_tabla) > 0 else None,
            'puntos_lider': int(df_tabla.iloc[0]['puntos']) if len(df_tabla) > 0 else 0
        }

    def __str__(self) -> str:
        tipo = "doble vuelta" if self._doble_vuelta else "vuelta simple"
        return f"Liga {self._nombre} ({tipo}) - {len(self._equipos)} equipos"
