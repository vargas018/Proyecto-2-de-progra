# Chef controlado por el jugador
# Cada chef ocupa una celda, mira hacia una direccion y puede sostener
# un solo ingrediente a la vez


class Chef:

    def __init__(self, nombre, fila, col, color):
        self.nombre = nombre
        self.puntos = 0
        self.fila = fila
        self.col = col
        self.color = color
        # La direccion guarda hacia donde mira el chef, inicia mirando abajo
        self.direccion = (0, 1)
        # El ingrediente sostenido inicia vacio
        self.ingrediente = None

    # Aqui se cambia la direccion hacia la que mira el chef
    def mirar(self, dx, dy):
        self.direccion = (dx, dy)

    # Aqui se reubica el chef en una nueva celda
    def mover_a(self, fila, col):
        self.fila = fila
        self.col = col

    # Aqui se calcula la celda que el chef tiene enfrente segun su direccion
    def celda_frente(self):
        dx, dy = self.direccion
        return (self.fila + dy, self.col + dx)

    # Aqui se indica si el chef sostiene un ingrediente
    def tiene_ingrediente(self):
        return self.ingrediente is not None

    # Aqui se toma un ingrediente solo si las manos estan libres
    def tomar(self, ingrediente):
        if self.ingrediente is None:
            self.ingrediente = ingrediente
            return True
        return False

    # Aqui se suelta el ingrediente y se devuelve
    def soltar(self):
        ing = self.ingrediente
        self.ingrediente = None
        return ing

    # Aqui se acumulan los puntos del chef
    def sumar_puntos(self, cantidad):
        self.puntos += cantidad

    def __repr__(self):
        return f"<Chef {self.nombre} ({self.fila},{self.col}) pts={self.puntos}>"
