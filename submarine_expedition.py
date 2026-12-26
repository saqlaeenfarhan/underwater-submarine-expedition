from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
fovY = 75
ARENA_HALF_SIZE = 1500
WATER_CEILING = 640.0

quadric = None

sub_x = 0.0
sub_y = -60.0
sub_z = 120.0

sub_right = (1.0, 0.0, 0.0)
sub_forward = (0.0, 1.0, 0.0)
sub_up = (0.0, 0.0, 1.0)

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

camera_pos = (0.0, -340.0, 260.0)
camera_target = (0.0, 0.0, 100.0)
camera_up = (0.0, 0.0, 1.0)

camera_mode = 0
cam_orbit_angle = 0.0
cam_height_offset = 120.0
cam_follow_distance = 250.0
overview_radius = 1560.0
overview_height = 780.0

BASE_POS = (0.0, -820.0, 0.0)

research_objects = [
    {"id": 1, "x": -680.0, "y": 340.0, "z": 90.0, "state": "world", "color": (1.00, 0.42, 0.08)},
    {"id": 2, "x": 660.0, "y": 440.0, "z": 200.0, "state": "world", "color": (1.00, 0.22, 0.22)},
    {"id": 3, "x": -580.0, "y": -400.0, "z": 310.0, "state": "world", "color": (1.00, 0.78, 0.08)},
    {"id": 4, "x": 760.0, "y": -420.0, "z": 430.0, "state": "world", "color": (1.00, 0.52, 0.10)},
    {"id": 5, "x": 0.0, "y": 860.0, "z": 540.0, "state": "world", "color": (1.00, 0.30, 0.16)},
]

abyss_rocks = [
    (-1080.0, -780.0, 82.0, 165.0, (0.08, 0.36, 0.52)),
    (1100.0, -700.0, 88.0, 190.0, (0.10, 0.42, 0.46)),
    (-1140.0, 820.0, 96.0, 225.0, (0.22, 0.22, 0.56)),
    (1110.0, 880.0, 84.0, 180.0, (0.08, 0.34, 0.54)),
    (-360.0, 1080.0, 74.0, 155.0, (0.28, 0.20, 0.48)),
    (480.0, 1050.0, 78.0, 170.0, (0.10, 0.40, 0.48)),
    (-960.0, 50.0, 70.0, 145.0, (0.10, 0.36, 0.52)),
    (980.0, -30.0, 74.0, 160.0, (0.24, 0.22, 0.54)),
]

bio_clusters = [
    (-720.0, -600.0, (0.08, 0.40, 0.50)),
    (750.0, -670.0, (0.24, 0.20, 0.46)),
    (-820.0, 520.0, (0.09, 0.44, 0.42)),
    (800.0, 640.0, (0.20, 0.24, 0.52)),
    (-240.0, 540.0, (0.08, 0.38, 0.52)),
    (360.0, -120.0, (0.10, 0.42, 0.44)),
    (-400.0, 100.0, (0.22, 0.22, 0.48)),
    (200.0, 800.0, (0.09, 0.42, 0.48)),
]

seabed_patches = [
    (-780.0, -300.0, 260.0, 190.0, (0.035, 0.065, 0.130)),
    (660.0, -520.0, 300.0, 210.0, (0.040, 0.072, 0.140)),
    (-480.0, 650.0, 320.0, 220.0, (0.032, 0.060, 0.125)),
    (580.0, 600.0, 280.0, 240.0, (0.038, 0.070, 0.135)),
    (0.0, 100.0, 340.0, 250.0, (0.036, 0.068, 0.132)),
    (-1020.0, 380.0, 230.0, 290.0, (0.030, 0.058, 0.120)),
    (1010.0, 150.0, 250.0, 280.0, (0.034, 0.064, 0.128)),
    (-150.0,-940.0, 290.0, 200.0, (0.038, 0.068, 0.136)),
]

propeller_angle = 0.0
propeller_spin_dir = 1.0
last_move_time = 0.0

port_turn_prop_angle = 0.0
starboard_turn_prop_angle = 0.0
port_turn_dir = 1.0
starboard_turn_dir = -1.0
last_turn_time = 0.0

port_roll_prop_angle = 0.0
starboard_roll_prop_angle = 0.0
port_roll_dir = 1.0
starboard_roll_dir = -1.0
last_roll_time = 0.0

PROPELLER_ACTIVE_WINDOW = 0.35
PROPELLER_SPIN_SPEED = 540.0

spotlight_on = False
SPOTLIGHT_RANGE = 1500.0
SPOTLIGHT_COS_OUTER = math.cos(math.radians(44.0))
SPOTLIGHT_COS_INNER = math.cos(math.radians(18.0))

carried_object_id = None
claw_open_angle = 26.0
claw_pulse_timer = 0.0
CLAW_COLLECT_RADIUS = 140.0
BASE_DEPOSIT_RADIUS = 220.0
BASE_DEPOSIT_MAX_Z = 200.0

BASE_DEPOSIT_SLOTS = [
    (-52.0, -18.0, 28.0),
    (-26.0, 20.0, 28.0),
    (0.0, -18.0, 28.0),
    (26.0, 20.0, 28.0),
    (52.0, -18.0, 28.0),
]

status_message = ""
status_message_until = 0.0

deposited_count = 0
total_required_objects = len(research_objects)
mission_complete = False
mission_pulse_time = 0.0
last_frame_time = time.time()

fish_list = [
    {
        "path": [(-680.0, -180.0, 145.0), (540.0, -180.0, 165.0)],
        "loop": False, "idx": 0, "dir": 1, "x": -680.0, "y": -180.0, "z": 145.0,
        "yaw": -90.0, "speed": 95.0, "size": 1.15, "phase": 0.0,
        "body_color": (1.00, 0.45, 0.14), "fin_color": (1.00, 0.85, 0.28),
    },
    {
        "path": [(720.0, 220.0, 235.0), (-420.0, 310.0, 255.0)],
        "loop": False, "idx": 0, "dir": 1, "x": 720.0, "y": 220.0, "z": 235.0,
        "yaw": 90.0, "speed": 110.0, "size": 1.05, "phase": 1.4,
        "body_color": (0.14, 0.92, 1.00), "fin_color": (0.55, 0.98, 1.00),
    },
    {
        "path": [(-380.0, -520.0, 110.0), (360.0, -520.0, 120.0), (360.0, 120.0, 170.0), (-380.0, 120.0, 140.0)],
        "loop": True, "idx": 0, "dir": 1, "x": -380.0, "y": -520.0, "z": 110.0,
        "yaw": -90.0, "speed": 88.0, "size": 0.95, "phase": 2.3,
        "body_color": (0.98, 0.26, 0.72), "fin_color": (1.00, 0.65, 0.90),
    },
    {
        "path": [(-860.0, 620.0, 340.0), (820.0, 620.0, 370.0)],
        "loop": False, "idx": 0, "dir": 1, "x": -860.0, "y": 620.0, "z": 340.0,
        "yaw": -90.0, "speed": 120.0, "size": 1.25, "phase": 0.7,
        "body_color": (0.20, 0.98, 0.62), "fin_color": (0.68, 1.00, 0.82),
    },
    {
        "path": [(450.0, -740.0, 290.0), (860.0, -200.0, 330.0), (420.0, 480.0, 310.0), (120.0, -140.0, 270.0)],
        "loop": True, "idx": 0, "dir": 1, "x": 450.0, "y": -740.0, "z": 290.0,
        "yaw": 0.0, "speed": 102.0, "size": 1.0, "phase": 3.1,
        "body_color": (1.00, 0.84, 0.16), "fin_color": (1.00, 0.52, 0.12),
    },
    {
        "path": [(-920.0, -40.0, 420.0), (-200.0, 740.0, 460.0)],
        "loop": False, "idx": 0, "dir": 1, "x": -920.0, "y": -40.0, "z": 420.0,
        "yaw": 0.0, "speed": 96.0, "size": 1.1, "phase": 4.2,
        "body_color": (0.66, 0.42, 1.00), "fin_color": (0.86, 0.72, 1.00),
    },
    {
        "path": [(-240.0, 860.0, 195.0), (740.0, 820.0, 215.0)],
        "loop": False, "idx": 0, "dir": 1, "x": -240.0, "y": 860.0, "z": 195.0,
        "yaw": -90.0, "speed": 84.0, "size": 0.9, "phase": 5.0,
        "body_color": (0.18, 0.82, 1.00), "fin_color": (0.95, 0.96, 1.00),
    },
    {
        "path": [(-760.0, -640.0, 490.0), (680.0, -560.0, 510.0)],
        "loop": False, "idx": 0, "dir": 1, "x": -760.0, "y": -640.0, "z": 490.0,
        "yaw": -90.0, "speed": 115.0, "size": 1.18, "phase": 2.9,
        "body_color": (1.00, 0.36, 0.42), "fin_color": (1.00, 0.76, 0.52),
    },
]

BUBBLE_VENTS = [
    (-720.0, -600.0),
    (750.0, -670.0),
    (-820.0, 520.0),
    (800.0, 640.0),
    (-240.0, 540.0),
    (360.0, -120.0),
    (0.0, -720.0),
]

seabed_bubbles = []
for vi, (vx, vy) in enumerate(BUBBLE_VENTS):
    for k in range(4):
        seabed_bubbles.append({
            "base_x": vx + ((k % 2) * 14.0 - 7.0),
            "base_y": vy + ((k // 2) * 14.0 - 7.0),
            "x": vx,
            "y": vy,
            "z": 18.0 + ((vi * 47 + k * 155) % int(WATER_CEILING - 40)),
            "speed": 48.0 + (k * 11.0),
            "radius": 4.2 + (k % 3) * 1.6,
            "wobble_phase": vi * 1.1 + k * 1.7,
        })

sub_bubbles = [
    {"x": sub_x, "y": sub_y - 78.0, "z": sub_z + i * 75.0, "speed": 65.0 + i * 8.0, "radius": 3.4 + (i % 3) * 1.1, "phase": i * 1.3}
    for i in range(6)
]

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
    global sub_right, sub_forward, sub_up
    sub_forward = vec_normalize(sub_forward)
    sub_right = vec_normalize(vec_cross(sub_forward, sub_up))
    sub_up = vec_normalize(vec_cross(sub_right, sub_forward))
    update_euler_from_basis()

def update_euler_from_basis():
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
        yaw_rad = math.atan2(ry, rx)
        roll_rad = 0.0

    sub_yaw = math.degrees(yaw_rad)
    sub_pitch = math.degrees(pitch_rad)
    sub_roll = math.degrees(roll_rad)

def sub_local_to_world(lx, ly, lz):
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

def move_submarine_forward(direction):
    global sub_x, sub_y, sub_z
    global propeller_angle, propeller_spin_dir, last_move_time
    fx, fy, fz = sub_forward
    sub_x = clamp(sub_x + direction * fx * SUB_MOVE_SPEED, -SUB_XY_LIMIT, SUB_XY_LIMIT)
    sub_y = clamp(sub_y + direction * fy * SUB_MOVE_SPEED, -SUB_XY_LIMIT, SUB_XY_LIMIT)
    sub_z = clamp(sub_z + direction * fz * SUB_MOVE_SPEED, SUB_MIN_Z, SUB_MAX_Z)

    propeller_spin_dir = 1.0 if direction >= 0.0 else -1.0
    last_move_time = time.time()
    propeller_angle = (propeller_angle + propeller_spin_dir * 22.0) % 360.0

def steer_submarine(direction):
    global sub_right, sub_forward
    global port_turn_prop_angle, starboard_turn_prop_angle
    global port_turn_dir, starboard_turn_dir, last_turn_time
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

    port_turn_dir = -1.0 if direction > 0.0 else 1.0
    starboard_turn_dir = 1.0 if direction > 0.0 else -1.0
    last_turn_time = time.time()
    port_turn_prop_angle = (port_turn_prop_angle + port_turn_dir * 24.0) % 360.0
    starboard_turn_prop_angle = (starboard_turn_prop_angle + starboard_turn_dir * 24.0) % 360.0

def move_submarine_vertical(direction):
    global sub_z
    global port_roll_prop_angle, starboard_roll_prop_angle
    global port_roll_dir, starboard_roll_dir, last_roll_time
    sub_z = clamp(sub_z + direction * SUB_VERTICAL_SPEED, SUB_MIN_Z, SUB_MAX_Z)

    spin_dir = 1.0 if direction > 0.0 else -1.0
    port_roll_dir = spin_dir
    starboard_roll_dir = spin_dir
    last_roll_time = time.time()
    port_roll_prop_angle = (port_roll_prop_angle + port_roll_dir * 24.0) % 360.0
    starboard_roll_prop_angle = (starboard_roll_prop_angle + starboard_roll_dir * 24.0) % 360.0

def roll_submarine(direction):
    global sub_right, sub_up
    global port_roll_prop_angle, starboard_roll_prop_angle
    global port_roll_dir, starboard_roll_dir, last_roll_time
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

    port_roll_dir = 1.0 if direction > 0.0 else -1.0
    starboard_roll_dir = -1.0 if direction > 0.0 else 1.0
    last_roll_time = time.time()
    port_roll_prop_angle = (port_roll_prop_angle + port_roll_dir * 24.0) % 360.0
    starboard_roll_prop_angle = (starboard_roll_prop_angle + starboard_roll_dir * 24.0) % 360.0

def reset_submarine():
    global sub_x, sub_y, sub_z
    global sub_right, sub_forward, sub_up
    global cam_orbit_angle, cam_height_offset
    global carried_object_id, deposited_count, mission_complete
    sub_x = 0.0
    sub_y = -60.0
    sub_z = 120.0
    sub_right = (1.0, 0.0, 0.0)
    sub_forward = (0.0, 1.0, 0.0)
    sub_up = (0.0, 0.0, 1.0)
    update_euler_from_basis()
    cam_orbit_angle = 0.0
    cam_height_offset = 120.0

    if mission_complete:
        for obj in research_objects:
            obj["state"] = "world"
            obj.pop("deposit_slot", None)
        carried_object_id = None
        deposited_count = 0
        mission_complete = False
        set_status_message("New expedition started! Collect all 5 research objects.")

def set_status_message(msg, duration=3.0):
    global status_message, status_message_until
    status_message = msg
    status_message_until = time.time() + duration

def toggle_spotlight():
    global spotlight_on
    spotlight_on = not spotlight_on
    set_status_message("Spotlight turned ON" if spotlight_on else "Spotlight turned OFF", 2.0)

def compute_light_intensity(wx, wy, wz, base_ambient=0.10):
    sdx = wx - sub_x
    sdy = wy - sub_y
    sdz = wz - sub_z
    sub_dist = math.sqrt(sdx * sdx + sdy * sdy + sdz * sdz)
    hull_glow = max(0.0, 1.0 - sub_dist / 210.0) * 0.18

    spot_boost = 0.0
    if spotlight_on:
        lx, ly, lz = sub_local_to_world(0.0, 54.0, 17.0)
        vx = wx - lx
        vy = wy - ly
        vz = wz - lz
        dist = math.sqrt(vx * vx + vy * vy + vz * vz)
        if 1.0 < dist < SPOTLIGHT_RANGE:
            fx, fy, fz = sub_forward

            cos_ang = (vx * fx + vy * fy + vz * fz) / dist
            if cos_ang > SPOTLIGHT_COS_OUTER:
                ang_factor = clamp(
                    (cos_ang - SPOTLIGHT_COS_OUTER) / (SPOTLIGHT_COS_INNER - SPOTLIGHT_COS_OUTER),
                    0.0,
                    1.0,
                )

                ang_smooth = ang_factor * ang_factor * (3.0 - 2.0 * ang_factor)
                dist_factor = (1.0 - dist / SPOTLIGHT_RANGE) ** 0.78
                spot_boost = ang_smooth * dist_factor * 2.35

    total = clamp(base_ambient + hull_glow + spot_boost, 0.04, 1.85)
    return total, spot_boost

def set_lit_color(r, g, b, wx, wy, wz, base_ambient=0.10):
    light, spot = compute_light_intensity(wx, wy, wz, base_ambient)
    warm = min(0.32, spot * 0.16)
    glColor3f(
        clamp(r * light + warm, 0.0, 1.0),
        clamp(g * light + warm * 0.94, 0.0, 1.0),
        clamp(b * light + warm * 0.65, 0.0, 1.0),
    )

def get_object_by_id(obj_id):
    for obj in research_objects:
        if obj["id"] == obj_id:
            return obj
    return None

def find_nearest_collectible():
    claw_wx, claw_wy, claw_wz = sub_local_to_world(0.0, 52.0, -26.0)
    best_obj = None
    best_dist = CLAW_COLLECT_RADIUS

    for obj in research_objects:
        if obj["state"] != "world":
            continue
        dx = obj["x"] - claw_wx
        dy = obj["y"] - claw_wy
        dz = obj["z"] - claw_wz
        dist_claw = math.sqrt(dx * dx + dy * dy + dz * dz)

        sdx = obj["x"] - sub_x
        sdy = obj["y"] - sub_y
        sdz = obj["z"] - sub_z
        dist_sub = math.sqrt(sdx * sdx + sdy * sdy + sdz * sdz)

        d = min(dist_claw, dist_sub)
        if d <= best_dist:
            best_dist = d
            best_obj = obj

    return best_obj, best_dist

def is_submarine_at_base():
    bx, by, _ = BASE_POS
    dx = sub_x - bx
    dy = sub_y - by
    horiz_dist = math.sqrt(dx * dx + dy * dy)
    return horiz_dist <= BASE_DEPOSIT_RADIUS and sub_z <= BASE_DEPOSIT_MAX_Z

def use_claw():
    global carried_object_id, claw_pulse_timer
    claw_pulse_timer = 0.25

    if carried_object_id is None:
        target, _ = find_nearest_collectible()
        if target is not None:
            target["state"] = "carried"
            carried_object_id = target["id"]
            set_status_message(f"Collected Research Object #{target['id']}! Return to the Research Base.")
        else:
            set_status_message("No research object in claw range. Move closer and press F.", 2.2)
    else:
        if is_submarine_at_base():
            carried = get_object_by_id(carried_object_id)
            if carried is not None:
                carried["state"] = "deposited"
                carried["deposit_slot"] = deposited_count
                carried_object_id = None
                on_object_deposited(carried["id"])
        else:
            set_status_message("Move over the cyan Research Base pad and press F to deposit.", 2.5)

def on_object_deposited(obj_id):
    global deposited_count, mission_complete
    deposited_count += 1
    if deposited_count >= total_required_objects:
        mission_complete = True
        set_status_message("MISSION COMPLETE! All research objects returned to base!", 6.0)
    else:
        remaining = total_required_objects - deposited_count
        set_status_message(f"Deposited Object #{obj_id}! ({deposited_count}/{total_required_objects}) - {remaining} left.")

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

def floor_vertex_color(wx, wy):
    light, spot = compute_light_intensity(wx, wy, 0.0, base_ambient=0.06)
    warm = min(0.30, spot * 0.16)
    return (
        clamp(0.12 * light + warm, 0.0, 1.0),
        clamp(0.22 * light + warm * 0.95, 0.0, 1.0),
        clamp(0.34 * light + warm * 0.65, 0.0, 1.0),
    )

def draw_ocean_floor():
    divs = 24
    step = (2.0 * ARENA_HALF_SIZE) / divs
    verts = []
    for row in range(divs + 1):
        vy = -ARENA_HALF_SIZE + row * step
        row_pts = []
        for col in range(divs + 1):
            vx = -ARENA_HALF_SIZE + col * step
            row_pts.append((vx, vy, floor_vertex_color(vx, vy)))
        verts.append(row_pts)

    glBegin(GL_QUADS)
    for row in range(divs):
        for col in range(divs):
            x0, y0, c0 = verts[row][col]
            x1, y1, c1 = verts[row][col + 1]
            x2, y2, c2 = verts[row + 1][col + 1]
            x3, y3, c3 = verts[row + 1][col]

            glColor3f(c0[0], c0[1], c0[2])
            glVertex3f(x0, y0, 0.0)
            glColor3f(c1[0], c1[1], c1[2])
            glVertex3f(x1, y1, 0.0)
            glColor3f(c2[0], c2[1], c2[2])
            glVertex3f(x2, y2, 0.0)
            glColor3f(c3[0], c3[1], c3[2])
            glVertex3f(x3, y3, 0.0)
    glEnd()

    q = get_quadric()
    for px, py, rx, ry, col in seabed_patches:
        glPushMatrix()
        glTranslatef(px, py, 0.8)
        glScalef(rx, ry, 2.0)
        set_lit_color(col[0] * 3.6, col[1] * 3.8, col[2] * 3.6, px, py, 2.0, base_ambient=0.12)
        gluSphere(q, 1.0, 14, 4)
        glPopMatrix()

def wall_vertex_color(wx, wy, wz, base_col):
    light, spot = compute_light_intensity(wx, wy, wz, base_ambient=0.18)
    warm = min(0.28, spot * 0.14)
    return (
        clamp(base_col[0] * light + warm, 0.0, 1.0),
        clamp(base_col[1] * light + warm * 0.94, 0.0, 1.0),
        clamp(base_col[2] * light + warm * 0.68, 0.0, 1.0),
    )

def draw_wall_plane(p0, p1, z_levels, base_colors):
    h_divs = 16
    x_start, y_start = p0
    x_end, y_end = p1
    dx = (x_end - x_start) / h_divs
    dy = (y_end - y_start) / h_divs

    for b in range(len(z_levels) - 1):
        z0 = z_levels[b]
        z1 = z_levels[b + 1]
        bc0 = base_colors[b]
        bc1 = base_colors[b + 1]
        for i in range(h_divs):
            xa = x_start + i * dx
            ya = y_start + i * dy
            xb = xa + dx
            yb = ya + dy

            c0 = wall_vertex_color(xa, ya, z0, bc0)
            c1 = wall_vertex_color(xb, yb, z0, bc0)
            c2 = wall_vertex_color(xb, yb, z1, bc1)
            c3 = wall_vertex_color(xa, ya, z1, bc1)

            glColor3f(c0[0], c0[1], c0[2])
            glVertex3f(xa, ya, z0)
            glColor3f(c1[0], c1[1], c1[2])
            glVertex3f(xb, yb, z0)
            glColor3f(c2[0], c2[1], c2[2])
            glVertex3f(xb, yb, z1)
            glColor3f(c3[0], c3[1], c3[2])
            glVertex3f(xa, ya, z1)

def draw_abyss_walls():
    cam_x, cam_y, _ = camera_pos
    z_levels = [0.0, 215.0, 430.0, WATER_CEILING]
    base_colors = [
        (0.05, 0.09, 0.20),
        (0.07, 0.13, 0.27),
        (0.09, 0.17, 0.34),
        (0.11, 0.21, 0.40),
    ]

    glBegin(GL_QUADS)
    if cam_y < ARENA_HALF_SIZE:
        draw_wall_plane((-ARENA_HALF_SIZE, ARENA_HALF_SIZE), (ARENA_HALF_SIZE, ARENA_HALF_SIZE), z_levels, base_colors)
    if cam_y > -ARENA_HALF_SIZE:
        draw_wall_plane((-ARENA_HALF_SIZE, -ARENA_HALF_SIZE), (ARENA_HALF_SIZE, -ARENA_HALF_SIZE), z_levels, base_colors)
    if cam_x < ARENA_HALF_SIZE:
        draw_wall_plane((ARENA_HALF_SIZE, -ARENA_HALF_SIZE), (ARENA_HALF_SIZE, ARENA_HALF_SIZE), z_levels, base_colors)
    if cam_x > -ARENA_HALF_SIZE:
        draw_wall_plane((-ARENA_HALF_SIZE, -ARENA_HALF_SIZE), (-ARENA_HALF_SIZE, ARENA_HALF_SIZE), z_levels, base_colors)
    glEnd()

def draw_submarine_shadow():
    height_factor = clamp(1.0 - (sub_z / 760.0), 0.38, 1.0)
    half_w = 24.0 * height_factor
    half_l = 52.0 * height_factor

    glPushMatrix()
    glTranslatef(sub_x, sub_y, 3.0)
    glRotatef(sub_yaw, 0.0, 0.0, 1.0)
    glColor3f(0.01, 0.02, 0.05)
    glBegin(GL_QUADS)
    glVertex3f(-half_w, -half_l, 0.0)
    glVertex3f(half_w, -half_l, 0.0)
    glVertex3f(half_w, half_l, 0.0)
    glVertex3f(-half_w, half_l, 0.0)
    glEnd()
    glPopMatrix()

def draw_research_base():
    bx, by, bz = BASE_POS
    q = get_quadric()

    if mission_complete:
        pulse = 0.5 + 0.5 * math.sin(mission_pulse_time * 4.5)
        pad_col = (0.18 + 0.72 * pulse, 0.92, 0.35 + 0.15 * pulse)
        beacon_col = (1.0, 0.88, 0.18)
    else:
        pad_col = (0.05, 0.82, 0.92)
        beacon_col = (0.15, 0.98, 1.0)

    glPushMatrix()
    glTranslatef(bx, by, bz)

    glPushMatrix()
    glTranslatef(0.0, 0.0, 6.0)
    glScalef(2.4, 1.8, 0.16)
    glColor3f(0.14, 0.18, 0.25)
    glutSolidCube(80.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 0.0, 13.0)
    glScalef(1.5, 1.1, 0.06)
    glColor3f(pad_col[0], pad_col[1], pad_col[2])
    glutSolidCube(80.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 0.0, 15.5)
    glScalef(0.95, 0.70, 0.04)
    glColor3f(0.04, 0.14, 0.24)
    glutSolidCube(80.0)
    glPopMatrix()

    corners = [(-82.0, -58.0), (82.0, -58.0), (-82.0, 58.0), (82.0, 58.0)]
    for cx, cy in corners:
        glPushMatrix()
        glTranslatef(cx, cy, 12.0)
        glColor3f(0.26, 0.32, 0.42)
        gluCylinder(q, 5.0, 4.0, 36.0, 8, 4)
        glTranslatef(0.0, 0.0, 38.0)
        glColor3f(beacon_col[0], beacon_col[1], beacon_col[2])
        gluSphere(q, 7.5, 10, 8)
        glPopMatrix()

    for obj in research_objects:
        if obj["state"] == "deposited":
            slot_idx = obj.get("deposit_slot", 0) % len(BASE_DEPOSIT_SLOTS)
            sx, sy, sz = BASE_DEPOSIT_SLOTS[slot_idx]
            glPushMatrix()
            glTranslatef(sx, sy, sz + 4.0)
            draw_research_pod_model(obj["color"], scale=0.68, spin_angle=0.0, blink_on=True)
            glPopMatrix()

    glPopMatrix()

def draw_abyss_rock(rock):
    rx, ry, radius, height, glow = rock
    q = get_quadric()
    mid_z = height * 0.55

    glPushMatrix()
    glTranslatef(rx, ry, 0.0)

    set_lit_color(0.16, 0.22, 0.34, rx, ry, mid_z, base_ambient=0.14)
    gluCylinder(q, radius, radius * 0.30, height, 10, 6)

    glTranslatef(0.0, 0.0, height * 0.88)
    set_lit_color(0.22, 0.28, 0.42, rx, ry, height, base_ambient=0.14)
    gluSphere(q, radius * 0.38, 10, 8)

    glTranslatef(0.0, 0.0, radius * 0.32)
    set_lit_color(glow[0] * 1.4, glow[1] * 1.4, glow[2] * 1.4, rx, ry, height + 20.0, base_ambient=0.20)
    gluCylinder(q, 7.0, 1.0, 22.0, 6, 2)

    glPopMatrix()

def draw_bio_cluster(cluster):
    cx, cy, glow = cluster
    q = get_quadric()

    glPushMatrix()
    glTranslatef(cx, cy, 0.0)

    set_lit_color(0.14, 0.19, 0.30, cx, cy, 10.0, base_ambient=0.14)
    gluSphere(q, 18.0, 10, 8)

    stalks = [
        (0.0, 0.0, 0.0, 32.0),
        (8.0, 4.0, 22.0, 24.0),
        (-7.0, -5.0, -25.0, 26.0),
    ]
    for sx, sy, tilt, length in stalks:
        glPushMatrix()
        glTranslatef(sx, sy, 8.0)
        glRotatef(tilt, 0.0, 1.0, 0.0)
        set_lit_color(glow[0] * 1.1, glow[1] * 1.1, glow[2] * 1.2, cx, cy, 24.0, base_ambient=0.18)
        gluCylinder(q, 3.8, 1.8, length, 8, 3)
        glTranslatef(0.0, 0.0, length)
        set_lit_color(glow[0] * 1.5, glow[1] * 1.5, glow[2] * 1.5, cx, cy, 38.0, base_ambient=0.22)
        gluSphere(q, 5.2, 8, 8)
        glPopMatrix()

    glPopMatrix()

def draw_research_pod_model(core_color, scale=1.0, spin_angle=0.0, blink_on=True, light_level=1.0):
    q = get_quadric()
    r, g, b = core_color
    k = clamp(light_level, 0.14, 1.25)
    beacon_k = clamp(max(0.42, light_level), 0.42, 1.25)

    glPushMatrix()
    glScalef(scale, scale, scale)
    glRotatef(spin_angle, 0.0, 0.0, 1.0)

    glPushMatrix()
    glTranslatef(0.0, 0.0, -14.0)
    glRotatef(180.0, 1.0, 0.0, 0.0)
    glColor3f(min(1.0, 0.75 * k), min(1.0, 0.80 * k), min(1.0, 0.86 * k))
    gluCylinder(q, 3.2, 0.8, 14.0, 8, 2)
    glPopMatrix()

    glPushMatrix()
    glRotatef(45.0, 0.0, 0.0, 1.0)
    glColor3f(min(1.0, r * k), min(1.0, g * k), min(1.0, b * k))
    glutSolidCube(22.0)
    glPopMatrix()

    glPushMatrix()
    glScalef(1.55, 0.32, 0.32)
    glColor3f(min(1.0, 0.92 * k), min(1.0, 0.95 * k), min(1.0, 0.98 * k))
    glutSolidCube(22.0)
    glPopMatrix()

    glPushMatrix()
    glScalef(0.32, 1.55, 0.32)
    glColor3f(min(1.0, 0.92 * k), min(1.0, 0.95 * k), min(1.0, 0.98 * k))
    glutSolidCube(22.0)
    glPopMatrix()

    for cap_z in (-13.0, 13.0):
        glPushMatrix()
        glTranslatef(0.0, 0.0, cap_z)
        glScalef(1.15, 1.15, 0.22)
        glColor3f(min(1.0, 0.84 * k), min(1.0, 0.88 * k), min(1.0, 0.94 * k))
        glutSolidCube(20.0)
        glPopMatrix()

    for fx, fy in ((20.0, 0.0), (-20.0, 0.0), (0.0, 20.0), (0.0, -20.0)):
        glPushMatrix()
        glTranslatef(fx, fy, 0.0)
        glColor3f(min(1.0, 1.0 * k), min(1.0, 0.95 * k), min(1.0, 0.85 * k))
        glutSolidCube(6.0)
        glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 0.0, 15.0)
    glColor3f(min(1.0, 0.82 * k), min(1.0, 0.86 * k), min(1.0, 0.92 * k))
    gluCylinder(q, 2.6, 1.2, 18.0, 8, 2)
    glTranslatef(0.0, 0.0, 19.0)
    if blink_on:
        glColor3f(min(1.0, 1.0 * beacon_k), min(1.0, 0.18 * beacon_k), min(1.0, 0.18 * beacon_k))
        gluSphere(q, 5.8, 10, 8)
    else:
        glColor3f(min(1.0, 1.0 * beacon_k), min(1.0, 0.98 * beacon_k), min(1.0, 0.90 * beacon_k))
        gluSphere(q, 4.2, 10, 8)
    glPopMatrix()

    glPopMatrix()

def draw_research_object(obj):
    if obj["state"] != "world":
        return

    ox, oy, oz = obj["x"], obj["y"], obj["z"]
    bob = math.sin(mission_pulse_time * 2.4 + obj["id"] * 1.3) * 8.0
    spin = (mission_pulse_time * 55.0 + obj["id"] * 60.0) % 360.0
    blink_on = int(mission_pulse_time * 3.0 + obj["id"]) % 2 == 0
    light_level, _ = compute_light_intensity(ox, oy, oz + bob, base_ambient=0.16)

    glPushMatrix()
    glTranslatef(ox, oy, oz + bob)
    draw_research_pod_model(obj["color"], scale=1.05, spin_angle=spin, blink_on=blink_on, light_level=light_level)
    glPopMatrix()

def draw_sub_tail_cone():
    q = get_quadric()
    glPushMatrix()
    glTranslatef(0.0, -42.0, 0.0)
    glRotatef(90.0, 1.0, 0.0, 0.0)
    glColor3f(0.88, 0.68, 0.06)
    gluCylinder(q, 21.0, 6.0, 30.0, 16, 6)
    glPopMatrix()

def draw_sub_hull():
    q = get_quadric()

    glPushMatrix()
    glTranslatef(0.0, -42.0, 0.0)
    glRotatef(-90.0, 1.0, 0.0, 0.0)
    glColor3f(0.98, 0.80, 0.10)
    gluCylinder(q, 21.0, 21.0, 84.0, 18, 8)
    glPopMatrix()

    for band_y in (-20.0, 18.0):
        glPushMatrix()
        glTranslatef(0.0, band_y, 0.0)
        glRotatef(-90.0, 1.0, 0.0, 0.0)
        glColor3f(0.08, 0.14, 0.26)
        gluCylinder(q, 21.6, 21.6, 7.5, 18, 2)
        glPopMatrix()

def draw_sub_nose():
    q = get_quadric()
    glPushMatrix()
    glTranslatef(0.0, 42.0, 0.0)
    glScalef(1.0, 1.15, 1.0)
    glColor3f(1.0, 0.82, 0.12)
    gluSphere(q, 21.0, 16, 12)
    glPopMatrix()

def draw_sub_viewport():
    q = get_quadric()

    glPushMatrix()
    glTranslatef(0.0, 56.0, 2.0)
    glScalef(1.0, 0.45, 0.92)
    glColor3f(0.08, 0.14, 0.26)
    gluSphere(q, 14.5, 14, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 60.0, 2.0)
    glScalef(0.92, 0.50, 0.82)
    glColor3f(0.32, 0.95, 1.0)
    gluSphere(q, 12.5, 14, 10)
    glPopMatrix()

def draw_sub_tower():
    q = get_quadric()

    glPushMatrix()
    glTranslatef(0.0, 6.0, 27.0)
    glScalef(0.55, 1.35, 1.05)
    glColor3f(0.10, 0.18, 0.34)
    glutSolidCube(24.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 6.0, 39.5)
    glScalef(0.58, 1.38, 0.18)
    glColor3f(0.98, 0.78, 0.10)
    glutSolidCube(24.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 22.5, 31.0)
    glScalef(0.42, 0.12, 0.28)
    glColor3f(0.35, 0.96, 1.0)
    glutSolidCube(20.0)
    glPopMatrix()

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

def draw_turn_thruster(side_sign, prop_angle):
    q = get_quadric()
    tx = side_sign * 30.0
    glPushMatrix()
    glTranslatef(tx, 2.0, -9.5)

    glPushMatrix()
    glTranslatef(0.0, -8.0, 0.0)
    glRotatef(-90.0, 1.0, 0.0, 0.0)
    glColor3f(0.14, 0.22, 0.36)
    gluCylinder(q, 5.8, 5.2, 16.0, 12, 3)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, -9.0, 0.0)
    glRotatef(prop_angle, 0.0, 1.0, 0.0)
    glColor3f(0.76, 0.82, 0.88)
    gluSphere(q, 2.8, 8, 6)

    glPushMatrix()
    glScalef(1.10, 0.12, 0.28)
    glColor3f(0.98, 0.80, 0.16)
    glutSolidCube(9.5)
    glPopMatrix()

    glPushMatrix()
    glScalef(0.28, 0.12, 1.10)
    glColor3f(0.92, 0.96, 1.0)
    glutSolidCube(9.5)
    glPopMatrix()
    glPopMatrix()

    glPopMatrix()

def draw_roll_thruster(side_sign, prop_angle):
    q = get_quadric()
    tx = side_sign * 37.0
    glPushMatrix()
    glTranslatef(tx, 6.0, -1.5)

    glPushMatrix()
    glTranslatef(0.0, 0.0, -4.0)
    glColor3f(0.16, 0.25, 0.40)
    gluCylinder(q, 7.2, 7.2, 8.0, 14, 2)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 0.0, 3.6)
    glRotatef(prop_angle, 0.0, 0.0, 1.0)
    glColor3f(0.78, 0.84, 0.90)
    gluSphere(q, 2.4, 8, 6)

    glPushMatrix()
    glScalef(1.22, 0.24, 0.12)
    glColor3f(0.98, 0.80, 0.16)
    glutSolidCube(10.5)
    glPopMatrix()

    glPushMatrix()
    glScalef(0.24, 1.22, 0.12)
    glColor3f(0.88, 0.96, 1.0)
    glutSolidCube(10.5)
    glPopMatrix()
    glPopMatrix()

    glPopMatrix()

def draw_port_fin():
    glPushMatrix()
    glTranslatef(-29.0, 6.0, -2.0)
    glScalef(1.5, 0.65, 0.16)
    glColor3f(0.10, 0.18, 0.34)
    glutSolidCube(20.0)
    glPopMatrix()

    draw_turn_thruster(-1.0, port_turn_prop_angle)
    draw_roll_thruster(-1.0, port_roll_prop_angle)

    glPushMatrix()
    glTranslatef(-47.0, 6.0, -2.0)
    glColor3f(1.0, 0.18, 0.18)
    gluSphere(get_quadric(), 4.2, 8, 8)
    glPopMatrix()

def draw_starboard_fin():
    glPushMatrix()
    glTranslatef(29.0, 6.0, -2.0)
    glScalef(1.5, 0.65, 0.16)
    glColor3f(0.10, 0.18, 0.34)
    glutSolidCube(20.0)
    glPopMatrix()

    draw_turn_thruster(1.0, starboard_turn_prop_angle)
    draw_roll_thruster(1.0, starboard_roll_prop_angle)

    glPushMatrix()
    glTranslatef(47.0, 6.0, -2.0)
    glColor3f(0.15, 0.96, 0.32)
    gluSphere(get_quadric(), 4.2, 8, 8)
    glPopMatrix()

def draw_sub_keel():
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

def draw_spotlight_lamp():
    q = get_quadric()
    glPushMatrix()
    glTranslatef(0.0, 44.0, 17.0)
    glRotatef(-90.0, 1.0, 0.0, 0.0)
    glColor3f(0.12, 0.18, 0.30)
    gluCylinder(q, 4.5, 6.2, 10.0, 10, 2)
    glTranslatef(0.0, 0.0, 10.0)
    if spotlight_on:
        glColor3f(1.0, 0.98, 0.78)
    else:
        glColor3f(0.30, 0.32, 0.28)
    gluSphere(q, 4.8, 8, 8)
    glPopMatrix()

def draw_spotlight_flare():
    if not spotlight_on:
        return
    q = get_quadric()
    glPushMatrix()
    glTranslatef(0.0, 54.0, 17.0)
    glRotatef(-90.0, 1.0, 0.0, 0.0)
    glColor3f(1.0, 0.97, 0.72)
    gluCylinder(q, 4.4, 9.5, 22.0, 12, 2)
    glPopMatrix()

def draw_claw_and_cargo():
    q = get_quadric()

    glPushMatrix()
    glTranslatef(0.0, 38.0, -23.0)
    glRotatef(-72.0, 1.0, 0.0, 0.0)
    glColor3f(0.55, 0.62, 0.70)
    gluCylinder(q, 3.2, 2.6, 18.0, 8, 3)

    glTranslatef(0.0, 0.0, 18.0)
    glColor3f(0.86, 0.68, 0.12)
    gluSphere(q, 4.2, 8, 8)

    for side in (-1.0, 1.0):
        glPushMatrix()
        glRotatef(side * claw_open_angle, 0.0, 1.0, 0.0)
        glTranslatef(side * 4.5, 0.0, 6.0)
        glScalef(0.28, 0.30, 1.15)
        glColor3f(0.78, 0.84, 0.90)
        glutSolidCube(12.0)
        glPopMatrix()

    glPopMatrix()

    if carried_object_id is not None:
        carried = get_object_by_id(carried_object_id)
        if carried is not None:
            blink_on = int(mission_pulse_time * 3.0) % 2 == 0
            glPushMatrix()
            glTranslatef(0.0, 62.0, -30.0)
            draw_research_pod_model(carried["color"], scale=0.68, spin_angle=0.0, blink_on=blink_on)
            glPopMatrix()

def draw_tail_propeller():
    q = get_quadric()

    glPushMatrix()
    glTranslatef(0.0, -64.0, 0.0)
    glScalef(0.15, 0.75, 1.9)
    glColor3f(0.10, 0.18, 0.34)
    glutSolidCube(20.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, -64.0, 0.0)
    glScalef(1.8, 0.70, 0.15)
    glColor3f(0.10, 0.18, 0.34)
    glutSolidCube(20.0)
    glPopMatrix()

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

def draw_submarine():
    glPushMatrix()
    glTranslatef(sub_x, sub_y, sub_z)
    glRotatef(sub_yaw, 0.0, 0.0, 1.0)
    glRotatef(sub_pitch, 1.0, 0.0, 0.0)
    glRotatef(sub_roll, 0.0, 1.0, 0.0)

    parts = [
        ((0.0, -76.0, 0.0), draw_tail_propeller),
        ((0.0, -56.0, 0.0), draw_sub_tail_cone),
        ((0.0, 0.0, 0.0), draw_sub_hull),
        ((0.0, 46.0, 0.0), draw_sub_nose),
        ((0.0, 60.0, 2.0), draw_sub_viewport),
        ((0.0, 8.0, 36.0), draw_sub_tower),
        ((-34.0, 6.0, -2.0), draw_port_fin),
        ((34.0, 6.0, -2.0), draw_starboard_fin),
        ((0.0, 12.0, -23.0), draw_sub_keel),
        ((0.0, 54.0, -27.0), draw_claw_and_cargo),
        ((0.0, 48.0, 17.0), draw_spotlight_lamp),
    ]
    if spotlight_on:
        parts.append(((0.0, 155.0, 17.0), draw_spotlight_flare))

    sortable = []
    for (lx, ly, lz), draw_fn in parts:
        wx, wy, wz = sub_local_to_world(lx, ly, lz)
        sortable.append((dist_sq_to_camera(wx, wy, wz), draw_fn))
    sortable.sort(key=lambda item: item[0], reverse=True)

    for _, draw_fn in sortable:
        draw_fn()

    glPopMatrix()

def update_sub_systems(dt, now):
    global propeller_angle, claw_open_angle, claw_pulse_timer
    global port_turn_prop_angle, starboard_turn_prop_angle
    global port_roll_prop_angle, starboard_roll_prop_angle

    if (now - last_move_time) < PROPELLER_ACTIVE_WINDOW:
        propeller_angle = (propeller_angle + propeller_spin_dir * PROPELLER_SPIN_SPEED * dt) % 360.0

    if (now - last_turn_time) < PROPELLER_ACTIVE_WINDOW:
        port_turn_prop_angle = (port_turn_prop_angle + port_turn_dir * PROPELLER_SPIN_SPEED * dt) % 360.0
        starboard_turn_prop_angle = (starboard_turn_prop_angle + starboard_turn_dir * PROPELLER_SPIN_SPEED * dt) % 360.0

    if (now - last_roll_time) < PROPELLER_ACTIVE_WINDOW:
        port_roll_prop_angle = (port_roll_prop_angle + port_roll_dir * PROPELLER_SPIN_SPEED * dt) % 360.0
        starboard_roll_prop_angle = (starboard_roll_prop_angle + starboard_roll_dir * PROPELLER_SPIN_SPEED * dt) % 360.0

    if claw_pulse_timer > 0.0:
        claw_pulse_timer = max(0.0, claw_pulse_timer - dt)
        claw_open_angle = 8.0
    elif carried_object_id is not None:
        claw_open_angle = 11.0
    else:
        claw_open_angle = 26.0

def update_world_life(dt):
    global mission_pulse_time
    mission_pulse_time += dt

    for fish in fish_list:
        path = fish["path"]
        next_idx = fish["idx"] + fish["dir"]
        if fish["loop"]:
            next_idx = next_idx % len(path)
        else:
            if next_idx >= len(path):
                fish["dir"] = -1
                next_idx = len(path) - 2
            elif next_idx < 0:
                fish["dir"] = 1
                next_idx = 1

        tx, ty, tz = path[next_idx]
        dx = tx - fish["x"]
        dy = ty - fish["y"]
        dz = tz - fish["z"]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)

        step = fish["speed"] * dt
        if dist <= step or dist < 1e-4:
            fish["x"], fish["y"], fish["z"] = tx, ty, tz
            fish["idx"] = next_idx
        else:
            vx = dx / dist
            vy = dy / dist
            vz = dz / dist
            fish["x"] += vx * step
            fish["y"] += vy * step
            fish["z"] += vz * step
            fish["yaw"] = math.degrees(math.atan2(-vx, vy))

        fish["phase"] = (fish["phase"] + dt * 7.5) % (2.0 * math.pi)

    for b in seabed_bubbles:
        b["z"] += b["speed"] * dt
        b["wobble_phase"] += dt * 2.4
        if b["z"] >= WATER_CEILING - 12.0:
            b["z"] = 14.0
        b["x"] = b["base_x"] + math.sin(b["wobble_phase"]) * 12.0
        b["y"] = b["base_y"] + math.cos(b["wobble_phase"] * 0.8) * 10.0

    tail_x, tail_y, tail_z = sub_local_to_world(0.0, -78.0, 0.0)
    for b in sub_bubbles:
        b["z"] += b["speed"] * dt
        b["phase"] += dt * 3.0
        b["x"] += math.sin(b["phase"]) * 8.0 * dt
        if b["z"] >= WATER_CEILING - 10.0 or b["z"] < 5.0:
            b["x"] = tail_x + math.sin(b["phase"]) * 8.0
            b["y"] = tail_y + math.cos(b["phase"]) * 8.0
            b["z"] = clamp(tail_z, 16.0, WATER_CEILING - 20.0)

def draw_fish(fish):
    q = get_quadric()
    s = fish["size"]
    bc = fish["body_color"]
    fc = fish["fin_color"]
    fx, fy, fz = fish["x"], fish["y"], fish["z"]
    wag = math.sin(fish["phase"]) * 24.0

    glPushMatrix()
    glTranslatef(fx, fy, fz)
    glRotatef(fish["yaw"], 0.0, 0.0, 1.0)
    glScalef(s, s, s)

    glPushMatrix()
    glTranslatef(0.0, -18.0, 0.0)
    glRotatef(wag, 0.0, 0.0, 1.0)
    glRotatef(90.0, 1.0, 0.0, 0.0)
    set_lit_color(fc[0], fc[1], fc[2], fx, fy, fz, base_ambient=0.16)
    gluCylinder(q, 2.5, 11.0, 15.0, 8, 2)
    glPopMatrix()

    glPushMatrix()
    glScalef(0.46, 1.35, 0.72)
    set_lit_color(bc[0], bc[1], bc[2], fx, fy, fz, base_ambient=0.16)
    gluSphere(q, 15.0, 12, 10)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, -2.0, 12.0)
    glScalef(0.12, 0.95, 0.55)
    set_lit_color(fc[0], fc[1], fc[2], fx, fy, fz, base_ambient=0.16)
    glutSolidCube(12.0)
    glPopMatrix()

    for side in (-1.0, 1.0):
        glPushMatrix()
        glTranslatef(side * 8.0, 3.0, -2.0)
        glRotatef(side * 25.0, 0.0, 1.0, 0.0)
        glScalef(0.65, 0.45, 0.12)
        set_lit_color(fc[0], fc[1], fc[2], fx, fy, fz, base_ambient=0.16)
        glutSolidCube(10.0)
        glPopMatrix()

    for side in (-1.0, 1.0):
        glPushMatrix()
        glTranslatef(side * 5.2, 13.0, 2.5)
        glColor3f(0.04, 0.04, 0.06)
        gluSphere(q, 2.0, 6, 6)
        glPopMatrix()

    glPopMatrix()

def draw_bubble(bx, by, bz, radius):
    q = get_quadric()
    glPushMatrix()
    glTranslatef(bx, by, bz)
    set_lit_color(0.68, 0.94, 1.0, bx, by, bz, base_ambient=0.22)
    gluSphere(q, radius, 8, 6)
    glPopMatrix()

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

    for obj in research_objects:
        if obj["state"] == "world":
            scene_items.append((
                dist_sq_to_camera(obj["x"], obj["y"], obj["z"]),
                lambda o=obj: draw_research_object(o),
            ))

    for fish in fish_list:
        scene_items.append((
            dist_sq_to_camera(fish["x"], fish["y"], fish["z"]),
            lambda f=fish: draw_fish(f),
        ))

    for b in seabed_bubbles:
        scene_items.append((
            dist_sq_to_camera(b["x"], b["y"], b["z"]),
            lambda bx=b["x"], by=b["y"], bz=b["z"], br=b["radius"]: draw_bubble(bx, by, bz, br),
        ))
    for b in sub_bubbles:
        scene_items.append((
            dist_sq_to_camera(b["x"], b["y"], b["z"]),
            lambda bx=b["x"], by=b["y"], bz=b["z"], br=b["radius"]: draw_bubble(bx, by, bz, br),
        ))

    if camera_mode != 2:
        scene_items.append((dist_sq_to_camera(sub_x, sub_y, sub_z), draw_submarine))

    scene_items.sort(key=lambda item: item[0], reverse=True)
    for _, draw_fn in scene_items:
        draw_fn()

def update_camera_vectors():
    global camera_pos, camera_target, camera_up

    if camera_mode == 0:
        ang = math.radians(sub_yaw + cam_orbit_angle)
        cx = sub_x + cam_follow_distance * math.sin(ang)
        cy = sub_y - cam_follow_distance * math.cos(ang)
        cz = clamp(sub_z + cam_height_offset, 25.0, 920.0)
        camera_pos = (cx, cy, cz)
        camera_target = (sub_x, sub_y, sub_z)
        camera_up = (0.0, 0.0, 1.0)

    elif camera_mode == 1:
        ang = math.radians(cam_orbit_angle)
        cx = overview_radius * math.sin(ang)
        cy = -overview_radius * math.cos(ang)
        cz = overview_height
        camera_pos = (cx, cy, cz)
        camera_target = (0.0, 0.0, 210.0)
        camera_up = (0.0, 0.0, 1.0)

    else:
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

def draw_progress_bar(x, y, width, height):
    ratio = clamp(float(deposited_count) / float(total_required_objects), 0.0, 1.0) if total_required_objects > 0 else 0.0
    fill_w = width * ratio
    border = 2.0

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glBegin(GL_QUADS)

    if mission_complete:
        glColor3f(1.0, 0.88, 0.20)
    else:
        glColor3f(0.22, 0.72, 0.88)
    glVertex3f(x - border, y - border, 0.0)
    glVertex3f(x + width + border, y - border, 0.0)
    glVertex3f(x + width + border, y + height + border, 0.0)
    glVertex3f(x - border, y + height + border, 0.0)

    glColor3f(0.05, 0.12, 0.22)
    glVertex3f(x, y, 0.0)
    glVertex3f(x + width, y, 0.0)
    glVertex3f(x + width, y + height, 0.0)
    glVertex3f(x, y + height, 0.0)

    if carried_object_id is not None and deposited_count < total_required_objects:
        seg_w = width / float(total_required_objects)
        px0 = x + deposited_count * seg_w
        px1 = px0 + seg_w
        pulse = 0.65 + 0.35 * math.sin(mission_pulse_time * 5.0)
        glColor3f(0.92 * pulse, 0.60 * pulse, 0.14 * pulse)
        glVertex3f(px0, y, 0.0)
        glVertex3f(px1, y, 0.0)
        glVertex3f(px1, y + height, 0.0)
        glVertex3f(px0, y + height, 0.0)

    if fill_w > 0.0:
        if mission_complete:
            pulse = 0.5 + 0.5 * math.sin(mission_pulse_time * 4.5)
            glColor3f(0.25 + 0.75 * pulse, 0.92, 0.30 + 0.15 * pulse)
        else:
            glColor3f(0.14, 0.86, 0.76)
        glVertex3f(x, y, 0.0)
        glVertex3f(x + fill_w, y, 0.0)
        glVertex3f(x + fill_w, y + height, 0.0)
        glVertex3f(x, y + height, 0.0)

        glColor3f(0.55, 0.98, 0.92)
        glVertex3f(x, y + height - 4.0, 0.0)
        glVertex3f(x + fill_w, y + height - 4.0, 0.0)
        glVertex3f(x + fill_w, y + height, 0.0)
        glVertex3f(x, y + height, 0.0)

    if total_required_objects > 1:
        seg_w = width / float(total_required_objects)
        glColor3f(0.03, 0.08, 0.16)
        for i in range(1, total_required_objects):
            dx = x + i * seg_w
            glVertex3f(dx - 1.0, y, 0.0)
            glVertex3f(dx + 1.0, y, 0.0)
            glVertex3f(dx + 1.0, y + height, 0.0)
            glVertex3f(dx - 1.0, y + height, 0.0)

    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

    pct = int(round(ratio * 100.0))
    draw_text(x + width + 12, y + 4, f"{pct}%")

def draw_hud():
    mode_names = {
        0: "Third-Person Follow",
        1: "Arena Overview",
        2: "First-Person Cockpit",
    }
    spot_text = "ON" if spotlight_on else "OFF"
    claw_text = f"Carrying Object #{carried_object_id}" if carried_object_id is not None else "Empty"

    draw_text(15, 768, "Underwater Submarine Expedition")
    draw_text(15, 740, f"Position: X={sub_x:.0f}  Y={sub_y:.0f}  Height(Z)={sub_z:.0f}")
    draw_text(15, 712, f"Yaw: {sub_yaw:.0f} deg  |  Pitch: {sub_pitch:.0f} deg  |  Roll: {sub_roll:.0f} deg")

    draw_text(15, 684, f"Camera: {mode_names[camera_mode]}  |  Spotlight: {spot_text}  |  Claw: {claw_text}")

    draw_text(15, 656, f"Research Objects Returned: {deposited_count} / {total_required_objects}")
    draw_progress_bar(15, 626, 260, 20)

    if not mission_complete:
        if carried_object_id is None:
            near_obj, _ = find_nearest_collectible()
            if near_obj is not None:
                draw_text(15, 594, f"[Near Research Object #{near_obj['id']} - Press F to collect]")
        else:
            if is_submarine_at_base():
                draw_text(15, 594, f"[At Research Base - Press F to deposit Object #{carried_object_id}]")

    if status_message and time.time() < status_message_until:
        draw_text(15, 564, status_message)

    if mission_complete:
        draw_text(255, 440, "*** MISSION COMPLETE! ALL 5 RESEARCH OBJECTS DELIVERED! ***")
        draw_text(345, 408, "Press R to start a new underwater expedition")

    draw_text(15, 42, "WASD: Move & Steer | Space/C: Rise/Descend | Q/E: Roll | L: Spotlight | F: Claw")
    draw_text(15, 16, "Arrow Keys: Camera Orbit/Height | Right-Click: Camera View | R: Reset")

def keyboardListener(key, x, y):
    if key == b'w' or key == b'W':
        move_submarine_forward(1.0)
    elif key == b's' or key == b'S':
        move_submarine_forward(-1.0)
    elif key == b'a' or key == b'A':
        steer_submarine(1.0)
    elif key == b'd' or key == b'D':
        steer_submarine(-1.0)

    elif key == b' ':
        move_submarine_vertical(1.0)
    elif key == b'c' or key == b'C':
        move_submarine_vertical(-1.0)

    elif key == b'q' or key == b'Q':
        roll_submarine(-1.0)
    elif key == b'e' or key == b'E':
        roll_submarine(1.0)

    elif key == b'r' or key == b'R':
        reset_submarine()

    elif key == b'l' or key == b'L':
        toggle_spotlight()

    elif key == b'f' or key == b'F':
        use_claw()

    glutPostRedisplay()

def specialKeyListener(key, x, y):
    global cam_orbit_angle, cam_height_offset, overview_height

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
    global last_frame_time
    now = time.time()
    dt = clamp(now - last_frame_time, 0.0, 0.05)
    last_frame_time = now

    update_sub_systems(dt, now)
    update_world_life(dt)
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
    wind = glutCreateWindow(b"Underwater Submarine Expedition")

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()

if __name__ == "__main__":
    main()
