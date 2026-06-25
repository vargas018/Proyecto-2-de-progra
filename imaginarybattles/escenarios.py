
from .config import (
    COLS, ROWS, COLOR_CHEF_1, COLOR_CHEF_2,
    TIPO_TABLA, TIPO_COCINA, TIPO_FREIDORA,
    VERDE, VERDE_OSCURO, ROJO, AMARILLO, AZUL, MORADO, CAFE,
)
from .ingredientes import PanBase, VegetalFruta, Papa, Proteina
from .estaciones import (
    Despensa, TablaPicar, Sarten, Freidora, EstacionEntrega,
)
from .chef import Chef
from .cocina import Cocina


# Repertorio de ingredientes
# Cada nombre se asocia a su clase y a los argumentos con que se construye
_REGISTRO = {
    # Panes y bases que no requieren preparacion
    "Pan":      (PanBase, ("Pan", CAFE, 5)),
    "Tortilla": (PanBase, ("Tortilla", (212, 182, 120), 5)),
    "Queso":    (PanBase, ("Queso", (240, 210, 92), 6)),
    # Vegetales y frutas que se preparan en la tabla de picar
    "Lechuga":  (VegetalFruta, ("Lechuga", VERDE, 8)),
    "Tomate":   (VegetalFruta, ("Tomate", ROJO, 8)),
    "Cebolla":  (VegetalFruta, ("Cebolla", MORADO, 8)),
    "Pepino":   (VegetalFruta, ("Pepino", VERDE_OSCURO, 8)),
    # Papa que se prepara en la freidora
    "Papa":     (Papa, ("Papa", AMARILLO, 10)),
    # Proteinas que se preparan en la cocina o sarten
    "Carne":    (Proteina, ("Carne", (158, 78, 64), 12)),
    "Pollo":    (Proteina, ("Pollo", (230, 184, 128), 12)),
    "Pescado":  (Proteina, ("Pescado", AZUL, 12)),
}


# Aqui se crea una instancia nueva del ingrediente solicitado
def crear_ingrediente(nombre):
    clase, args = _REGISTRO[nombre]
    return clase(*args)


# Definicion de los 3 escenarios
ESCENARIOS = [
    {
        "nombre": "Escenario 1",
        "tema": "Cafeteria del lago",
        "tiempo_total": 120,
        "intervalo_gen": 9,
        "max_ordenes": 3,
        "factor_tiempo": 1.25,
        "recetas": [
            ("La Dieta de Mentira", ["Lechuga", "Tomate"]),
            ("Papas a la Hilux", ["Papa"]),
            ("Sangu Pelao", ["Pan", "Lechuga"]),
            ("Pan con Queso al Fornite", ["Pan", "Queso"]),
        ],
    },
    {
        "nombre": "Escenario 2",
        "tema": "Come del este",
        "tiempo_total": 140,
        "intervalo_gen": 7,
        "max_ordenes": 4,
        "factor_tiempo": 1.0,
        "recetas": [
            ("Enlazada la Chori", ["Pan", "Carne", "Lechuga"]),
            ("Taco Sigma", ["Tortilla", "Pollo", "Cebolla"]),
            ("Casado Trucho", ["Carne", "Papa"]),
            ("El Shawarma", ["Tortilla", "Pollo", "Lechuga"]),
        ],
    },
    {
        "nombre": "Escenario 3",
        "tema": "El insti",
        "tiempo_total": 165,
        "intervalo_gen": 6,
        "max_ordenes": 4,
        "factor_tiempo": 0.85,
        "recetas": [
            ("Burger Gigachad", ["Pan", "Carne", "Lechuga", "Tomate"]),
            ("Taco Pura Vida", ["Tortilla", "Pollo", "Cebolla", "Tomate"]),
            ("Pescado en Aprietos", ["Pescado", "Papa", "Lechuga"]),
            ("Combo Mortal", ["Carne", "Papa", "Pan", "Cebolla"]),
        ],
    },
]

CANTIDAD_ESCENARIOS = len(ESCENARIOS)


# Aqui se calculan las celdas del borde sin esquinas en orden alrededor de la cocina
# Las estaciones se colocan en el borde y los chefs caminan en el interior,
# de modo que siempre puedan pararse frente a una estacion
def _celdas_borde():
    celdas = []
    for c in range(1, COLS - 1):              # arriba
        celdas.append((0, c))
    for r in range(1, ROWS - 1):              # derecha
        celdas.append((r, COLS - 1))
    for c in range(COLS - 2, 0, -1):          # abajo, de derecha a izquierda
        celdas.append((ROWS - 1, c))
    for r in range(ROWS - 2, 0, -1):          # izquierda, de abajo hacia arriba
        celdas.append((r, 0))
    return celdas


# Aqui se determina que estaciones de trabajo necesita el escenario
def _tipos_de_preparacion(recetas):
    tipos = set()
    for _, ingredientes in recetas:
        for nombre in ingredientes:
            req = crear_ingrediente(nombre).estacion_requerida
            if req is not None:
                tipos.add(req)
    return tipos


# Aqui se construye y se devuelve la Cocina del escenario indicado, 0, 1 o 2
def crear_escenario(indice):
    cfg = ESCENARIOS[indice]
    recetas = cfg["recetas"]

    # Ingredientes distintos usados, una despensa por cada uno
    nombres_ingredientes = sorted({n for _, ings in recetas for n in ings})

    # Estaciones de trabajo necesarias segun los ingredientes
    tipos_prep = _tipos_de_preparacion(recetas)

    # Posicion fija y visible para la estacion de entrega, borde inferior centro
    celda_entrega = (ROWS - 1, COLS // 2)

    # Celdas disponibles para las demas estaciones sin la de entrega
    celdas = [c for c in _celdas_borde() if c != celda_entrega]
    indice_celda = 0

    estaciones = []

    # Primero se colocan las estaciones de trabajo en orden fijo
    if TIPO_COCINA in tipos_prep:
        f, c = celdas[indice_celda]; indice_celda += 1
        estaciones.append(Sarten(f, c))
    if TIPO_TABLA in tipos_prep:
        f, c = celdas[indice_celda]; indice_celda += 1
        estaciones.append(TablaPicar(f, c))
    if TIPO_FREIDORA in tipos_prep:
        f, c = celdas[indice_celda]; indice_celda += 1
        estaciones.append(Freidora(f, c))

    # Despues se coloca una despensa por ingrediente
    for nombre in nombres_ingredientes:
        f, c = celdas[indice_celda]; indice_celda += 1
        estaciones.append(Despensa(crear_ingrediente(nombre), f, c))

    # Al final se coloca la estacion de entrega
    fe, ce = celda_entrega
    estaciones.append(EstacionEntrega(fe, ce))

    # Chefs, el jugador controla dos, ubicados en el centro de la cocina
    chefs = [
        Chef("Chef A", ROWS // 2, COLS // 2 - 1, COLOR_CHEF_1),
        Chef("Chef B", ROWS // 2, COLS // 2 + 1, COLOR_CHEF_2),
    ]

    return Cocina(
        nombre=cfg["nombre"],
        tema=cfg["tema"],
        estaciones=estaciones,
        chefs=chefs,
        pool=recetas,
        fabrica_ingrediente=crear_ingrediente,
        tiempo_total=cfg["tiempo_total"],
        intervalo_gen=cfg["intervalo_gen"],
        max_ordenes=cfg["max_ordenes"],
        factor_tiempo=cfg["factor_tiempo"],
    )
