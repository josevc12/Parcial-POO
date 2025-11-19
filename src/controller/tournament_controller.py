from typing import List, Optional, Callable, Dict, Any
import pandas as pd
from model.participante import Equipo
from model.torneo import TorneoLiga
from model.partido import Partido


class TournamentController:
    def __init__(self):
        self._torneo_actual: Optional[TorneoLiga] = None
        self._equipos: List[Equipo] = []
        self._callback_actualizacion: Optional[Callable] = None
    
    
    def registrar_callback_actualizacion(self, callback: Callable) -> None:
        self._callback_actualizacion = callback
    
    def _notificar_cambios(self) -> None:
        if self._callback_actualizacion:
            self._callback_actualizacion()
    
    def agregar_equipo(self, nombre: str, fuerza_ataque: int = 50, 
                       fuerza_defensa: int = 50) -> bool:
        # Validar que no exista un equipo con el mismo nombre
        if any(equipo.nombre.lower() == nombre.lower() for equipo in self._equipos):
            return False
        
        try:
            nuevo_id = len(self._equipos) + 1
            equipo = Equipo(nuevo_id, nombre, fuerza_ataque, fuerza_defensa)
            self._equipos.append(equipo)
            self._notificar_cambios()
            return True
        except (ValueError, TypeError):
            return False
    
    def eliminar_equipo(self, nombre: str) -> bool:
        equipo_encontrado = None
        for equipo in self._equipos:
            if equipo.nombre.lower() == nombre.lower():
                equipo_encontrado = equipo
                break
        
        if equipo_encontrado:
            self._equipos.remove(equipo_encontrado)
            # Reajustar IDs
            for idx, equipo in enumerate(self._equipos, start=1):
                equipo._id = idx
            self._notificar_cambios()
            return True
        
        return False
    
    def obtener_equipos(self) -> List[Dict[str, Any]]:
        return [
            {
                'nombre': equipo.nombre,
                'ataque': equipo.fuerza_ataque,
                'defensa': equipo.fuerza_defensa
            }
            for equipo in self._equipos
        ]
    
    def limpiar_equipos(self) -> None:
        self._equipos.clear()
        self._torneo_actual = None
        self._notificar_cambios()
    
    def obtener_cantidad_equipos(self) -> int:
        return len(self._equipos)
    
    
    def crear_liga(self, nombre_liga: str, doble_vuelta: bool = True) -> bool:
        if len(self._equipos) < 2:
            return False
        
        try:
            self._torneo_actual = TorneoLiga(nombre_liga, self._equipos.copy(), doble_vuelta)
            self._torneo_actual.generar_fixture()
            self._notificar_cambios()
            return True
        except Exception:
            return False
    
    def existe_torneo(self) -> bool:
        return self._torneo_actual is not None
    
    def obtener_info_torneo(self) -> Optional[Dict[str, Any]]:
        if not self._torneo_actual:
            return None
        
        stats = self._torneo_actual.obtener_estadisticas_torneo()
        return {
            'nombre': self._torneo_actual.nombre,
            'total_equipos': len(self._torneo_actual.equipos),
            'total_jornadas': stats['total_jornadas'],
            'jornada_actual': stats['jornada_actual'],
            'progreso': stats['progreso'],
            'total_goles': stats['total_goles'],
            'promedio_goles': stats['promedio_goles'],
            'lider': stats['lider'],
            'puntos_lider': stats['puntos_lider']
        }
    
    def resetear_torneo(self) -> bool:
        if not self._torneo_actual:
            return False
        
        self._torneo_actual.resetear_torneo()
        self._torneo_actual.generar_fixture()
        self._notificar_cambios()
        return True
    
    
    def simular_jornada_actual(self) -> bool:
        if not self._torneo_actual:
            return False
        
        try:
            jornada_a_simular = self._torneo_actual.jornada_actual + 1
            total_jornadas = self._torneo_actual.obtener_total_jornadas()
            
            if jornada_a_simular > total_jornadas:
                return False
            
            resultado = self._torneo_actual.simular_jornada(jornada_a_simular)
            self._notificar_cambios()
            return resultado
        except Exception:
            return False
    
    def simular_jornada_especifica(self, numero_jornada: int) -> bool:
        if not self._torneo_actual:
            return False
        
        try:
            resultado = self._torneo_actual.simular_jornada(numero_jornada)
            self._notificar_cambios()
            return resultado
        except Exception:
            return False
    
    def simular_torneo_completo(self) -> bool:
        if not self._torneo_actual:
            return False
        
        try:
            self._torneo_actual.simular_todas_jornadas()
            self._notificar_cambios()
            return True
        except Exception:
            return False
    
    
    def obtener_tabla_posiciones_filas(self) -> List[List[str]]:
        if not self._torneo_actual:
            return []
        
        df = self._torneo_actual.obtener_tabla_posiciones()
        
        filas = []
        for _, row in df.iterrows():
            fila = [
                str(row['pos']),
                row['nombre'],
                str(row['puntos']),
                str(row['pj']),
                str(row['pg']),
                str(row['pe']),
                str(row['pp']),
                str(row['gf']),
                str(row['gc']),
                str(row['dif'])
            ]
            filas.append(fila)
        
        return filas
    
    def obtener_partidos_por_jornada(self, numero_jornada: int) -> List[Dict[str, Any]]:
        if not self._torneo_actual:
            return []
        
        try:
            partidos = self._torneo_actual.obtener_partidos_jornada(numero_jornada)
            return [partido.obtener_datos_partido() for partido in partidos]
        except Exception:
            return []
    
    def obtener_fixture_completo(self) -> Dict[int, List[Dict[str, Any]]]:
        if not self._torneo_actual:
            return {}
        
        fixture = {}
        total_jornadas = self._torneo_actual.obtener_total_jornadas()
        
        for jornada in range(1, total_jornadas + 1):
            fixture[jornada] = self.obtener_partidos_por_jornada(jornada)
        
        return fixture
    
    def obtener_jornadas_disponibles(self) -> List[int]:
        if not self._torneo_actual:
            return []
        
        total_jornadas = self._torneo_actual.obtener_total_jornadas()
        return list(range(1, total_jornadas + 1))
    
    def obtener_jornada_actual(self) -> int:
        if not self._torneo_actual:
            return 0
        return self._torneo_actual.jornada_actual
    
    
    def exportar_tabla_a_csv(self, ruta_archivo: str) -> bool:
        if not self._torneo_actual:
            return False
        
        try:
            df = self._torneo_actual.obtener_tabla_posiciones()
            df.to_csv(ruta_archivo, index=False, encoding='utf-8')
            return True
        except Exception:
            return False
    
    def obtener_estadisticas_equipo(self, nombre_equipo: str) -> Optional[Dict[str, Any]]:
        if not self._torneo_actual:
            return None
        
        for equipo in self._torneo_actual.equipos:
            if equipo.nombre.lower() == nombre_equipo.lower():
                return equipo.obtener_stats_completas()
        
        return None
    
    def obtener_goleadores(self, top_n: int = 5) -> List[Dict[str, Any]]:
        if not self._torneo_actual:
            return []
        
        df = self._torneo_actual.obtener_tabla_posiciones()
        df_sorted = df.sort_values(by='gf', ascending=False).head(top_n)
        
        return [
            {'nombre': row['nombre'], 'goles': row['gf']}
            for _, row in df_sorted.iterrows()
        ]
    
    def obtener_defensas_solidas(self, top_n: int = 5) -> List[Dict[str, Any]]:
        if not self._torneo_actual:
            return []
        
        df = self._torneo_actual.obtener_tabla_posiciones()
        df_sorted = df.sort_values(by='gc', ascending=True).head(top_n)
        
        return [
            {'nombre': row['nombre'], 'goles_contra': row['gc']}
            for _, row in df_sorted.iterrows()
        ]
    
    
    def validar_nombre_equipo(self, nombre: str) -> tuple[bool, str]:
        if not nombre or nombre.strip() == "":
            return (False, "El nombre no puede estar vacío")
        
        if len(nombre) < 3:
            return (False, "El nombre debe tener al menos 3 caracteres")
        
        if len(nombre) > 30:
            return (False, "El nombre no puede exceder 30 caracteres")
        
        if any(equipo.nombre.lower() == nombre.lower() for equipo in self._equipos):
            return (False, f"El equipo '{nombre}' ya está registrado")
        
        return (True, "")
    
    def validar_fuerza(self, valor: int) -> tuple[bool, str]:
        try:
            valor_int = int(valor)
            if valor_int < 1 or valor_int > 100:
                return (False, "La fuerza debe estar entre 1 y 100")
            return (True, "")
        except (ValueError, TypeError):
            return (False, "La fuerza debe ser un número entero")
    
    def puede_crear_torneo(self) -> tuple[bool, str]:
        if len(self._equipos) < 2:
            return (False, "Se necesitan al menos 2 equipos para crear un torneo")
        
        return (True, "")
    
    def obtener_estado_aplicacion(self) -> Dict[str, Any]:
        return {
            'equipos_registrados': len(self._equipos),
            'torneo_activo': self.existe_torneo(),
            'jornada_actual': self.obtener_jornada_actual() if self.existe_torneo() else 0,
            'total_jornadas': self._torneo_actual.obtener_total_jornadas() if self.existe_torneo() else 0
        }
