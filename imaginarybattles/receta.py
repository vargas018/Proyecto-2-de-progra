# Definicion y ciclo de vida de una Receta
# Una receta describe que ingredientes y en que estado se necesitan para
# completar un platillo, ademas administra su propio temporizador y su
# puntuacion, incluyendo la regla de reduccion a la mitad y la penalizacion
# cuando la puntuacion llega a cero

from .config import ABREV_ESTADO


# Parametros de balance, ambos valores dependen de la cantidad de ingredientes
TIEMPO_BASE = 18          # segundos base de una receta
TIEMPO_POR_INGREDIENTE = 9


class Receta:
    # Receta a preparar y entregar
    # listaingredientes guarda los requisitos de nombre y estado de la receta
    # puntosreceta guarda la suma de los puntos de sus ingredientes
    # maxtimereceta guarda el tiempo maximo de entrega en segundos

    def __init__(self, nombre, prototipos, factor_tiempo=1.0):
        # nombre es el nombre del platillo
        # prototipos es la lista de Ingrediente ya en su estado final que
        # define los requisitos de la receta
        # factor_tiempo es el multiplicador del tiempo maximo, los escenarios
        # mas dificiles usan factores menores
        self.nombre = nombre

        # Requisitos con nombre, estado requerido y color por cada ingrediente
        self.requisitos = [
            (ing.nombre, ing.estado_final, ing.color) for ing in prototipos
        ]

        # puntosreceta inicia con la suma de los puntos de los ingredientes
        self.puntos_originales = sum(ing.puntos for ing in prototipos)
        self.puntosreceta = self.puntos_originales

        # maxtimereceta depende de la cantidad de ingredientes
        n = len(prototipos)
        self.maxtimereceta = max(8, int((TIEMPO_BASE + TIEMPO_POR_INGREDIENTE * n) * factor_tiempo))
        self.tiempo_restante = float(self.maxtimereceta)

    # Aqui se devuelve la lista de requisitos con nombre, estado y color
    def listaingredientes(self):
        return list(self.requisitos)

    # Aqui se calcula la proporcion de 0 a 1 de tiempo restante para las barras
    def fraccion_tiempo(self):
        if not self.maxtimereceta:
            return 0.0
        return max(0.0, self.tiempo_restante) / self.maxtimereceta

    # Aqui se devuelve el multiconjunto ordenado de requisitos de nombre y estado
    def _claves(self):
        return sorted((nombre, estado) for nombre, estado, _ in self.requisitos)

    # Aqui se recibe una receta y se compara si sus ingredientes son los mismos
    def compararreceta(self, otra):
        return self._claves() == otra._claves()

    # Aqui se determina si una bandeja de ingredientes cumple la receta
    # Devuelve la lista de ingredientes usados, uno por requisito, si la receta
    # puede entregarse, o None si falta algun ingrediente
    def satisfecha_por(self, ingredientes):
        disponibles = list(ingredientes)
        usados = []
        for nombre, estado, _ in self.requisitos:
            encontrado = None
            for ing in disponibles:
                if ing.nombre == nombre and ing.estado == estado:
                    encontrado = ing
                    break
            if encontrado is None:
                return None
            disponibles.remove(encontrado)
            usados.append(encontrado)
        return usados

    # Aqui se avanza el temporizador de la receta
    # Devuelve None cuando no hay cambios relevantes
    # Devuelve reducida cuando se cumplio el tiempo y la puntuacion se redujo a la mitad
    # Devuelve eliminada cuando la puntuacion llego a cero y la receta debe quitarse
    def actualizar(self, dt):
        self.tiempo_restante -= dt
        if self.tiempo_restante > 0:
            return None

        # Se cumplio el tiempo maximo, aqui se reduce la puntuacion a la mitad
        self.puntosreceta //= 2
        if self.puntosreceta <= 0:
            self.puntosreceta = 0
            return "eliminada"

        # Aqui se reinicia el ciclo, el proceso se repite hasta llegar a cero
        self.tiempo_restante = float(self.maxtimereceta)
        return "reducida"

    def __repr__(self):
        ings = ", ".join(f"{n}:{ABREV_ESTADO.get(e, e)}" for n, e, _ in self.requisitos)
        return f"<Receta {self.nombre} [{ings}] {self.puntosreceta}pts>"
