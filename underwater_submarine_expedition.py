from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math

# Underwater Submarine Expedition
# Member 1: Saqlaeen Farhan
# Controls: WASD move & steer, Space/C rise & descend, Q/E roll

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
fovY = 75
ARENA_HALF_SIZE = 1500
WATER_CEILING = 640.0

quadric = None

# ------------------------------------------------------------------
# Submarine position and 3D orientation (local orthonormal axes)
# ------------------------------------------------------------------
sub_x = 0.0
sub_y = -60.0
sub_z = 120.0

# Local basis vectors in world space:
# right = +X (starboard), forward = +Y (nose), up = +Z (conning tower)
sub_right = (1.0, 0.0, 0.0)
sub_forward = (0.0, 1.0, 0.0)
sub_up = (0.0, 0.0, 1.0)

# Cached Euler angles (degrees) for HUD and glRotatef rendering
sub_yaw = 0.0
sub_pitch = 0.0
sub_roll = 0.0

SUB_MOVE_SPEED = 18.0
SUB_TURN_SPEED = 6.0
SUB_VERTICAL_SPEED = 10.0
SUB_ROLL_SPEED = 6.0

SUB_XY_LIMIT = ARENA_HALF_SIZE - 90.0
SUB_MIN_Z = 38.0
SUB_MAX_Z = 600.0

# ------------------------------------------------------------------
# Camera state
# ------------------------------------------------------------------
camera_pos = (0.0, -340.0, 260.0)
camera_target = (0.0, 0.0, 100.0)
camera_up = (0.0, 0.0, 1.0)

# 0 = Third-Person Follow, 1 = Arena Overview, 2 = First-Person Cockpit
camera_mode = 0
cam_orbit_angle = 0.0
cam_height_offset = 120.0
cam_follow_distance = 250.0
overview_radius = 1560.0
overview_height = 780.0

# ------------------------------------------------------------------
# Scene objects: seabed base, research pods, rocks, crystal clusters
# ------------------------------------------------------------------
BASE_POS = (0.0, -820.0, 0.0)

# Research capsules at different depths (shared with Member 2 & Member 3)
research_objects = [
    {"id": 1, "x": -680.0, "y":  340.0, "z":  90.0, "state": "world", "color": (0.15, 0.95, 1.00)},
    {"id": 2, "x":  660.0, "y":  440.0, "z": 200.0, "state": "world", "color": (1.00, 0.25, 0.75)},
    {"id": 3, "x": -580.0, "y": -400.0, "z": 310.0, "state": "world", "color": (0.20, 1.00, 0.65)},
    {"id": 4, "x":  760.0, "y": -420.0, "z": 430.0, "state": "world", "color": (1.00, 0.78, 0.18)},
    {"id": 5, "x":    0.0, "y":  860.0, "z": 540.0, "state": "world", "color": (0.68, 0.42, 1.00)},
]

# Dark abyssal rock spires with bioluminescent tip colors:
# (x, y, base_radius, height, glow_color)
abyss_rocks = [
    (-1080.0, -780.0, 82.0, 165.0, (0.08, 0.88, 0.95)),
    ( 1100.0, -700.0, 88.0, 190.0, (0.18, 0.95, 0.72)),
    (-1140.0,  820.0, 96.0, 225.0, (0.55, 0.35, 1.00)),
    ( 1110.0,  880.0, 84.0, 180.0, (0.10, 0.85, 1.00)),
    ( -360.0, 1080.0, 74.0, 155.0, (0.95, 0.25, 0.75)),
    (  480.0, 1050.0, 78.0, 170.0, (0.12, 0.96, 0.80)),
    ( -960.0,   50.0, 70.0, 145.0, (0.14, 0.90, 0.96)),
    (  980.0,  -30.0, 74.0, 160.0, (0.62, 0.36, 1.00)),
]

# Glowing coral/crystal clusters scattered on the dark seabed:
# (x, y, glow_color)
bio_clusters = [
    (-720.0, -600.0, (0.10, 0.92, 0.98)),
    ( 750.0, -670.0, (0.92, 0.22, 0.78)),
    (-820.0,  520.0, (0.18, 0.98, 0.68)),
    ( 800.0,  640.0, (0.58, 0.38, 1.00)),
    (-240.0,  540.0, (0.12, 0.88, 1.00)),
    ( 360.0, -120.0, (0.16, 0.95, 0.76)),
    (-400.0,  100.0, (0.90, 0.26, 0.72)),
    ( 200.0,  800.0, (0.12, 0.96, 0.88)),
]

# Flat organic dark-slate sediment patches on the seabed (no grid look):
# (x, y, radius_x, radius_y, shade_rgb)
seabed_patches = [
    (-780.0, -300.0, 260.0, 190.0, (0.035, 0.065, 0.130)),
    ( 660.0, -520.0, 300.0, 210.0, (0.040, 0.072, 0.140)),
    (-480.0,  650.0, 320.0, 220.0, (0.032, 0.060, 0.125)),
    ( 580.0,  600.0, 280.0, 240.0, (0.038, 0.070, 0.135)),
    (   0.0,  100.0, 340.0, 250.0, (0.036, 0.068, 0.132)),
    (-1020.0, 380.0, 230.0, 290.0, (0.030, 0.058, 0.120)),
    ( 1010.0, 150.0, 250.0, 280.0, (0.034, 0.064, 0.128)),
    ( -150.0,-940.0, 290.0, 200.0, (0.038, 0.068, 0.136)),
]

depth_buoys = [
    (-1220.0,     0.0),
    ( 1220.0,     0.0),
    (    0.0,  1220.0),
    (    0.0, -1220.0),
]

# ------------------------------------------------------------------
# Placeholders for Member 2 (Rafid Tahsin) & Member 3 (Muskan Agarwal)
# ------------------------------------------------------------------
# TODO (Member 2): propeller_angle, spotlight_on, carried_object_id
propeller_angle = 0.0
spotlight_on = False
carried_object_id = None

# TODO (Member 3): fish/bubbles state, deposited_count, mission_complete
deposited_count = 0
total_required_objects = len(research_objects)
mission_complete = False


# ==================================================================
# Vector & 3D orientation helpers
# ==================================================================
def get_quadric():
    global quadric
    if quadric is None:
        quadric = gluNewQuadric()
    return quadric


def clamp(val, min_val, max_val):
    if val < min_val:
        return min_val
    if val > max_val:
        return max_val
    return val


def vec_normalize(v):
    length = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if length < 1e-8:
        return (0.0, 0.0, 1.0)
    return (v[0] / length, v[1] / length, v[2] / length)


def vec_cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def reorthonormalize_basis():
    """Keeps (sub_right, sub_forward, sub_up) strictly unit-length and perpendicular."""
    global sub_right, sub_forward, sub_up
    sub_forward = vec_normalize(sub_forward)
    sub_right = vec_normalize(vec_cross(sub_forward, sub_up))
    sub_up = vec_normalize(vec_cross(sub_right, sub_forward))
    update_euler_from_basis()


def update_euler_from_basis():
    """Decomposes the local basis into Z-X-Y Euler angles for glRotatef."""
    global sub_yaw, sub_pitch, sub_roll
    fx, fy, fz = sub_forward
    rx, ry, rz = sub_right
    ux, uy, uz = sub_up

    pitch_rad = math.asin(clamp(fz, -1.0, 1.0))
    cos_p = math.cos(pitch_rad)

    if abs(cos_p) > 1e-5:
        yaw_rad = math.atan2(-fx, fy)
        roll_rad = math.atan2(-rz, uz)
    else:
        # Gimbal lock when nose points straight up or straight down
        yaw_rad = math.atan2(ry, rx)
        roll_rad = 0.0

    sub_yaw = math.degrees(yaw_rad)
    sub_pitch = math.degrees(pitch_rad)
    sub_roll = math.degrees(roll_rad)


def sub_local_to_world(lx, ly, lz):
    """Converts a point in submarine local space to world coordinates."""
    wx = sub_x + lx * sub_right[0] + ly * sub_forward[0] + lz * sub_up[0]
    wy = sub_y + lx * sub_right[1] + ly * sub_forward[1] + lz * sub_up[1]
    wz = sub_z + lx * sub_right[2] + ly * sub_forward[2] + lz * sub_up[2]
    return (wx, wy, wz)


def dist_sq_to_camera(wx, wy, wz):
    dx = wx - camera_pos[0]
    dy = wy - camera_pos[1]
    dz = wz - camera_pos[2]
    return dx * dx + dy * dy + dz * dz


def normalize_angle(angle):
    return (angle + 180.0) % 360.0 - 180.0


# ==================================================================
# Submarine movement, vertical motion, and roll controls
# ==================================================================
def move_submarine_forward(direction):
    """Moves forward (+1) or backward (-1) along the submarine's 3D nose vector."""
    global sub_x, sub_y, sub_z
    fx, fy, fz = sub_forward
    sub_x = clamp(sub_x + direction * fx * SUB_MOVE_SPEED, -SUB_XY_LIMIT, SUB_XY_LIMIT)
    sub_y = clamp(sub_y + direction * fy * SUB_MOVE_SPEED, -SUB_XY_LIMIT, SUB_XY_LIMIT)
    sub_z = clamp(sub_z + direction * fz * SUB_MOVE_SPEED, SUB_MIN_Z, SUB_MAX_Z)


def steer_submarine(direction):
    """Turns left (+1) or right (-1) around the submarine's tilted local up axis."""
    global sub_right, sub_forward
    rad = math.radians(direction * SUB_TURN_SPEED)
    c = math.cos(rad)
    s = math.sin(rad)

    r = sub_right
    f = sub_forward
    sub_right = (
        r[0] * c + f[0] * s,
        r[1] * c + f[1] * s,
        r[2] * c + f[2] * s,
    )
    sub_forward = (
        -r[0] * s + f[0] * c,
        -r[1] * s + f[1] * c,
        -r[2] * s + f[2] * c,
    )
    reorthonormalize_basis()


def move_submarine_vertical(direction):
    """Rises (+1, Space) or descends (-1, C) along world Z."""
    global sub_z
    sub_z = clamp(sub_z + direction * SUB_VERTICAL_SPEED, SUB_MIN_Z, SUB_MAX_Z)


def roll_submarine(direction):
    """Rolls around the submarine's local forward axis (-1 left Q, +1 right E)."""
    global sub_right, sub_up
    rad = math.radians(direction * SUB_ROLL_SPEED)
    c = math.cos(rad)
    s = math.sin(rad)

    r = sub_right
    u = sub_up
    sub_right = (
        r[0] * c - u[0] * s,
        r[1] * c - u[1] * s,
        r[2] * c - u[2] * s,
    )
    sub_up = (
        r[0] * s + u[0] * c,
        r[1] * s + u[1] * c,
        r[2] * s + u[2] * c,
    )
    reorthonormalize_basis()


def reset_submarine():
    """Resets submarine position, level orientation, and camera offsets."""
    global sub_x, sub_y, sub_z
    global sub_right, sub_forward, sub_up
    global cam_orbit_angle, cam_height_offset
    sub_x = 0.0
    sub_y = -60.0
    sub_z = 120.0
    sub_right = (1.0, 0.0, 0.0)
    sub_forward = (0.0, 1.0, 0.0)
    sub_up = (0.0, 0.0, 1.0)
    update_euler_from_basis()
    cam_orbit_angle = 0.0
    cam_height_offset = 120.0


# ==================================================================
# 2D HUD text helper
# ==================================================================
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(0.88, 0.96, 1.0)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()

    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


# ==================================================================
# Deep-sea midnight abyss environment
# ==================================================================
def draw_ocean_floor():
    """Smooth dark abyssal ocean floor with subtle organic sediment mounds."""
    # Solid continuous deep-navy seabed plane
    glBegin(GL_QUADS)
    glColor3f(0.024, 0.048, 0.098)
    glVertex3f(-ARENA_HALF_SIZE, -ARENA_HALF_SIZE, 0.0)
    glVertex3f( ARENA_HALF_SIZE, -ARENA_HALF_SIZE, 0.0)
    glVertex3f( ARENA_HALF_SIZE,  ARENA_HALF_SIZE, 0.0)
    glVertex3f(-ARENA_HALF_SIZE,  ARENA_HALF_SIZE, 0.0)
    glEnd()

    # Low flattened organic sediment patches so motion across the floor stays visible
    q = get_quadric()
    for px, py, rx, ry, col in seabed_patches:
        glPushMatrix()
        glTranslatef(px, py, 0.5)
        glScalef(rx, ry, 2.0)
        glColor3f(col[0], col[1], col[2])
        gluSphere(q, 1.0, 14, 4)
        glPopMatrix()


def draw_abyss_walls():
    """Very dark indigo boundary walls with subtle depth bands.
    Skips walls sitting behind the camera so the view stays unobstructed.
    """
    cam_x, cam_y, _ = camera_pos
    bands = [
        (0.0,   215.0, (0.015, 0.025, 0.075)),
        (215.0, 430.0, (0.025, 0.045, 0.125)),
        (430.0, WATER_CEILING, (0.040, 0.075, 0.185)),
    ]

    glBegin(GL_QUADS)
    # North wall (y = +ARENA_HALF_SIZE)
    if cam_y < ARENA_HALF_SIZE:
        for z0, z1, col in bands:
            glColor3f(col[0], col[1], col[2])
            glVertex3f(-ARENA_HALF_SIZE, ARENA_HALF_SIZE, z0)
            glVertex3f( ARENA_HALF_SIZE, ARENA_HALF_SIZE, z0)
            glVertex3f( ARENA_HALF_SIZE, ARENA_HALF_SIZE, z1)
            glVertex3f(-ARENA_HALF_SIZE, ARENA_HALF_SIZE, z1)

    # South wall (y = -ARENA_HALF_SIZE)
    if cam_y > -ARENA_HALF_SIZE:
        for z0, z1, col in bands:
            glColor3f(col[0] * 0.90, col[1] * 0.90, col[2] * 0.95)
            glVertex3f(-ARENA_HALF_SIZE, -ARENA_HALF_SIZE, z0)
            glVertex3f( ARENA_HALF_SIZE, -ARENA_HALF_SIZE, z0)
            glVertex3f( ARENA_HALF_SIZE, -ARENA_HALF_SIZE, z1)
            glVertex3f(-ARENA_HALF_SIZE, -ARENA_HALF_SIZE, z1)

    # East wall (x = +ARENA_HALF_SIZE)
    if cam_x < ARENA_HALF_SIZE:
        for z0, z1, col in bands:
            glColor3f(col[0] * 0.85, col[1] * 0.92, col[2])
            glVertex3f(ARENA_HALF_SIZE, -ARENA_HALF_SIZE, z0)
            glVertex3f(ARENA_HALF_SIZE,  ARENA_HALF_SIZE, z0)
            glVertex3f(ARENA_HALF_SIZE,  ARENA_HALF_SIZE, z1)
            glVertex3f(ARENA_HALF_SIZE, -ARENA_HALF_SIZE, z1)

    # West wall (x = -ARENA_HALF_SIZE)
    if cam_x > -ARENA_HALF_SIZE:
        for z0, z1, col in bands:
            glColor3f(col[0] * 0.85, col[1] * 0.92, col[2])
            glVertex3f(-ARENA_HALF_SIZE, -ARENA_HALF_SIZE, z0)
            glVertex3f(-ARENA_HALF_SIZE,  ARENA_HALF_SIZE, z0)
            glVertex3f(-ARENA_HALF_SIZE,  ARENA_HALF_SIZE, z1)
            glVertex3f(-ARENA_HALF_SIZE, -ARENA_HALF_SIZE, z1)
    glEnd()


def draw_submarine_shadow():
    """Ground shadow under the submarine to make height above seabed clear."""
    height_factor = clamp(1.0 - (sub_z / 760.0), 0.38, 1.0)
    half_w = 24.0 * height_factor
    half_l = 52.0 * height_factor

    glPushMatrix()
    glTranslatef(sub_x, sub_y, 3.0)
    glRotatef(sub_yaw, 0.0, 0.0, 1.0)
    glColor3f(0.01, 0.02, 0.05)
    glBegin(GL_QUADS)
    glVertex3f(-half_w, -half_l, 0.0)
    glVertex3f( half_w, -half_l, 0.0)
    glVertex3f( half_w,  half_l, 0.0)
    glVertex3f(-half_w,  half_l, 0.0)
    glEnd()
    glPopMatrix()


def draw_research_base():
    """Lit seabed docking station with glowing cyan beacon pillars."""
    bx, by, bz = BASE_POS
    q = get_quadric()

    glPushMatrix()
    glTranslatef(bx, by, bz)

    # Dark steel platform
    glPushMatrix()
    glTranslatef(0.0, 0.0, 6.0)
    glScalef(2.4, 1.8, 0.16)
    glColor3f(0.14, 0.18, 0.25)
    glutSolidCube(80.0)
    glPopMatrix()

    # Neon-cyan docking pad surface
    glPushMatrix()
    glTranslatef(0.0, 0.0, 13.0)
    glScalef(1.5, 1.1, 0.06)
    glColor3f(0.05, 0.82, 0.92)
    glutSolidCube(80.0)
    glPopMatrix()

    # Inner dark landing target square
    glPushMatrix()
    glTranslatef(0.0, 0.0, 15.5)
    glScalef(0.95, 0.70, 0.04)
    glColor3f(0.04, 0.14, 0.24)
    glutSolidCube(80.0)
    glPopMatrix()

    # Four corner beacon pillars with glowing tops
    corners = [(-82.0, -58.0), (82.0, -58.0), (-82.0, 58.0), (82.0, 58.0)]
    for cx, cy in corners:
        glPushMatrix()
        glTranslatef(cx, cy, 12.0)
        glColor3f(0.26, 0.32, 0.42)
        gluCylinder(q, 5.0, 4.0, 36.0, 8, 4)
        glTranslatef(0.0, 0.0, 38.0)
        glColor3f(0.15, 0.98, 1.0)
        gluSphere(q, 7.5, 10, 8)
        glPopMatrix()

    glPopMatrix()


def draw_abyss_rock(rock):
    """Dark rocky spire topped with a small bioluminescent crystal cluster."""
    rx, ry, radius, height, glow = rock
    q = get_quadric()

    glPushMatrix()
    glTranslatef(rx, ry, 0.0)

    # Dark abyssal rock column
    glColor3f(0.08, 0.11, 0.18)
    gluCylinder(q, radius, radius * 0.30, height, 10, 6)

    # Dark boulder cap
    glTranslatef(0.0, 0.0, height * 0.88)
    glColor3f(0.11, 0.15, 0.24)
    gluSphere(q, radius * 0.38, 10, 8)

    # Bioluminescent crystal tip
    glTranslatef(0.0, 0.0, radius * 0.32)
    glColor3f(glow[0], glow[1], glow[2])
    gluCylinder(q, 7.0, 1.0, 22.0, 6, 2)

    glPopMatrix()


def draw_bio_cluster(cluster):
    """Bioluminescent coral/crystal cluster on the seabed."""
    cx, cy, glow = cluster
    q = get_quadric()

    glPushMatrix()
    glTranslatef(cx, cy, 0.0)

    # Dark rocky base mound
    glColor3f(0.07, 0.10, 0.17)
    gluSphere(q, 18.0, 10, 8)

    # Three angled glowing stalks
    stalks = [
        ( 0.0,  0.0,   0.0, 32.0),
        ( 8.0,  4.0,  22.0, 24.0),
        (-7.0, -5.0, -25.0, 26.0),
    ]
    for sx, sy, tilt, length in stalks:
        glPushMatrix()
        glTranslatef(sx, sy, 8.0)
        glRotatef(tilt, 0.0, 1.0, 0.0)
        glColor3f(glow[0] * 0.75, glow[1] * 0.75, glow[2] * 0.85)
        gluCylinder(q, 3.8, 1.8, length, 8, 3)
        glTranslatef(0.0, 0.0, length)
        glColor3f(glow[0], glow[1], glow[2])
        gluSphere(q, 5.2, 8, 8)
        glPopMatrix()

    glPopMatrix()


def draw_depth_buoy(bx, by):
    """Vertical depth guide cable with glowing markers at Z=180, 360, 540."""
    q = get_quadric()
    glPushMatrix()
    glTranslatef(bx, by, 0.0)

    glColor3f(0.12, 0.22, 0.36)
    gluCylinder(q, 3.2, 3.2, 560.0, 6, 4)

    markers = [
        (180.0, (0.08, 0.85, 1.00)),
        (360.0, (0.18, 1.00, 0.72)),
        (540.0, (1.00, 0.88, 0.22)),
    ]
    for mz, mcol in markers:
        glPushMatrix()
        glTranslatef(0.0, 0.0, mz)
        glColor3f(mcol[0], mcol[1], mcol[2])
        gluSphere(q, 12.0, 10, 8)
        glPopMatrix()

    glPopMatrix()


def draw_research_object(obj):
    """Glowing research capsule tethered at its assigned depth."""
    if obj["state"] != "world":
        return

    q = get_quadric()
    ox, oy, oz = obj["x"], obj["y"], obj["z"]
    r, g, b = obj["color"]

    glPushMatrix()
    glTranslatef(ox, oy, 0.0)

    # Thin mooring line up from the seabed
    glColor3f(0.10, 0.28, 0.42)
    gluCylinder(q, 1.8, 1.8, oz, 6, 2)

    # Glowing capsule core
    glTranslatef(0.0, 0.0, oz)
    glColor3f(r, g, b)
    gluSphere(q, 14.5, 12, 10)

    # Bright top beacon cube
    glTranslatef(0.0, 0.0, 17.0)
    glColor3f(0.95, 0.98, 1.0)
    glutSolidCube(8.0)

    glPopMatrix()


# ==================================================================
# Yellow & dark-navy expedition submarine model
# ==================================================================
def _draw_sub_tail_cone():
    q = get_quadric()
    glPushMatrix()
    glTranslatef(0.0, -42.0, 0.0)
    glRotatef(90.0, 1.0, 0.0, 0.0)
    glColor3f(0.88, 0.68, 0.06)
    gluCylinder(q, 21.0, 6.0, 30.0, 16, 6)
    glPopMatrix()


def _draw_sub_main_hull():
    q = get_quadric()
    # Yellow cylindrical main hull
    glPushMatrix()
    glTranslatef(0.0, -42.0, 0.0)
    glRotatef(-90.0, 1.0, 0.0, 0.0)
    glColor3f(0.98, 0.80, 0.10)
    gluCylinder(q, 21.0, 21.0, 84.0, 18, 8)
    glPopMatrix()

    # Dark-navy accent rings around the hull
    for band_y in (-20.0, 18.0):
        glPushMatrix()
        glTranslatef(0.0, band_y, 0.0)
        glRotatef(-90.0, 1.0, 0.0, 0.0)
        glColor3f(0.08, 0.14, 0.26)
        gluCylinder(q, 21.6, 21.6, 7.5, 18, 2)
        glPopMatrix()


def _draw_sub_nose_dome():
    q = get_quadric()
    glPushMatrix()
    glTranslatef(0.0, 42.0, 0.0)
    glScalef(1.0, 1.15, 1.0)
    glColor3f(1.0, 0.82, 0.12)
    gluSphere(q, 21.0, 16, 12)
    glPopMatrix()


def _draw_sub_viewport():
    q = get_quadric()
    # Dark-navy viewport ring
    glPushMatrix()
    glTranslatef(0.0, 56.0, 2.0)
    glScalef(1.0, 0.45, 0.92)
    glColor3f(0.08, 0.14, 0.26)
    gluSphere(q, 14.5, 14, 10)
    glPopMatrix()

    # Glowing aqua cockpit glass dome
    glPushMatrix()
    glTranslatef(0.0, 60.0, 2.0)
    glScalef(0.92, 0.50, 0.82)
    glColor3f(0.32, 0.95, 1.0)
    gluSphere(q, 12.5, 14, 10)
    glPopMatrix()


def _draw_sub_conning_tower():
    q = get_quadric()
    # Dark-navy & yellow sail
    glPushMatrix()
    glTranslatef(0.0, 6.0, 27.0)
    glScalef(0.55, 1.35, 1.05)
    glColor3f(0.10, 0.18, 0.34)
    glutSolidCube(24.0)
    glPopMatrix()

    # Yellow top cap on tower
    glPushMatrix()
    glTranslatef(0.0, 6.0, 39.5)
    glScalef(0.58, 1.38, 0.18)
    glColor3f(0.98, 0.78, 0.10)
    glutSolidCube(24.0)
    glPopMatrix()

    # Glowing cyan bridge window
    glPushMatrix()
    glTranslatef(0.0, 22.5, 31.0)
    glScalef(0.42, 0.12, 0.28)
    glColor3f(0.35, 0.96, 1.0)
    glutSolidCube(20.0)
    glPopMatrix()

    # Periscope mast and lens
    glPushMatrix()
    glTranslatef(0.0, 8.0, 40.0)
    glColor3f(0.28, 0.34, 0.44)
    gluCylinder(q, 3.0, 2.5, 21.0, 10, 4)

    glTranslatef(0.0, 0.0, 20.0)
    glRotatef(-90.0, 1.0, 0.0, 0.0)
    glColor3f(0.16, 0.22, 0.34)
    gluCylinder(q, 3.0, 3.0, 11.0, 10, 2)

    glTranslatef(0.0, 0.0, 11.0)
    glColor3f(0.45, 0.98, 1.0)
    gluSphere(q, 3.2, 8, 8)
    glPopMatrix()


def _draw_sub_port_fin():
    """Port (-X) dive fin with red navigation tip."""
    glPushMatrix()
    glTranslatef(-29.0, 6.0, -2.0)
    glScalef(1.5, 0.65, 0.16)
    glColor3f(0.10, 0.18, 0.34)
    glutSolidCube(20.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(-44.0, 6.0, -2.0)
    glColor3f(1.0, 0.18, 0.18)
    gluSphere(get_quadric(), 4.5, 8, 8)
    glPopMatrix()


def _draw_sub_starboard_fin():
    """Starboard (+X) dive fin with green navigation tip."""
    glPushMatrix()
    glTranslatef(29.0, 6.0, -2.0)
    glScalef(1.5, 0.65, 0.16)
    glColor3f(0.10, 0.18, 0.34)
    glutSolidCube(20.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(44.0, 6.0, -2.0)
    glColor3f(0.15, 0.96, 0.32)
    gluSphere(get_quadric(), 4.5, 8, 8)
    glPopMatrix()


def _draw_sub_belly_and_claw_mount():
    """Underside dark-navy keel and static claw mount (for Member 2)."""
    glPushMatrix()
    glTranslatef(0.0, 0.0, -21.0)
    glScalef(0.45, 2.8, 0.25)
    glColor3f(0.08, 0.14, 0.26)
    glutSolidCube(20.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 36.0, -22.0)
    glScalef(0.55, 0.70, 0.35)
    glColor3f(0.36, 0.44, 0.54)
    glutSolidCube(16.0)
    glPopMatrix()


def _draw_sub_spotlight_housing():
    """Static spotlight lamp housing on nose (for Member 2)."""
    q = get_quadric()
    glPushMatrix()
    glTranslatef(0.0, 44.0, 17.0)
    glRotatef(-90.0, 1.0, 0.0, 0.0)
    glColor3f(0.12, 0.18, 0.30)
    gluCylinder(q, 4.5, 6.0, 10.0, 10, 2)
    glTranslatef(0.0, 0.0, 10.0)
    glColor3f(1.0, 0.98, 0.70)
    gluSphere(q, 4.6, 8, 8)
    glPopMatrix()


def _draw_sub_tail_and_propeller():
    """Rear rudder, stern fins, and static propeller (animated by Member 2)."""
    q = get_quadric()

    # Vertical tail fin
    glPushMatrix()
    glTranslatef(0.0, -64.0, 0.0)
    glScalef(0.15, 0.75, 1.9)
    glColor3f(0.10, 0.18, 0.34)
    glutSolidCube(20.0)
    glPopMatrix()

    # Horizontal stern stabilizer
    glPushMatrix()
    glTranslatef(0.0, -64.0, 0.0)
    glScalef(1.8, 0.70, 0.15)
    glColor3f(0.10, 0.18, 0.34)
    glutSolidCube(20.0)
    glPopMatrix()

    # Propeller hub and blades
    glPushMatrix()
    glTranslatef(0.0, -75.0, 0.0)
    glRotatef(propeller_angle, 0.0, 1.0, 0.0)

    glColor3f(0.75, 0.80, 0.86)
    gluSphere(q, 5.5, 10, 8)

    glPushMatrix()
    glScalef(1.75, 0.12, 0.35)
    glColor3f(0.88, 0.92, 0.96)
    glutSolidCube(16.0)
    glPopMatrix()

    glPushMatrix()
    glScalef(0.35, 0.12, 1.75)
    glColor3f(0.88, 0.92, 0.96)
    glutSolidCube(16.0)
    glPopMatrix()

    glPopMatrix()


def draw_member2_submarine_attachments():
    # TODO (Member 2 - Rafid Tahsin):
    # - Feature 5: Draw visible spotlight beam when spotlight_on is True (L key)
    # - Feature 6: Draw claw and carried research object (F key)
    pass


def draw_submarine():
    """Draws the submarine using its full 3D orientation (yaw, pitch, roll).
    Sorts parts back-to-front relative to the camera for clean occlusion.
    """
    glPushMatrix()
    glTranslatef(sub_x, sub_y, sub_z)
    glRotatef(sub_yaw, 0.0, 0.0, 1.0)
    glRotatef(sub_pitch, 1.0, 0.0, 0.0)
    glRotatef(sub_roll, 0.0, 1.0, 0.0)

    parts = [
        ((  0.0, -76.0,   0.0), _draw_sub_tail_and_propeller),
        ((  0.0, -56.0,   0.0), _draw_sub_tail_cone),
        ((  0.0,   0.0,   0.0), _draw_sub_main_hull),
        ((  0.0,  46.0,   0.0), _draw_sub_nose_dome),
        ((  0.0,  60.0,   2.0), _draw_sub_viewport),
        ((  0.0,   8.0,  36.0), _draw_sub_conning_tower),
        ((-34.0,   6.0,  -2.0), _draw_sub_port_fin),
        (( 34.0,   6.0,  -2.0), _draw_sub_starboard_fin),
        ((  0.0,  12.0, -23.0), _draw_sub_belly_and_claw_mount),
        ((  0.0,  48.0,  17.0), _draw_sub_spotlight_housing),
    ]

    sortable = []
    for (lx, ly, lz), draw_fn in parts:
        wx, wy, wz = sub_local_to_world(lx, ly, lz)
        sortable.append((dist_sq_to_camera(wx, wy, wz), draw_fn))
    sortable.sort(key=lambda item: item[0], reverse=True)

    for _, draw_fn in sortable:
        draw_fn()

    draw_member2_submarine_attachments()

    glPopMatrix()


# ==================================================================
# Group member update & rendering hooks
# ==================================================================
def update_member2_features():
    # TODO (Member 2 - Rafid Tahsin):
    # - Feature 4: Spin propeller_angle while submarine moves with W/S
    pass


def update_member3_features():
    # TODO (Member 3 - Muskan Agarwal):
    # - Feature 7: Update swimming fish paths
    # - Feature 8: Update rising bubbles and recycle at top
    pass


def draw_member3_environment():
    # TODO (Member 3 - Muskan Agarwal):
    # - Feature 7: Draw swimming fish
    # - Feature 8: Draw rising bubbles
    pass


# ==================================================================
# Scene rendering (sorted back-to-front from camera)
# ==================================================================
def draw_shapes():
    draw_ocean_floor()
    draw_abyss_walls()
    draw_submarine_shadow()

    scene_items = []

    bx, by, bz = BASE_POS
    scene_items.append((dist_sq_to_camera(bx, by, bz + 15.0), draw_research_base))

    for rock in abyss_rocks:
        rx, ry, _, rh, _ = rock
        scene_items.append((dist_sq_to_camera(rx, ry, rh * 0.5), lambda r=rock: draw_abyss_rock(r)))

    for cluster in bio_clusters:
        cx, cy, _ = cluster
        scene_items.append((dist_sq_to_camera(cx, cy, 18.0), lambda c=cluster: draw_bio_cluster(c)))

    for dbx, dby in depth_buoys:
        scene_items.append((dist_sq_to_camera(dbx, dby, 150.0), lambda x=dbx, y=dby: draw_depth_buoy(x, y)))

    for obj in research_objects:
        if obj["state"] == "world":
            scene_items.append((
                dist_sq_to_camera(obj["x"], obj["y"], obj["z"]),
                lambda o=obj: draw_research_object(o),
            ))

    # Hide submarine exterior in first-person cockpit mode
    if camera_mode != 2:
        scene_items.append((dist_sq_to_camera(sub_x, sub_y, sub_z), draw_submarine))

    scene_items.sort(key=lambda item: item[0], reverse=True)
    for _, draw_fn in scene_items:
        draw_fn()

    draw_member3_environment()


# ==================================================================
# Camera setup
# ==================================================================
def update_camera_vectors():
    global camera_pos, camera_target, camera_up

    if camera_mode == 0:
        # Third-person follow behind the submarine's current heading
        ang = math.radians(sub_yaw + cam_orbit_angle)
        cx = sub_x + cam_follow_distance * math.sin(ang)
        cy = sub_y - cam_follow_distance * math.cos(ang)
        cz = clamp(sub_z + cam_height_offset, 25.0, 920.0)
        camera_pos = (cx, cy, cz)
        camera_target = (sub_x, sub_y, sub_z)
        camera_up = (0.0, 0.0, 1.0)

    elif camera_mode == 1:
        # Arena overview camera orbiting the abyss center
        ang = math.radians(cam_orbit_angle)
        cx = overview_radius * math.sin(ang)
        cy = -overview_radius * math.cos(ang)
        cz = overview_height
        camera_pos = (cx, cy, cz)
        camera_target = (0.0, 0.0, 210.0)
        camera_up = (0.0, 0.0, 1.0)

    else:
        # First-person cockpit camera (pitches and rolls with the submarine)
        eye = sub_local_to_world(0.0, 62.0, 4.0)
        look = sub_local_to_world(0.0, 220.0, 4.0)
        camera_pos = eye
        camera_target = look
        camera_up = sub_up


def setupCamera():
    update_camera_vectors()

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 6000.0)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(
        camera_pos[0], camera_pos[1], camera_pos[2],
        camera_target[0], camera_target[1], camera_target[2],
        camera_up[0], camera_up[1], camera_up[2],
    )


# ==================================================================
# HUD display
# ==================================================================
def draw_hud():
    mode_names = {
        0: "Third-Person Follow",
        1: "Arena Overview",
        2: "First-Person Cockpit",
    }
    draw_text(15, 768, "Underwater Submarine Expedition | Member 1: Saqlaeen Farhan")
    draw_text(15, 740, f"Position: X={sub_x:.0f}  Y={sub_y:.0f}  Height(Z)={sub_z:.0f}")
    draw_text(15, 712, f"Yaw: {sub_yaw:.0f} deg  |  Pitch: {sub_pitch:.0f} deg  |  Roll: {sub_roll:.0f} deg")
    draw_text(15, 684, f"Camera: {mode_names[camera_mode]} (Right-Click to switch)")

    draw_text(15, 42, "WASD: Move & Steer | Space: Rise | C: Descend | Q/E: Roll Left/Right")
    draw_text(15, 16, "Arrow Keys: Camera Orbit/Height | Right-Click: Camera View | R: Reset")

    # TODO (Member 2): Show Spotlight ON/OFF and Claw carry status here
    # TODO (Member 3): Show deposited_count / total_required_objects & Mission Complete banner here


# ==================================================================
# Input and GLUT loop callbacks
# ==================================================================
def keyboardListener(key, x, y):
    # WASD movement & steering
    if key == b'w' or key == b'W':
        move_submarine_forward(1.0)
    elif key == b's' or key == b'S':
        move_submarine_forward(-1.0)
    elif key == b'a' or key == b'A':
        steer_submarine(1.0)
    elif key == b'd' or key == b'D':
        steer_submarine(-1.0)

    # Vertical rise (Space) and descend (C)
    elif key == b' ':
        move_submarine_vertical(1.0)
    elif key == b'c' or key == b'C':
        move_submarine_vertical(-1.0)

    # Roll left (Q) / right (E)
    elif key == b'q' or key == b'Q':
        roll_submarine(-1.0)
    elif key == b'e' or key == b'E':
        roll_submarine(1.0)

    # Reset submarine to starting state
    elif key == b'r' or key == b'R':
        reset_submarine()

    # TODO (Member 2): Spotlight toggle (L)
    elif key == b'l' or key == b'L':
        pass

    # TODO (Member 2 & Member 3): Claw collect/deposit & count update (F)
    elif key == b'f' or key == b'F':
        pass

    glutPostRedisplay()


def specialKeyListener(key, x, y):
    global cam_orbit_angle, cam_height_offset, overview_height

    # Arrow keys to adjust camera height and orbit angle
    if key == GLUT_KEY_UP:
        if camera_mode == 1:
            overview_height = clamp(overview_height + 25.0, 160.0, 1400.0)
        else:
            cam_height_offset = clamp(cam_height_offset + 15.0, -60.0, 360.0)
    elif key == GLUT_KEY_DOWN:
        if camera_mode == 1:
            overview_height = clamp(overview_height - 25.0, 160.0, 1400.0)
        else:
            cam_height_offset = clamp(cam_height_offset - 15.0, -60.0, 360.0)
    elif key == GLUT_KEY_LEFT:
        cam_orbit_angle = normalize_angle(cam_orbit_angle - 6.0)
    elif key == GLUT_KEY_RIGHT:
        cam_orbit_angle = normalize_angle(cam_orbit_angle + 6.0)

    glutPostRedisplay()


def mouseListener(button, state, x, y):
    global camera_mode
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        camera_mode = (camera_mode + 1) % 3
        glutPostRedisplay()


def idle():
    update_member2_features()
    update_member3_features()
    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)

    setupCamera()
    draw_shapes()
    draw_hud()

    glutSwapBuffers()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"Underwater Submarine Expedition - Member 1")

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()


if __name__ == "__main__":
    main()
