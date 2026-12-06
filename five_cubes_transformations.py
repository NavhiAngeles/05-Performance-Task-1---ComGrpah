import sys

import pygame
from pygame.locals import DOUBLEBUF, OPENGL, QUIT, RESIZABLE, VIDEORESIZE
from OpenGL.GL import (
    GL_COLOR_BUFFER_BIT,
    GL_DEPTH_BUFFER_BIT,
    GL_MODELVIEW,
    GL_PROJECTION,
    GL_QUADS,
    glBegin,
    glClear,
    glClearColor,
    glColor3f,
    glEnd,
    glLoadIdentity,
    glMatrixMode,
    glPopMatrix,
    glPushMatrix,
    glRotatef,
    glTranslatef,
    glVertex3f,
    glViewport,
)
from OpenGL.GLU import gluPerspective


WINDOW_SIZE = (800, 600)
FOV_Y = 45.0
Z_NEAR = 0.1
Z_FAR = 100.0
INITIAL_Z = -25.0

CUBE_HALF_SIZE = 0.75
CUBE_SIZE = CUBE_HALF_SIZE * 2.0  # 1.5 units per cube
LOOP_DURATION = 14.95             # seconds per seamless continuous cycle

# Five cubes arranged left-to-right starting at the origin (Pink = pivot)
CUBE_COLORS = (
    (1.0, 0.5, 0.5),  # 1. Pink
    (1.0, 0.0, 0.0),  # 2. Red
    (0.0, 0.0, 1.0),  # 3. Blue
    (1.0, 0.5, 0.0),  # 4. Orange
    (0.0, 1.0, 0.0),  # 5. Green
)

VERTICES = (
    ( CUBE_HALF_SIZE, -CUBE_HALF_SIZE, -CUBE_HALF_SIZE),
    ( CUBE_HALF_SIZE,  CUBE_HALF_SIZE, -CUBE_HALF_SIZE),
    (-CUBE_HALF_SIZE,  CUBE_HALF_SIZE, -CUBE_HALF_SIZE),
    (-CUBE_HALF_SIZE, -CUBE_HALF_SIZE, -CUBE_HALF_SIZE),
    ( CUBE_HALF_SIZE, -CUBE_HALF_SIZE,  CUBE_HALF_SIZE),
    ( CUBE_HALF_SIZE,  CUBE_HALF_SIZE,  CUBE_HALF_SIZE),
    (-CUBE_HALF_SIZE, -CUBE_HALF_SIZE,  CUBE_HALF_SIZE),
    (-CUBE_HALF_SIZE,  CUBE_HALF_SIZE,  CUBE_HALF_SIZE),
)

SURFACES = (
    (0, 1, 2, 3),  # Back
    (4, 5, 7, 6),  # Front
    (3, 2, 7, 6),  # Left
    (0, 1, 5, 4),  # Right
    (1, 2, 7, 5),  # Top
    (0, 3, 6, 4),  # Bottom
)


def configure_projection(width, height):
    height = max(height, 1)
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(FOV_Y, width / float(height), Z_NEAR, Z_FAR)
    glMatrixMode(GL_MODELVIEW)


def draw_cube(color):
    glBegin(GL_QUADS)
    glColor3f(*color)
    for surface in SURFACES:
        for vertex_index in surface:
            glVertex3f(*VERTICES[vertex_index])
    glEnd()


def draw_five_cubes():
    # Drawn left-to-right (Pink -> Green) without GL_DEPTH_TEST to match the video
    for index, color in enumerate(CUBE_COLORS):
        glPushMatrix()
        glTranslatef(index * CUBE_SIZE, 0.0, 0.0)
        draw_cube(color)
        glPopMatrix()


def get_animation_state(elapsed):
    t = elapsed % LOOP_DURATION
    tx = 0.0
    rot_x = 0.0
    rot_z = 0.0

    # Phase 1: Translate left in 3 steps (0.00s -> 1.60s)
    if t < 0.25:
        tx = 0.0
    elif t < 0.70:
        tx = -2.0
    elif t < 1.15:
        tx = -4.0
    elif t < 1.60:
        tx = -6.0
    # Phase 2: Translate right in 3 steps back to origin (1.60s -> 2.95s)
    elif t < 2.05:
        tx = -4.0
    elif t < 2.50:
        tx = -2.0
    elif t < 2.95:
        tx = 0.0
    # Phase 3: Rotate around X-axis from 0 deg to -225 deg (2.95s -> 6.70s)
    elif t < 6.70:
        rot_x = -60.0 * (t - 2.95)
    # Phase 4: Full 360-deg orbit around local Z-axis (6.70s -> 12.70s)
    elif t < 12.70:
        rot_x = -225.0
        rot_z = -60.0 * (t - 6.70)
    # Phase 5: Complete X-axis rotation from -225 deg to -360 deg for seamless loop (12.70s -> 14.95s)
    else:
        rot_x = -225.0 - 60.0 * (t - 12.70)
        rot_z = -360.0

    return tx, rot_x, rot_z


def main():
    pygame.init()
    width, height = WINDOW_SIZE
    pygame.display.set_mode((width, height), DOUBLEBUF | OPENGL | RESIZABLE)
    pygame.display.set_caption("Five Cubes - Geometric Transformations")

    glClearColor(0.0, 0.0, 0.0, 1.0)
    configure_projection(width, height)

    clock = pygame.time.Clock()
    elapsed = 0.0
    running = True

    while running:
        dt = clock.tick(60) / 1000.0
        elapsed += dt

        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            elif event.type == VIDEORESIZE:
                configure_projection(event.w, event.h)

        tx, rot_x, rot_z = get_animation_state(elapsed)

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        glTranslatef(tx, 0.0, INITIAL_Z)
        glRotatef(rot_x, 1.0, 0.0, 0.0)
        glRotatef(rot_z, 0.0, 0.0, 1.0)

        draw_five_cubes()
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
