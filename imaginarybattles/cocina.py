# La Cocina es la clase central que administra una partida de un escenario
# Contiene y coordina los Chefs, las Estaciones y las Recetas
# Tambien lleva el temporizador del juego, genera recetas de forma aleatoria
# y aplica las reglas de puntuacion y penalizacion

import random

from .config import COLS, ROWS
from .estaciones import EstacionEntrega
from .receta import Receta


class Cocina:
    # Administra una partida completa de un escenario
    # tiempo es el temporizador del juego en segundos restantes
    # chefs es la lista de chefs en la cocina
    # ordenes es la lista de recetas generadas para entregar

    def __init__(self, nombre, tema, estaciones, chefs, pool,
                 fabrica_ingrediente, tiempo_total,
                 intervalo_gen, max_ordenes, factor_tiempo):
        self.nombre = nombre
        self.tema = tema
        self.estaciones = estaciones
        self.chefs = chefs
        self.ordenes = []

        # Configuracion del escenario
        self._pool = pool                          # plantillas de recetas posibles
        self._fabrica = fabrica_ingrediente        # funcion que crea un Ingrediente segun su nombre
        self._factor_tiempo = factor_tiempo
        self._intervalo_gen = intervalo_gen
        self._max_ordenes = max_ordenes

        # Estado de la partida
        self.tiempo = float(tiempo_total)
        self.puntaje = 0
        self._timer_gen = 0.0                      # genera una receta de inmediato
        self._indice_activo = 0
        self.chef_activo = chefs[self._indice_activo]

        # Mapa de fila y col hacia Estacion para localizar estaciones rapidamente
        self._mapa = {(e.fila, e.col): e for e in estaciones}
        self.entrega = next((e for e in estaciones if isinstance(e, EstacionEntrega)), None)

    # Aqui se devuelve la estacion ubicada en una celda, o None si no hay
    def estacion_en(self, fila, col):
        return self._mapa.get((fila, col))

    # Aqui se indica si se acabo el tiempo de la partida
    def terminado(self):
        return self.tiempo <= 0

    # Aqui se devuelve una receta tomada al azar del repertorio del escenario
    def generarreceta(self):
        nombre, nombres_ing = random.choice(self._pool)
        prototipos = [self._fabrica(n) for n in nombres_ing]
        return Receta(nombre, prototipos, self._factor_tiempo)

    # Aqui se revisa si la bandeja completa alguna receta activa y se entrega
    # Devuelve la receta y los puntos ganados si hubo entrega, o None
    def intentar_entregar(self, entrega, chef):
        for receta in list(self.ordenes):
            usados = receta.satisfecha_por(entrega.bandeja)
            if usados is not None:
                for ing in usados:
                    entrega.bandeja.remove(ing)
                ganados = receta.puntosreceta
                self.puntaje += ganados
                chef.sumar_puntos(ganados)
                self.ordenes.remove(receta)
                return (receta, ganados)
        return None

    # Aqui se indica si una celda es transitable para un chef
    # Solo el interior es transitable, el borde son mostradores y estaciones
    def _caminable(self, fila, col, chef_que_mueve):
        if not (1 <= fila <= ROWS - 2 and 1 <= col <= COLS - 2):
            return False
        if (fila, col) in self._mapa:
            return False
        for otro in self.chefs:
            if otro is not chef_que_mueve and otro.fila == fila and otro.col == col:
                return False
        return True

    # Aqui se mueve el chef activo y siempre se actualiza su direccion de mirada
    def mover_activo(self, dx, dy):
        chef = self.chef_activo
        chef.mirar(dx, dy)
        nf, nc = chef.fila + dy, chef.col + dx
        if self._caminable(nf, nc, chef):
            chef.mover_a(nf, nc)

    # Aqui se alterna el control entre los chefs
    def cambiar_chef(self):
        self._indice_activo = (self._indice_activo + 1) % len(self.chefs)
        self.chef_activo = self.chefs[self._indice_activo]
        return self.chef_activo

    # Aqui el chef activo usa la estacion que tiene enfrente
    def interactuar_activo(self):
        chef = self.chef_activo
        fila, col = chef.celda_frente()
        estacion = self._mapa.get((fila, col))
        if estacion is None:
            return (False, "")
        return estacion.interactuar(chef, self)

    # Aqui se descarta el ingrediente en mano o se vacia la bandeja de entrega
    def descartar_activo(self):
        chef = self.chef_activo
        fila, col = chef.celda_frente()
        estacion = self._mapa.get((fila, col))
        if isinstance(estacion, EstacionEntrega):
            estacion.vaciar()
            return (True, "Bandeja descartada")
        if chef.tiene_ingrediente():
            nombre = chef.ingrediente.nombre
            chef.soltar()
            return (True, f"Descartaste {nombre}")
        return (False, "")

    # Aqui se avanza la partida un instante y se devuelve una lista de mensajes
    def actualizar(self, dt):
        mensajes = []
        if self.terminado():
            return mensajes

        self.tiempo = max(0.0, self.tiempo - dt)

        # Generacion de recetas a intervalos definidos
        if self.tiempo > 0:
            self._timer_gen -= dt
            if self._timer_gen <= 0:
                self._timer_gen = self._intervalo_gen
                if len(self.ordenes) < self._max_ordenes:
                    self.ordenes.append(self.generarreceta())
            # Mientras quede tiempo, siempre debe haber al menos una receta
            if not self.ordenes:
                self.ordenes.append(self.generarreceta())

        # Aqui se actualiza el temporizador de cada receta y se aplican penalizaciones
        for receta in list(self.ordenes):
            evento = receta.actualizar(dt)
            if evento == "eliminada":
                self.ordenes.remove(receta)
                penalizacion = receta.puntos_originales
                self.puntaje = max(0, self.puntaje - penalizacion)
                mensajes.append(f"Se perdio {receta.nombre} (-{penalizacion})")
        return mensajes
