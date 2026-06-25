# Jerarquia de ingredientes
# Aqui se aplican la herencia y el polimorfismo solicitados por el proyecto
#
# Ingrediente es la clase base
# PanBase agrupa panes y bases que no requieren preparacion
# VegetalFruta se prepara en la tabla de picar
# Papa se prepara en la freidora
# Proteina se prepara en la cocina o sarten
#
# Cada subclase redefine el metodo preparar para describir como cambia su
# estado, y descripcion muestra su estado de forma legible

import copy

from .config import (
    ESTADO_CRUDO, ESTADO_PICADO, ESTADO_COCINADA, ESTADO_FRITA, ESTADO_LISTO,
    TIPO_TABLA, TIPO_COCINA, TIPO_FREIDORA,
    VERDE, ROJO, AMARILLO, NARANJA, AZUL, MORADO, CAFE,
)


class Ingrediente:
    # Clase base de todos los ingredientes
    # nombre guarda el nombre del ingrediente
    # estado guarda el estado actual del ingrediente
    # color guarda el color con que se dibuja
    # puntos guarda el aporte de puntos a la receta
    # estacion_requerida guarda el tipo de estacion que lo prepara, None si no
    # requiere preparacion
    # estado_final guarda el estado que indica que ya esta listo

    def __init__(self, nombre, color, puntos=5,
                 estacion_requerida=None,
                 estado_inicial=ESTADO_LISTO, estado_final=ESTADO_LISTO):
        self.nombre = nombre
        self.color = color
        self.puntos = puntos
        self.estacion_requerida = estacion_requerida
        self.estado = estado_inicial
        self.estado_final = estado_final

    # Aqui se indica si el ingrediente debe pasar por una estacion de trabajo
    def requiere_preparacion(self):
        return self.estacion_requerida is not None

    # Aqui se indica si el ingrediente ya puede usarse en una receta
    def esta_listo(self):
        return self.estado == self.estado_final

    # Aqui se intenta preparar el ingrediente en una estacion
    # Es un metodo polimorfico, la clase base no prepara nada y cada subclase
    # que requiere preparacion lo redefine, devuelve True si el estado cambio
    def preparar(self, tipo_estacion):
        return False

    # Aqui se devuelve una copia nueva del ingrediente en su estado inicial
    # La despensa lo usa para entregar instancias independientes
    def clonar(self):
        nuevo = copy.deepcopy(self)
        return nuevo

    # Aqui se devuelve la identidad para comparar contra los requisitos de una receta
    def clave(self):
        return (self.nombre, self.estado)

    def descripcion(self):
        return f"{self.nombre} ({self.estado})"

    def __repr__(self):
        return f"<{type(self).__name__} {self.nombre}:{self.estado}>"


class PanBase(Ingrediente):
    # Panes y bases como pan, tortilla o queso, no requieren preparacion

    def __init__(self, nombre, color=CAFE, puntos=5):
        super().__init__(nombre, color, puntos,
                         estacion_requerida=None,
                         estado_inicial=ESTADO_LISTO, estado_final=ESTADO_LISTO)

    # No redefine preparar porque siempre esta listo desde la despensa


class VegetalFruta(Ingrediente):
    # Vegetales y frutas, se preparan cortandolos en la tabla de picar

    def __init__(self, nombre, color=VERDE, puntos=8):
        super().__init__(nombre, color, puntos,
                         estacion_requerida=TIPO_TABLA,
                         estado_inicial=ESTADO_CRUDO, estado_final=ESTADO_PICADO)

    def preparar(self, tipo_estacion):
        if tipo_estacion == self.estacion_requerida and self.estado == ESTADO_CRUDO:
            self.estado = ESTADO_PICADO
            return True
        return False


class Papa(Ingrediente):
    # Papa, se prepara en la freidora para obtener papas fritas

    def __init__(self, nombre="Papa", color=AMARILLO, puntos=10):
        super().__init__(nombre, color, puntos,
                         estacion_requerida=TIPO_FREIDORA,
                         estado_inicial=ESTADO_CRUDO, estado_final=ESTADO_FRITA)

    def preparar(self, tipo_estacion):
        if tipo_estacion == self.estacion_requerida and self.estado == ESTADO_CRUDO:
            self.estado = ESTADO_FRITA
            return True
        return False


class Proteina(Ingrediente):
    # Proteinas como carne, pollo o pescado, se cocinan en la cocina o sarten
    # El atributo cocinada guarda si la proteina ya paso por la estacion de la
    # cocina, tal como lo pide el documento del proyecto

    def __init__(self, nombre, color=ROJO, puntos=12):
        super().__init__(nombre, color, puntos,
                         estacion_requerida=TIPO_COCINA,
                         estado_inicial=ESTADO_CRUDO, estado_final=ESTADO_COCINADA)
        self.cocinada = False

    def preparar(self, tipo_estacion):
        if tipo_estacion == self.estacion_requerida and not self.cocinada:
            self.cocinada = True
            self.estado = ESTADO_COCINADA
            return True
        return False
