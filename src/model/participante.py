from abc import ABC, abstractmethod
from typing import Optional


class Participante(ABC):
    def __init__(self, id: int, nombre: str):
        self._id = id
        self._nombre = nombre

    @property
    def id(self) -> int:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @abstractmethod
    def obtener_info(self) -> str:
        pass

    def __str__(self) -> str:
        return self.nombre

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self._id}, nombre='{self._nombre}')"


class Equipo(Participante):
    def __init__(self, id: int, nombre: str, fuerza_ataque: int = 50, fuerza_defensa: int = 50):
        super().__init__(id, nombre)
        self._fuerza_ataque = self._validar_fuerza(fuerza_ataque)
        self._fuerza_defensa = self._validar_fuerza(fuerza_defensa)
        self._puntos = 0
        self._partidos_jugados = 0
        self._partidos_ganados = 0
        self._partidos_empatados = 0
        self._partidos_perdidos = 0
        self._goles_favor = 0
        self._goles_contra = 0

    @staticmethod
    def _validar_fuerza(valor: int) -> int:
        if not isinstance(valor, int):
            raise TypeError("La fuerza debe ser un entero")
        if valor < 1 or valor > 100:
            raise ValueError("La fuerza debe estar entre 1 y 100")
        return valor

    @property
    def fuerza_ataque(self) -> int:
        return self._fuerza_ataque

    @property
    def fuerza_defensa(self) -> int:
        return self._fuerza_defensa

    @property
    def puntos(self) -> int:
        return self._puntos

    @property
    def partidos_jugados(self) -> int:
        return self._partidos_jugados

    @property
    def partidos_ganados(self) -> int:
        return self._partidos_ganados

    @property
    def partidos_empatados(self) -> int:
        return self._partidos_empatados

    @property
    def partidos_perdidos(self) -> int:
        return self._partidos_perdidos

    @property
    def goles_favor(self) -> int:
        return self._goles_favor

    @property
    def goles_contra(self) -> int:
        return self._goles_contra

    @property
    def diferencia_goles(self) -> int:
        return self._goles_favor - self._goles_contra

    def actualizar_stats(self, goles_favor: int, goles_contra: int) -> None:
        if goles_favor < 0 or goles_contra < 0:
            raise ValueError("Los goles no pueden ser negativos")
        self._partidos_jugados += 1
        self._goles_favor += goles_favor
        self._goles_contra += goles_contra
        if goles_favor > goles_contra:
            self._partidos_ganados += 1
            self._puntos += 3
        elif goles_favor == goles_contra:
            self._partidos_empatados += 1
            self._puntos += 1
        else:
            self._partidos_perdidos += 1

    def resetear_stats(self) -> None:
        self._puntos = 0
        self._partidos_jugados = 0
        self._partidos_ganados = 0
        self._partidos_empatados = 0
        self._partidos_perdidos = 0
        self._goles_favor = 0
        self._goles_contra = 0

    def obtener_info(self) -> str:
        return (f"{self.nombre} | "
                f"Ataque: {self._fuerza_ataque} | "
                f"Defensa: {self._fuerza_defensa} | "
                f"Pts: {self._puntos} | "
                f"PJ: {self._partidos_jugados}")

    def obtener_stats_completas(self) -> dict:
        return {
            'id': self._id,
            'nombre': self._nombre,
            'puntos': self._puntos,
            'pj': self._partidos_jugados,
            'pg': self._partidos_ganados,
            'pe': self._partidos_empatados,
            'pp': self._partidos_perdidos,
            'gf': self._goles_favor,
            'gc': self._goles_contra,
            'dif': self.diferencia_goles,
            'ataque': self._fuerza_ataque,
            'defensa': self._fuerza_defensa
        }
