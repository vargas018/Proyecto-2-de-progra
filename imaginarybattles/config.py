# Constantes globales del juego Imaginary Battles
# Centralizar los valores configurables como tamanos, colores, teclas y
# parametros de juego en un solo lugar facilita ajustar el balance del juego
# sin tocar la logica

import pygame

# Cuadricula y ventana
TILE = 56                 # tamano en pixeles de cada celda de la cuadricula
COLS = 13                 # columnas de la cocina, constante en los 3 escenarios
ROWS = 9                  # filas de la cocina
PANEL_ANCHO = 372         # ancho del panel lateral con el HUD
BARRA_INFERIOR = 116      # alto de la barra inferior con controles y mensajes
FPS = 60

ANCHO_VENTANA = COLS * TILE + PANEL_ANCHO
ALTO_VENTANA = ROWS * TILE + BARRA_INFERIOR

# Colores en formato R, G, B
NEGRO = (16, 17, 22)
GRIS_OSCURO = (33, 36, 45)
GRIS = (64, 69, 82)
GRIS_CLARO = (158, 165, 178)
BLANCO = (238, 241, 246)
PISO = (54, 59, 71)
PISO_ALT = (48, 53, 64)
COUNTER = (84, 64, 48)
COUNTER_BORDE = (104, 80, 60)

VERDE = (86, 188, 110)
VERDE_OSCURO = (44, 120, 72)
ROJO = (214, 84, 84)
AMARILLO = (232, 196, 86)
NARANJA = (232, 144, 64)
AZUL = (96, 164, 226)
MORADO = (158, 124, 214)
CAFE = (150, 104, 66)

# Colores que identifican cada tipo de estacion en pantalla
COLOR_DESPENSA = (70, 76, 92)
COLOR_TABLA = (96, 132, 96)
COLOR_SARTEN = (90, 86, 96)
COLOR_FREIDORA = (196, 132, 56)
COLOR_ENTREGA = (58, 150, 96)

# Colores de los dos chefs que controla el jugador
COLOR_CHEF_1 = (236, 196, 92)
COLOR_CHEF_2 = (118, 184, 232)

# Tipos de estacion
TIPO_DESPENSA = "DESPENSA"
TIPO_ENTREGA = "ENTREGA"
TIPO_TABLA = "TABLA"        # tabla de picar para vegetales y frutas
TIPO_COCINA = "COCINA"      # sarten o cocina para proteinas
TIPO_FREIDORA = "FREIDORA"  # freidora para papas

# Estados de un ingrediente
ESTADO_CRUDO = "crudo"
ESTADO_PICADO = "picado"
ESTADO_COCINADA = "cocinada"
ESTADO_FRITA = "frita"
ESTADO_LISTO = "listo"      # para panes y bases que no requieren preparacion

# Abreviatura que se muestra en pantalla para cada estado
ABREV_ESTADO = {
    ESTADO_CRUDO: "crudo",
    ESTADO_PICADO: "picado",
    ESTADO_COCINADA: "cocido",
    ESTADO_FRITA: "frito",
    ESTADO_LISTO: "listo",
}

# Teclas
TECLAS_ARRIBA = (pygame.K_w, pygame.K_UP)
TECLAS_ABAJO = (pygame.K_s, pygame.K_DOWN)
TECLAS_IZQUIERDA = (pygame.K_a, pygame.K_LEFT)
TECLAS_DERECHA = (pygame.K_d, pygame.K_RIGHT)
TECLAS_ACCION = (pygame.K_SPACE, pygame.K_e)
TECLAS_CAMBIO = (pygame.K_TAB, pygame.K_LSHIFT)
TECLAS_DESCARTAR = (pygame.K_q,)

MOVE_COOLDOWN = 0.12       # segundos entre pasos mientras se mantiene la tecla

# Estados del juego en la maquina de estados de la capa de presentacion
ESTADO_MENU = "MENU"
ESTADO_JUGANDO = "JUGANDO"
ESTADO_TRANSICION = "TRANSICION"
ESTADO_FIN = "FIN"
