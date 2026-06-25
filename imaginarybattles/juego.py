# Capa de presentacion del juego con pygame
# Es responsable del bucle principal, el dibujo de la cocina y el HUD, la
# lectura del teclado y la maquina de estados de pantallas de menu, juego,
# transicion y fin
# La logica del juego vive en las clases de dominio como Cocina y Chef,
# aqui solo se dibuja y se traduce la entrada del jugador en llamadas a esa logica

import pygame

from .config import (
    TILE, COLS, ROWS, PANEL_ANCHO, BARRA_INFERIOR, FPS,
    ANCHO_VENTANA, ALTO_VENTANA,
    NEGRO, GRIS_OSCURO, GRIS, GRIS_CLARO, BLANCO, PISO, PISO_ALT,
    COUNTER, COUNTER_BORDE, VERDE, ROJO, AMARILLO,
    ABREV_ESTADO,
    TECLAS_ARRIBA, TECLAS_ABAJO, TECLAS_IZQUIERDA, TECLAS_DERECHA,
    TECLAS_ACCION, TECLAS_CAMBIO, TECLAS_DESCARTAR, MOVE_COOLDOWN,
    ESTADO_MENU, ESTADO_JUGANDO, ESTADO_TRANSICION, ESTADO_FIN,
)
from .estaciones import Despensa
from .escenarios import crear_escenario, CANTIDAD_ESCENARIOS


# Aqui se formatea una cantidad de segundos como minutos y segundos
def _formato_tiempo(segundos):
    segundos = int(segundos)
    return f"{segundos // 60:01d}:{segundos % 60:02d}"


class Juego:
    # Aplicacion del juego, maneja pantallas, dibujo y entrada

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
        pygame.display.set_caption("Imaginary Battles")
        self.clock = pygame.time.Clock()

        # Tipografias, la fuente por defecto evita depender de fuentes del sistema
        self.font_big = pygame.font.Font(None, 44)
        self.font_med = pygame.font.Font(None, 30)
        self.font_small = pygame.font.Font(None, 24)
        self.font_mini = pygame.font.Font(None, 20)
        self.font_titulo = pygame.font.Font(None, 72)

        # Estado de la aplicacion
        self.estado = ESTADO_MENU
        self.escenario_idx = 0
        self.cocina = None
        self.total_score = 0
        self.resultados = []          # cada elemento guarda nombre, tema y puntaje

        self.mensaje = ""
        self.mensaje_timer = 0.0
        self.move_timer = 0.0
        self.corriendo = True

    # Flujo de escenarios

    # Aqui se reinicia el marcador y se arranca desde el primer escenario
    def nueva_partida(self):
        self.total_score = 0
        self.resultados = []
        self.iniciar_escenario(0)

    # Aqui se construye la cocina de un escenario y se pasa al estado de juego
    def iniciar_escenario(self, indice):
        self.escenario_idx = indice
        self.cocina = crear_escenario(indice)
        self.move_timer = 0.0
        self.mensaje = ""
        self.mensaje_timer = 0.0
        self.estado = ESTADO_JUGANDO

    # Aqui se guarda el resultado del escenario y se decide la siguiente pantalla
    def terminar_escenario(self):
        c = self.cocina
        self.resultados.append((c.nombre, c.tema, c.puntaje))
        self.total_score += c.puntaje
        if self.escenario_idx + 1 < CANTIDAD_ESCENARIOS:
            self.estado = ESTADO_TRANSICION
        else:
            self.estado = ESTADO_FIN

    # Aqui se programa un mensaje transitorio en la barra inferior
    def set_mensaje(self, texto):
        if texto:
            self.mensaje = texto
            self.mensaje_timer = 2.5

    # Bucle principal

    def run(self):
        while self.corriendo:
            dt = self.clock.tick(FPS) / 1000.0
            self.procesar_eventos()
            self.actualizar(dt)
            self.dibujar()
        pygame.quit()

    def procesar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.corriendo = False
            elif evento.type == pygame.KEYDOWN:
                self._tecla(evento.key)

    # Aqui se indica si una tecla pertenece a un grupo de teclas
    def _es(self, tecla, grupo):
        return tecla in grupo

    # Aqui se atiende cada tecla segun el estado actual del juego
    def _tecla(self, tecla):
        # La tecla escape siempre sale del juego
        if tecla == pygame.K_ESCAPE:
            self.corriendo = False
            return

        enter = tecla in (pygame.K_RETURN, pygame.K_KP_ENTER)

        if self.estado == ESTADO_MENU:
            if enter:
                self.nueva_partida()
        elif self.estado == ESTADO_TRANSICION:
            if enter:
                self.iniciar_escenario(self.escenario_idx + 1)
        elif self.estado == ESTADO_FIN:
            if enter:
                self.estado = ESTADO_MENU
        elif self.estado == ESTADO_JUGANDO:
            if self._es(tecla, TECLAS_ACCION):
                _, msg = self.cocina.interactuar_activo()
                self.set_mensaje(msg)
            elif self._es(tecla, TECLAS_CAMBIO):
                chef = self.cocina.cambiar_chef()
                self.set_mensaje(f"Controlas a {chef.nombre}")
            elif self._es(tecla, TECLAS_DESCARTAR):
                _, msg = self.cocina.descartar_activo()
                self.set_mensaje(msg)

    def actualizar(self, dt):
        # Mensaje transitorio
        if self.mensaje_timer > 0:
            self.mensaje_timer -= dt
            if self.mensaje_timer <= 0:
                self.mensaje = ""

        if self.estado != ESTADO_JUGANDO:
            return

        self._actualizar_movimiento(dt)

        mensajes = self.cocina.actualizar(dt)
        if mensajes:
            self.set_mensaje(mensajes[-1])

        if self.cocina.terminado():
            self.terminar_escenario()

    # Aqui se lee el teclado de movimiento y se desplaza al chef activo
    def _actualizar_movimiento(self, dt):
        keys = pygame.key.get_pressed()
        direccion = None
        if any(keys[k] for k in TECLAS_ARRIBA):
            direccion = (0, -1)
        elif any(keys[k] for k in TECLAS_ABAJO):
            direccion = (0, 1)
        elif any(keys[k] for k in TECLAS_IZQUIERDA):
            direccion = (-1, 0)
        elif any(keys[k] for k in TECLAS_DERECHA):
            direccion = (1, 0)

        if direccion is None:
            self.move_timer = 0.0      # el proximo toque mueve de inmediato
            return

        dx, dy = direccion
        # El chef mira siempre hacia la direccion, aunque no avance
        self.cocina.chef_activo.mirar(dx, dy)
        self.move_timer -= dt
        if self.move_timer <= 0:
            self.cocina.mover_activo(dx, dy)
            self.move_timer = MOVE_COOLDOWN

    # Dibujo

    # Aqui se dibuja un texto y se devuelve su rectangulo
    def _texto(self, s, font, color, x, y, centro=False, derecha=False):
        surf = font.render(str(s), True, color)
        rect = surf.get_rect()
        if centro:
            rect.midtop = (x, y)
        elif derecha:
            rect.topright = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(surf, rect)
        return rect

    def dibujar(self):
        self.screen.fill(NEGRO)
        if self.estado == ESTADO_MENU:
            self._dibujar_menu()
        else:
            # En juego, transicion y fin se dibuja la cocina de fondo
            if self.cocina is not None:
                self._dibujar_cocina()
                self._dibujar_panel()
                self._dibujar_barra_inferior()
            if self.estado == ESTADO_TRANSICION:
                self._dibujar_overlay_transicion()
            elif self.estado == ESTADO_FIN:
                self._dibujar_overlay_fin()
        pygame.display.flip()

    # Aqui se dibuja la cuadricula, las estaciones y los chefs
    def _dibujar_cocina(self):
        for fila in range(ROWS):
            for col in range(COLS):
                x, y = col * TILE, fila * TILE
                rect = pygame.Rect(x, y, TILE, TILE)
                borde = fila in (0, ROWS - 1) or col in (0, COLS - 1)
                if borde:
                    pygame.draw.rect(self.screen, COUNTER, rect)
                    pygame.draw.rect(self.screen, COUNTER_BORDE, rect, 1)
                else:
                    color = PISO if (fila + col) % 2 == 0 else PISO_ALT
                    pygame.draw.rect(self.screen, color, rect)

        for est in self.cocina.estaciones:
            self._dibujar_estacion(est)
        for chef in self.cocina.chefs:
            self._dibujar_chef(chef)

    def _dibujar_estacion(self, est):
        x, y = est.col * TILE, est.fila * TILE
        interior = pygame.Rect(x + 5, y + 5, TILE - 10, TILE - 10)
        pygame.draw.rect(self.screen, est.color, interior, border_radius=7)
        pygame.draw.rect(self.screen, NEGRO, interior, 2, border_radius=7)

        if isinstance(est, Despensa):
            proto = est.prototipo
            cx = interior.centerx
            pygame.draw.circle(self.screen, proto.color, (cx, interior.top + 16), 11)
            pygame.draw.circle(self.screen, NEGRO, (cx, interior.top + 16), 11, 1)
            self._texto(proto.nombre[:7], self.font_mini, BLANCO,
                        cx, interior.bottom - 18, centro=True)
        else:
            self._texto(est.nombre, self.font_mini, BLANCO,
                        interior.centerx, interior.centery - 8, centro=True)

    def _dibujar_chef(self, chef):
        cx = chef.col * TILE + TILE // 2
        cy = chef.fila * TILE + TILE // 2
        radio = TILE // 2 - 9
        activo = chef is self.cocina.chef_activo

        pygame.draw.circle(self.screen, chef.color, (cx, cy), radio)
        pygame.draw.circle(self.screen, NEGRO, (cx, cy), radio, 2)
        if activo:
            pygame.draw.circle(self.screen, BLANCO, (cx, cy), radio + 4, 3)

        # Indicador de la direccion hacia donde mira e interactua el chef
        dx, dy = chef.direccion
        fx = cx + dx * (radio + 3)
        fy = cy + dy * (radio + 3)
        pygame.draw.circle(self.screen, BLANCO, (fx, fy), 5)
        pygame.draw.circle(self.screen, NEGRO, (fx, fy), 5, 1)

        # Ingrediente que sostiene, se dibuja como un cuadro sobre la cabeza
        if chef.tiene_ingrediente():
            ing = chef.ingrediente
            r = pygame.Rect(0, 0, 22, 22)
            r.center = (cx, cy - radio - 12)
            pygame.draw.rect(self.screen, ing.color, r, border_radius=4)
            pygame.draw.rect(self.screen, NEGRO, r, 2, border_radius=4)
            # Marca verde si el ingrediente ya esta listo
            if ing.esta_listo():
                pygame.draw.circle(self.screen, VERDE, (r.right, r.top), 5)

    # Aqui se dibuja el panel lateral con el HUD
    def _dibujar_panel(self):
        px0 = COLS * TILE
        panel = pygame.Rect(px0, 0, PANEL_ANCHO, ROWS * TILE)
        pygame.draw.rect(self.screen, GRIS_OSCURO, panel)
        pygame.draw.line(self.screen, NEGRO, (px0, 0), (px0, ROWS * TILE), 2)

        px = px0 + 14
        pw = PANEL_ANCHO - 28
        c = self.cocina

        self._texto(c.nombre, self.font_med, BLANCO, px, 12)
        self._texto(c.tema, self.font_mini, GRIS_CLARO, px, 40)

        color_tiempo = ROJO if c.tiempo <= 15 else BLANCO
        self._texto(f"Tiempo  {_formato_tiempo(c.tiempo)}", self.font_big, color_tiempo, px, 60)
        self._texto(f"Puntos  {c.puntaje}", self.font_med, AMARILLO, px, 104)

        chef_a, chef_b = c.chefs[0], c.chefs[1]
        self._texto(f"{chef_a.nombre}: {chef_a.puntos}", self.font_mini, chef_a.color, px, 134)
        self._texto(f"{chef_b.nombre}: {chef_b.puntos}", self.font_mini, chef_b.color, px + pw // 2, 134)

        self._texto(f"ORDENES ({len(c.ordenes)})", self.font_small, BLANCO, px, 156)

        y = 178
        alto_card = 74
        for receta in c.ordenes[:4]:
            self._dibujar_card_receta(receta, px, y, pw, alto_card)
            y += alto_card + 6

    def _dibujar_card_receta(self, receta, x, y, ancho, alto):
        card = pygame.Rect(x, y, ancho, alto)
        pygame.draw.rect(self.screen, GRIS, card, border_radius=8)

        self._texto(receta.nombre, self.font_small, BLANCO, x + 8, y + 6)
        self._texto(f"{receta.puntosreceta} pts", self.font_mini, AMARILLO,
                    x + ancho - 8, y + 8, derecha=True)

        # Barra de tiempo de la receta
        frac = receta.fraccion_tiempo()
        bar_x, bar_y, bar_w, bar_h = x + 8, y + 30, ancho - 16, 7
        pygame.draw.rect(self.screen, (40, 43, 52), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
        col = VERDE if frac > 0.5 else (AMARILLO if frac > 0.25 else ROJO)
        pygame.draw.rect(self.screen, col, (bar_x, bar_y, int(bar_w * frac), bar_h), border_radius=3)

        # Ingredientes requeridos como tokens con color y salto de linea
        self._dibujar_tokens(receta.listaingredientes(), x + 8, y + 42, ancho - 16)

    def _dibujar_tokens(self, requisitos, x, y, ancho):
        cx, cy = x, y
        for nombre, estado, color in requisitos:
            etiqueta = f"{nombre[:4]} {ABREV_ESTADO.get(estado, estado)}"
            surf = self.font_mini.render(etiqueta, True, BLANCO)
            ancho_token = surf.get_width() + 18
            if cx + ancho_token > x + ancho:
                cx = x
                cy += 18
            pygame.draw.rect(self.screen, color, (cx, cy + 2, 12, 12), border_radius=2)
            pygame.draw.rect(self.screen, NEGRO, (cx, cy + 2, 12, 12), 1, border_radius=2)
            self.screen.blit(surf, (cx + 15, cy))
            cx += ancho_token + 6
        return cy + 18

    # Aqui se dibuja la barra inferior con controles, bandeja y mensaje
    def _dibujar_barra_inferior(self):
        y0 = ROWS * TILE
        barra = pygame.Rect(0, y0, ANCHO_VENTANA, BARRA_INFERIOR)
        pygame.draw.rect(self.screen, GRIS_OSCURO, barra)
        pygame.draw.line(self.screen, NEGRO, (0, y0), (ANCHO_VENTANA, y0), 2)

        # Bandeja de entrega
        self._texto("Bandeja de entrega:", self.font_small, BLANCO, 14, y0 + 10)
        entrega = self.cocina.entrega
        if entrega is not None and entrega.bandeja:
            tokens = [(ing.nombre, ing.estado, ing.color) for ing in entrega.bandeja]
            self._dibujar_tokens(tokens, 210, y0 + 12, ANCHO_VENTANA - 230)
        else:
            self._texto("(vacia)", self.font_mini, GRIS_CLARO, 210, y0 + 14)

        # Controles
        controles = ("Mover: WASD/Flechas    Accion: Espacio/E    "
                     "Cambiar chef: Tab    Descartar/Vaciar: Q    Salir: Esc")
        self._texto(controles, self.font_mini, GRIS_CLARO, 14, y0 + 44)

        # Mensaje transitorio
        if self.mensaje:
            self._texto(self.mensaje, self.font_small, AMARILLO, 14, y0 + 74)

        # Chef activo
        activo = self.cocina.chef_activo
        self._texto(f"Controlas: {activo.nombre}", self.font_small, activo.color,
                    ANCHO_VENTANA - 14, y0 + 74, derecha=True)

    # Pantallas completas

    # Aqui se dibuja un cuadro central con un titulo y varias lineas de texto
    def _panel_central(self, lineas, titulo, color_titulo=BLANCO):
        ancho, alto = 760, 460
        x = (ANCHO_VENTANA - ancho) // 2
        y = (ALTO_VENTANA - alto) // 2
        caja = pygame.Rect(x, y, ancho, alto)
        sombra = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
        sombra.fill((0, 0, 0, 150))
        self.screen.blit(sombra, (0, 0))
        pygame.draw.rect(self.screen, GRIS_OSCURO, caja, border_radius=14)
        pygame.draw.rect(self.screen, GRIS, caja, 3, border_radius=14)

        self._texto(titulo, self.font_titulo, color_titulo, ANCHO_VENTANA // 2, y + 28, centro=True)
        cy = y + 130
        for linea, font, color in lineas:
            self._texto(linea, font, color, ANCHO_VENTANA // 2, cy, centro=True)
            cy += font.get_height() + 8

    def _dibujar_menu(self):
        lineas = [
            ("Controlas DOS chefs: muevelos con WASD o las flechas", self.font_small, BLANCO),
            ("y alterna entre ellos con TAB.", self.font_small, BLANCO),
            ("Toma ingredientes en las despensas, preparalos en las", self.font_small, BLANCO),
            ("estaciones (Tabla, Sarten, Freidora) y llevalos a Entrega.", self.font_small, BLANCO),
            ("Completa las recetas antes de que se acabe su tiempo.", self.font_small, BLANCO),
            ("", self.font_mini, BLANCO),
            ("ENTER para comenzar      ESC para salir", self.font_med, AMARILLO),
        ]
        self._panel_central(lineas, "Imaginary Battles", AMARILLO)

    def _dibujar_overlay_transicion(self):
        nombre, tema, puntaje = self.resultados[-1]
        lineas = [
            (f"{nombre} - {tema}", self.font_med, GRIS_CLARO),
            ("", self.font_mini, BLANCO),
            (f"Puntos del escenario: {puntaje}", self.font_med, AMARILLO),
            (f"Puntaje total acumulado: {self.total_score}", self.font_med, BLANCO),
            ("", self.font_mini, BLANCO),
            (f"Siguiente: {self.escenario_idx + 2} de {CANTIDAD_ESCENARIOS}", self.font_small, GRIS_CLARO),
            ("", self.font_mini, BLANCO),
            ("ENTER para continuar      ESC para salir", self.font_med, AMARILLO),
        ]
        self._panel_central(lineas, "Escenario completado", VERDE)

    def _dibujar_overlay_fin(self):
        lineas = [(f"{n} ({t}): {p} pts", self.font_small, BLANCO)
                  for n, t, p in self.resultados]
        lineas.append(("", self.font_mini, BLANCO))
        lineas.append((f"PUNTAJE TOTAL: {self.total_score}", self.font_big, AMARILLO))
        lineas.append(("", self.font_mini, BLANCO))
        lineas.append(("ENTER para volver al menu      ESC para salir", self.font_med, AMARILLO))
        self._panel_central(lineas, "Juego terminado", VERDE)
