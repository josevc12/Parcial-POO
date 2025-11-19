import random
from typing import Tuple, Optional
from .participante import Equipo


class Partido:
    def __init__(self, equipo_local: Equipo, equipo_visitante: Equipo, jornada: int):
        if not isinstance(equipo_local, Equipo) or not isinstance(equipo_visitante, Equipo):
            raise TypeError("Los participantes deben ser instancias de Equipo")
        if equipo_local.id == equipo_visitante.id:
            raise ValueError("Un equipo no puede jugar contra sí mismo")
        self._equipo_local = equipo_local
        self._equipo_visitante = equipo_visitante
        self._jornada = jornada
        self._goles_local: Optional[int] = None
        self._goles_visitante: Optional[int] = None
        self._simulado = False

    @property
    def equipo_local(self) -> Equipo:
        return self._equipo_local

    @property
    def equipo_visitante(self) -> Equipo:
        return self._equipo_visitante

    @property
    def jornada(self) -> int:
        return self._jornada

    @property
    def goles_local(self) -> Optional[int]:
        return self._goles_local

    @property
    def goles_visitante(self) -> Optional[int]:
        return self._goles_visitante

    @property
    def esta_simulado(self) -> bool:
        return self._simulado

    def simular_resultado(self) -> Tuple[int, int]:
        if self._simulado:
            raise RuntimeError("Este partido ya fue simulado")
        VENTAJA_LOCAL = 1.15
        capacidad_local = (self._equipo_local.fuerza_ataque * VENTAJA_LOCAL / (1 + self._equipo_visitante.fuerza_defensa / 100))
        capacidad_visitante = (self._equipo_visitante.fuerza_ataque / (1 + self._equipo_local.fuerza_defensa / 100))
        self._goles_local = self._generar_goles(capacidad_local)
        self._goles_visitante = self._generar_goles(capacidad_visitante)
        self._equipo_local.actualizar_stats(self._goles_local, self._goles_visitante)
        self._equipo_visitante.actualizar_stats(self._goles_visitante, self._goles_local)
        self._simulado = True
        return (self._goles_local, self._goles_visitante)

    @staticmethod
    def _generar_goles(capacidad_ofensiva: float) -> int:
        lambda_goles = min(capacidad_ofensiva / 30, 5)
        goles = 0
        probabilidad = random.random()
        acumulado = 0.0
        factor_base = 2.71828 ** (-lambda_goles)
        factorial = 1
        for k in range(10):
            if k > 0:
                factorial *= k
            prob_k = (lambda_goles ** k * factor_base) / factorial
            acumulado += prob_k
            if probabilidad <= acumulado:
                goles = k
                break
        return goles

    def obtener_resultado_texto(self) -> str:
        if not self._simulado:
            return f"{self._equipo_local.nombre} vs {self._equipo_visitante.nombre} - Pendiente"
        return f"{self._equipo_local.nombre} {self._goles_local} - {self._goles_visitante} {self._equipo_visitante.nombre}"

    def obtener_datos_partido(self) -> dict:
        return {
            'jornada': self._jornada,
            'local': self._equipo_local.nombre,
            'visitante': self._equipo_visitante.nombre,
            'goles_local': self._goles_local if self._simulado else '-',
            'goles_visitante': self._goles_visitante if self._simulado else '-',
            'estado': 'Finalizado' if self._simulado else 'Pendiente'
        }

    def __str__(self) -> str:
        return self.obtener_resultado_texto()

    def __repr__(self) -> str:
        return (f"Partido(jornada={self._jornada}, local={self._equipo_local.nombre}, "
                f"visitante={self._equipo_visitante.nombre}, simulado={self._simulado})")
