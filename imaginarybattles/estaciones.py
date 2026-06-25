# Jerarquia de estaciones de la cocina
#
# Estacion es la clase base
# Despensa entrega ingredientes en cantidad ilimitada
# EstacionTrabajo prepara ingredientes y agrupa a TablaPicar, Sarten y Freidora
# EstacionEntrega recibe los platillos terminados
#
# Todas las estaciones comparten el metodo polimorfico interactuar, que recibe
# al chef y la cocina y devuelve una tupla con un booleano de exito y un mensaje
# para retroalimentar al jugador

from .config import (
    TIPO_DESPENSA, TIPO_ENTREGA, TIPO_TABLA, TIPO_COCINA, TIPO_FREIDORA,
    ESTADO_PICADO, ESTADO_COCINADA, ESTADO_FRITA,
    COLOR_DESPENSA, COLOR_TABLA, COLOR_SARTEN, COLOR_FREIDORA, COLOR_ENTREGA,
)


class Estacion:
    # Clase base de toda estacion ubicada en una celda de la cuadricula

    def __init__(self, nombre, tipo, fila, col, color):
        self.nombre = nombre
        self.tipo = tipo
        self.fila = fila
        self.col = col
        self.color = color

    # Aqui se indica si la estacion puede recibir el ingrediente dado
    def acepta(self, ingrediente):
        return False

    # Aqui se ejecuta la accion al presionar el boton de accion frente a la estacion
    def interactuar(self, chef, cocina):
        return (False, "")


class Despensa(Estacion):
    # Entrega copias ilimitadas de un ingrediente, una a la vez

    def __init__(self, prototipo, fila, col):
        super().__init__(prototipo.nombre, TIPO_DESPENSA, fila, col, COLOR_DESPENSA)
        self.prototipo = prototipo

    def interactuar(self, chef, cocina):
        if chef.tiene_ingrediente():
            return (False, "Manos ocupadas")
        chef.tomar(self.prototipo.clonar())
        return (True, f"Tomaste {self.nombre}")


class EstacionTrabajo(Estacion):
    # Base de las estaciones que preparan ingredientes
    # Acepta un ingrediente si el tipo de estacion coincide con la estacion
    # que ese ingrediente requiere

    # Verbo que se usa en el mensaje de retroalimentacion, cada subclase lo redefine
    VERBO = "Preparaste"

    def acepta(self, ingrediente):
        return ingrediente.estacion_requerida == self.tipo

    def interactuar(self, chef, cocina):
        if not chef.tiene_ingrediente():
            return (False, "No traes ingrediente")
        ing = chef.ingrediente
        if not self.acepta(ing):
            return (False, f"{self.nombre} no acepta {ing.nombre}")
        if ing.esta_listo():
            return (False, f"{ing.nombre} ya esta listo")
        if ing.preparar(self.tipo):
            return (True, f"{self.VERBO} {ing.nombre}")
        return (False, "No se pudo preparar")


class TablaPicar(EstacionTrabajo):
    # Tabla de picar, prepara vegetales y frutas pasando de crudo a picado
    VERBO = "Cortaste"

    def __init__(self, fila, col):
        super().__init__("Tabla", TIPO_TABLA, fila, col, COLOR_TABLA)


class Sarten(EstacionTrabajo):
    # Cocina o sarten, cocina proteinas pasando de crudo a cocinado
    VERBO = "Cocinaste"

    def __init__(self, fila, col):
        super().__init__("Sarten", TIPO_COCINA, fila, col, COLOR_SARTEN)


class Freidora(EstacionTrabajo):
    # Freidora, prepara papas fritas pasando de crudo a frito
    VERBO = "Freiste"

    def __init__(self, fila, col):
        super().__init__("Freidora", TIPO_FREIDORA, fila, col, COLOR_FREIDORA)


class EstacionEntrega(Estacion):
    # Estacion de entrega, recibe los ingredientes listos en una bandeja
    # Solo puede existir una por cocina, cuando los ingredientes de la bandeja
    # cumplen una receta activa la cocina la entrega de forma automatica

    def __init__(self, fila, col):
        super().__init__("Entrega", TIPO_ENTREGA, fila, col, COLOR_ENTREGA)
        # La bandeja guarda los ingredientes a la espera de formar una receta
        self.bandeja = []

    # Aqui se vacia la bandeja de entrega
    def vaciar(self):
        self.bandeja.clear()

    def interactuar(self, chef, cocina):
        if not chef.tiene_ingrediente():
            return (False, "No traes nada para entregar")
        ing = chef.ingrediente
        if not ing.esta_listo():
            return (False, f"{ing.nombre} no esta preparado")

        # Aqui se coloca el ingrediente listo en la bandeja
        self.bandeja.append(ing)
        chef.soltar()

        # Aqui se intenta completar alguna receta con lo que hay en la bandeja
        resultado = cocina.intentar_entregar(self, chef)
        if resultado is not None:
            receta, ganados = resultado
            return (True, f"Entregada: {receta.nombre}  +{ganados}")
        return (True, f"{ing.nombre} en bandeja ({len(self.bandeja)})")
