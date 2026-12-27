from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time

# Window and underwater world bounds
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
fovY = 75
ARENA_HALF_SIZE = 1500
WATER_CEILING = 640.0

quadric = None

# Submarine position and 3D orientation basis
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
SUB_BOOST_MULTIPLIER = 1.85
SUB_TURN_SPEED = 6.0
SUB_VERTICAL_SPEED = 10.0
SUB_ROLL_SPEED = 6.0

SUB_XY_LIMIT = ARENA_HALF_SIZE - 90.0
SUB_MIN_Z = 38.0
SUB_MAX_Z = 600.0

# Camera state (0: Follow, 1: Overview, 2: Cockpit)
camera_pos = (0.0, -340.0, 260.0)
camera_target = (0.0, 0.0, 100.0)
camera_up = (0.0, 0.0, 1.0)

camera_mode = 0
cam_orbit_angle = 0.0
cam_height_offset = 120.0
cam_follow_distance = 250.0
overview_radius = 1560.0
overview_height = 780.0

# Research base and collectible pods
BASE_POS = (0.0, -820.0, 0.0)

research_objects = [
    {"id": 1, "x": -680.0, "y": 340.0, "z": 90.0, "state": "world", "color": (1.00, 0.42, 0.08)},
    {"id": 2, "x": 660.0, "y": 440.0, "z": 200.0, "state": "world", "color": (1.00, 0.22, 0.22)},
    {"id": 3, "x": -580.0, "y": -400.0, "z": 310.0, "state": "world", "color": (1.00, 0.78, 0.08)},
    {"id": 4, "x": 760.0, "y": -420.0, "z": 430.0, "state": "world", "color": (1.00, 0.52, 0.10)},
    {"id": 5, "x": 0.0, "y": 860.0, "z": 540.0, "state": "world", "color": (1.00, 0.30, 0.16)},
]

# Seabed scenery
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
    (-150.0, -940.0, 290.0, 200.0, (0.038, 0.068, 0.136)),
]

SHIPWRECK_POS = (480.0, 180.0, 0.0)
SHIPWRECK_YAW = 32.0

# Propulsion and thruster animation state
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

# Spotlight and claw state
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

# Survival, mission, and HUD state
hull_hp = 100.0
oxygen_level = 100.0
battery_level = 100.0
boost_on = False
score = 0
elapsed_time = 0.0
final_stars = 0

game_paused = False
show_help = False
game_over = False
game_over_reason = ""
invuln_timer = 0.0
damage_flash_timer = 0.0
oxygen_warned = False

status_message = ""
status_message_until = 0.0

deposited_count = 0
total_required_objects = len(research_objects)
mission_complete = False
mission_pulse_time = 0.0
last_frame_time = time.time()

# Tethered underwater sea mines
sea_mines = [
    {"x": -420.0, "y": 140.0, "base_z": 150.0, "z": 150.0, "phase": 0.4, "cooldown": 0.0},
    {"x": 420.0, "y": -180.0, "base_z": 210.0, "z": 210.0, "phase": 1.7, "cooldown": 0.0},
    {"x": -220.0, "y": 640.0, "base_z": 310.0, "z": 310.0, "phase": 2.9, "cooldown": 0.0},
    {"x": 540.0, "y": 560.0, "base_z": 260.0, "z": 260.0, "phase": 4.1, "cooldown": 0.0},
    {"x": -620.0, "y": -200.0, "base_z": 280.0, "z": 280.0, "phase": 5.2, "cooldown": 0.0},
    {"x": 180.0, "y": 460.0, "base_z": 450.0, "z": 450.0, "phase": 0.9, "cooldown": 0.0},
]

# Patrolling abyssal sharks
INITIAL_SHARKS = [
    {
        "path": [(-780.0, 260.0, 220.0), (140.0, 720.0, 320.0), (760.0, 220.0, 260.0), (-120.0, 120.0, 190.0)],
        "idx": 0, "x": -780.0, "y": 260.0, "z": 220.0, "yaw": 0.0,
        "speed": 115.0, "chase_speed": 155.0, "phase": 0.0, "attack_cd": 0.0,
    },
    {
        "path": [(780.0, -360.0, 380.0), (320.0, 620.0, 460.0), (-560.0, 540.0, 420.0), (-480.0, -260.0, 350.0)],
        "idx": 0, "x": 780.0, "y": -360.0, "z": 380.0, "yaw": 0.0,
        "speed": 122.0, "chase_speed": 162.0, "phase": 2.1, "attack_cd": 0.0,
    },
]
sharks = [dict(s) for s in INITIAL_SHARKS]

# Ambient marine life
fish_list = [
    {
        "path": [(-680.0, -180.0, 145.0), (540.0, -180.0, 165.0)],
        "loop": False, "idx": 0, "dir": 1, "x": -680.0, "y": -180.0, "z": 145.0,
        "yaw": -90.0, "speed": 95.0, "size": 1.15, "phase": 0.0, "flee_timer": 0.0,
        "body_color": (1.00, 0.45, 0.14), "fin_color": (1.00, 0.85, 0.28),
    },
    {
        "path": [(720.0, 220.0, 235.0), (-420.0, 310.0, 255.0)],
        "loop": False, "idx": 0, "dir": 1, "x": 720.0, "y": 220.0, "z": 235.0,
        "yaw": 90.0, "speed": 110.0, "size": 1.05, "phase": 1.4, "flee_timer": 0.0,
        "body_color": (0.14, 0.92, 1.00), "fin_color": (0.55, 0.98, 1.00),
    },
    {
        "path": [(-380.0, -520.0, 110.0), (360.0, -520.0, 120.0), (360.0, 120.0, 170.0), (-380.0, 120.0, 140.0)],
        "loop": True, "idx": 0, "dir": 1, "x": -380.0, "y": -520.0, "z": 110.0,
        "yaw": -90.0, "speed": 88.0, "size": 0.95, "phase": 2.3, "flee_timer": 0.0,
        "body_color": (0.98, 0.26, 0.72), "fin_color": (1.00, 0.65, 0.90),
    },
    {
        "path": [(-860.0, 620.0, 340.0), (820.0, 620.0, 370.0)],
        "loop": False, "idx": 0, "dir": 1, "x": -860.0, "y": 620.0, "z": 340.0,
        "yaw": -90.0, "speed": 120.0, "size": 1.25, "phase": 0.7, "flee_timer": 0.0,
        "body_color": (0.20, 0.98, 0.62), "fin_color": (0.68, 1.00, 0.82),
    },
    {
        "path": [(450.0, -740.0, 290.0), (860.0, -200.0, 330.0), (420.0, 480.0, 310.0), (120.0, -140.0, 270.0)],
        "loop": True, "idx": 0, "dir": 1, "x": 450.0, "y": -740.0, "z": 290.0,
        "yaw": 0.0, "speed": 102.0, "size": 1.0, "phase": 3.1, "flee_timer": 0.0,
        "body_color": (1.00, 0.84, 0.16), "fin_color": (1.00, 0.52, 0.12),
    },
    {
        "path": [(-920.0, -40.0, 420.0), (-200.0, 740.0, 460.0)],
        "loop": False, "idx": 0, "dir": 1, "x": -920.0, "y": -40.0, "z": 420.0,
        "yaw": 0.0, "speed": 96.0, "size": 1.1, "phase": 4.2, "flee_timer": 0.0,
        "body_color": (0.66, 0.42, 1.00), "fin_color": (0.86, 0.72, 1.00),
    },
    {
        "path": [(-240.0, 860.0, 195.0), (740.0, 820.0, 215.0)],
        "loop": False, "idx": 0, "dir": 1, "x": -240.0, "y": 860.0, "z": 195.0,
        "yaw": -90.0, "speed": 84.0, "size": 0.9, "phase": 5.0, "flee_timer": 0.0,
        "body_color": (0.18, 0.82, 1.00), "fin_color": (0.95, 0.96, 1.00),
    },
    {
        "path": [(-760.0, -640.0, 490.0), (680.0, -560.0, 510.0)],
        "loop": False, "idx": 0, "dir": 1, "x": -760.0, "y": -640.0, "z": 490.0,
        "yaw": -90.0, "speed": 115.0, "size": 1.18, "phase": 2.9, "flee_timer": 0.0,
        "body_color": (1.00, 0.36, 0.42), "fin_color": (1.00, 0.76, 0.52),
    },
]

BUBBLE_VENTS = [
    (-670.0, -560.0),
    (700.0, -630.0),
    (-770.0, 480.0),
    (750.0, 600.0),
    (-190.0, 500.0),
    (310.0, -160.0),
    (0.0, -700.0),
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


# Core vector and math utilities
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


# Submarine controls and maneuvers
def move_submarine_forward(direction):
    global sub_x, sub_y, sub_z, battery_level, boost_on
    global propeller_angle, propeller_spin_dir, last_move_time
    speed = SUB_MOVE_SPEED
    if boost_on and battery_level > 1.0:
        speed *= SUB_BOOST_MULTIPLIER
        battery_level = max(0.0, battery_level - 0.35)
        if battery_level <= 0.5:
            boost_on = False
            set_status_message("Battery depleted! Turbo boost disengaged.", 2.2)

    fx, fy, fz = sub_forward
    sub_x = clamp(sub_x + direction * fx * speed, -SUB_XY_LIMIT, SUB_XY_LIMIT)
    sub_y = clamp(sub_y + direction * fy * speed, -SUB_XY_LIMIT, SUB_XY_LIMIT)
    sub_z = clamp(sub_z + direction * fz * speed, SUB_MIN_Z, SUB_MAX_Z)

    propeller_spin_dir = 1.0 if direction >= 0.0 else -1.0
    last_move_time = time.time()
    kick = 36.0 if boost_on else 22.0
    propeller_angle = (propeller_angle + propeller_spin_dir * kick) % 360.0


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


def toggle_boost():
    global boost_on
    if not boost_on:
        if battery_level < 10.0:
            set_status_message("Battery too low for Turbo Boost! Recharge at Base.", 2.2)
            return
        boost_on = True
        set_status_message("Turbo Boost ENGAGED", 1.8)
    else:
        boost_on = False
        set_status_message("Turbo Boost OFF", 1.5)


def reset_submarine():
    global sub_x, sub_y, sub_z
    global sub_right, sub_forward, sub_up
    global cam_orbit_angle, cam_height_offset
    global carried_object_id, deposited_count, mission_complete
    global hull_hp, oxygen_level, battery_level, boost_on, spotlight_on
    global score, elapsed_time, final_stars, game_over, game_over_reason
    global game_paused, invuln_timer, damage_flash_timer, oxygen_warned, sharks

    sub_x = 0.0
    sub_y = -60.0
    sub_z = 120.0
    sub_right = (1.0, 0.0, 0.0)
    sub_forward = (0.0, 1.0, 0.0)
    sub_up = (0.0, 0.0, 1.0)
    update_euler_from_basis()
    cam_orbit_angle = 0.0
    cam_height_offset = 120.0
    game_paused = False

    if mission_complete or game_over:
        for obj in research_objects:
            obj["state"] = "world"
            obj.pop("deposit_slot", None)
        for m in sea_mines:
            m["cooldown"] = 0.0
        sharks = [dict(s) for s in INITIAL_SHARKS]
        carried_object_id = None
        deposited_count = 0
        mission_complete = False
        game_over = False
        game_over_reason = ""
        hull_hp = 100.0
        oxygen_level = 100.0
        battery_level = 100.0
        boost_on = False
        spotlight_on = False
        score = 0
        elapsed_time = 0.0
        final_stars = 0
        invuln_timer = 0.0
        damage_flash_timer = 0.0
        oxygen_warned = False
        set_status_message("New expedition launched! Retrieve all 5 research pods.", 3.0)
    else:
        set_status_message("Submarine stabilized at launch coordinates.", 2.0)


def set_status_message(msg, duration=3.0):
    global status_message, status_message_until
    status_message = msg
    status_message_until = time.time() + duration


def toggle_spotlight():
    global spotlight_on
    if not spotlight_on and battery_level <= 1.0:
        set_status_message("Battery empty! Dock at the Research Base to recharge.", 2.5)
        return
    spotlight_on = not spotlight_on
    set_status_message("Spotlight turned ON" if spotlight_on else "Spotlight turned OFF", 1.8)


def apply_hull_damage(amount, knock_dx, knock_dy, knock_dz, reason):
    global hull_hp, sub_x, sub_y, sub_z, invuln_timer, damage_flash_timer
    global game_over, game_over_reason, boost_on, spotlight_on

    if invuln_timer > 0.0 or game_over or mission_complete:
        return

    hull_hp = max(0.0, hull_hp - amount)
    invuln_timer = 1.5
    damage_flash_timer = 0.45

    kd = math.sqrt(knock_dx * knock_dx + knock_dy * knock_dy + knock_dz * knock_dz)
    if kd > 1e-4:
        sub_x = clamp(sub_x + (knock_dx / kd) * 65.0, -SUB_XY_LIMIT, SUB_XY_LIMIT)
        sub_y = clamp(sub_y + (knock_dy / kd) * 65.0, -SUB_XY_LIMIT, SUB_XY_LIMIT)
        sub_z = clamp(sub_z + (knock_dz / kd) * 30.0, SUB_MIN_Z, SUB_MAX_Z)

    if hull_hp <= 0.0:
        game_over = True
        game_over_reason = "Hull Integrity Compromised!"
        boost_on = False
        spotlight_on = False
        set_status_message("CRITICAL HULL FAILURE! Press R to retry.", 6.0)
    else:
        set_status_message(f"{reason} (-{int(amount)} HP)", 2.5)


# Software 3D flashlight lighting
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


# Claw collection, deposit, and navigation compass
def get_object_by_id(obj_id):
    for obj in research_objects:
        if obj["id"] == obj_id:
            return obj
    return None


def find_nearest_collectible(max_radius=CLAW_COLLECT_RADIUS):
    claw_wx, claw_wy, claw_wz = sub_local_to_world(0.0, 52.0, -26.0)
    best_obj = None
    best_dist = max_radius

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


def get_relative_direction_hint(tx, ty, tz):
    dx = tx - sub_x
    dy = ty - sub_y
    dz = tz - sub_z
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    if dist < 1.0:
        return 0, "Here"

    fwd_dot = (dx * sub_forward[0] + dy * sub_forward[1] + dz * sub_forward[2]) / dist
    right_dot = (dx * sub_right[0] + dy * sub_right[1] + dz * sub_right[2]) / dist

    parts = []
    if fwd_dot > 0.35:
        parts.append("Ahead")
    elif fwd_dot < -0.35:
        parts.append("Behind")
    if right_dot > 0.30:
        parts.append("Right")
    elif right_dot < -0.30:
        parts.append("Left")
    if not parts:
        parts.append("Ahead")

    horiz = "-".join(parts)
    if dz > 55.0:
        horiz += ", Higher"
    elif dz < -55.0:
        horiz += ", Lower"
    return int(round(dist)), horiz


def use_claw():
    global carried_object_id, claw_pulse_timer, score
    claw_pulse_timer = 0.25

    if mission_complete:
        set_status_message("Mission already complete! Press R to start a new expedition.", 2.5)
        return

    if carried_object_id is None:
        target, _ = find_nearest_collectible()
        if target is not None:
            target["state"] = "carried"
            carried_object_id = target["id"]
            score += 200
            set_status_message(f"Collected Pod #{target['id']} (+200 pts)! Return to Research Base.")
        else:
            set_status_message("No research pod in claw range. Move closer and press F.", 2.2)
    else:
        if is_submarine_at_base():
            carried = get_object_by_id(carried_object_id)
            if carried is not None:
                carried["state"] = "deposited"
                carried["deposit_slot"] = deposited_count
                carried_object_id = None
                on_object_deposited(carried["id"])
        else:
            set_status_message("Dock over the cyan Research Base pad and press F to deposit.", 2.5)


def on_object_deposited(obj_id):
    global deposited_count, mission_complete, score, final_stars, boost_on
    deposited_count += 1
    score += 500
    if deposited_count >= total_required_objects:
        mission_complete = True
        boost_on = False
        hull_bonus = int(round(hull_hp * 5.0))
        speed_bonus = max(0, int(round((300.0 - elapsed_time) * 4.0)))
        score += hull_bonus + speed_bonus
        if score >= 4400:
            final_stars = 3
        elif score >= 3800:
            final_stars = 2
        else:
            final_stars = 1
        set_status_message("MISSION COMPLETE! All 5 research pods delivered!", 6.0)
    else:
        remaining = total_required_objects - deposited_count
        set_status_message(f"Deposited Pod #{obj_id} (+500 pts)! {remaining} remaining.")


# 2D HUD helpers
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18, color=(0.88, 0.96, 1.0)):
    glColor3f(color[0], color[1], color[2])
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


def emit_quad_2d(x, y, w, h):
    glVertex3f(x, y, 0.0)
    glVertex3f(x + w, y, 0.0)
    glVertex3f(x + w, y + h, 0.0)
    glVertex3f(x, y + h, 0.0)


# Environment rendering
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


def draw_water_surface():
    if camera_pos[2] >= WATER_CEILING - 10.0:
        return
    divs = 12
    step = (2.0 * ARENA_HALF_SIZE) / divs
    t = mission_pulse_time * 1.4

    pts = []
    for r in range(divs + 1):
        vy = -ARENA_HALF_SIZE + r * step
        row_pts = []
        for c in range(divs + 1):
            vx = -ARENA_HALF_SIZE + c * step
            wave = math.sin(vx * 0.0045 + t) * 7.0 + math.cos(vy * 0.0045 - t * 0.8) * 6.0
            shimmer = 0.5 + 0.5 * math.sin((vx + vy) * 0.003 + t * 1.2)
            col = (0.04 + 0.03 * shimmer, 0.13 + 0.07 * shimmer, 0.24 + 0.10 * shimmer)
            row_pts.append((vx, vy, WATER_CEILING + wave, col))
        pts.append(row_pts)

    glBegin(GL_QUADS)
    for r in range(divs):
        for c in range(divs):
            for vx, vy, vz, col in (pts[r][c], pts[r][c + 1], pts[r + 1][c + 1], pts[r + 1][c]):
                glColor3f(col[0], col[1], col[2])
                glVertex3f(vx, vy, vz)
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


# World landmarks and structures
def draw_research_base():
    bx, by, bz = BASE_POS
    q = get_quadric()
    docked = is_submarine_at_base()

    if mission_complete:
        pulse = 0.5 + 0.5 * math.sin(mission_pulse_time * 4.5)
        pad_col = (0.18 + 0.72 * pulse, 0.92, 0.35 + 0.15 * pulse)
        beacon_col = (1.0, 0.88, 0.18)
    elif docked:
        pulse = 0.5 + 0.5 * math.sin(mission_pulse_time * 6.0)
        pad_col = (0.10, 0.85 + 0.15 * pulse, 0.65 + 0.25 * pulse)
        beacon_col = (0.25, 1.0, 0.75)
    else:
        pad_col = (0.05, 0.82, 0.92)
        beacon_col = (0.15, 0.98, 1.0)

    glPushMatrix()
    glTranslatef(bx, by, bz)

    glPushMatrix()
    glTranslatef(0.0, 0.0, 6.0)
    glScalef(2.4, 1.8, 0.16)
    set_lit_color(0.24, 0.30, 0.42, bx, by, 8.0, base_ambient=0.35)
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


def draw_hydrothermal_vent(vx, vy):
    q = get_quadric()
    pulse = 0.7 + 0.3 * math.sin(mission_pulse_time * 3.2 + vx * 0.01)

    glPushMatrix()
    glTranslatef(vx, vy, 0.0)
    set_lit_color(0.18, 0.16, 0.20, vx, vy, 14.0, base_ambient=0.18)
    gluCylinder(q, 24.0, 10.0, 28.0, 10, 3)

    glTranslatef(0.0, 0.0, 26.0)
    glColor3f(0.95 * pulse, 0.36 * pulse, 0.08 * pulse)
    gluSphere(q, 7.0, 8, 6)
    glPopMatrix()


def draw_shipwreck():
    sx, sy, sz = SHIPWRECK_POS
    q = get_quadric()

    glPushMatrix()
    glTranslatef(sx, sy, sz)
    glRotatef(SHIPWRECK_YAW, 0.0, 0.0, 1.0)
    glRotatef(10.0, 0.0, 1.0, 0.0)

    glPushMatrix()
    glTranslatef(0.0, 0.0, 24.0)
    glScalef(0.9, 2.8, 0.65)
    set_lit_color(0.36, 0.24, 0.16, sx, sy, 28.0, base_ambient=0.14)
    glutSolidCube(60.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, -35.0, 52.0)
    glScalef(0.62, 0.85, 0.45)
    set_lit_color(0.30, 0.20, 0.14, sx, sy, 52.0, base_ambient=0.14)
    glutSolidCube(50.0)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0.0, 22.0, 42.0)
    glRotatef(18.0, 1.0, 0.0, 0.0)
    set_lit_color(0.42, 0.30, 0.20, sx, sy, 95.0, base_ambient=0.14)
    gluCylinder(q, 5.5, 3.0, 115.0, 8, 4)

    glTranslatef(0.0, 0.0, 72.0)
    glScalef(1.8, 0.15, 0.15)
    glutSolidCube(40.0)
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


# Underwater hazards: sea mines and patrolling sharks
def draw_sea_mine(mine):
    mx, my, mz = mine["x"], mine["y"], mine["z"]
    q = get_quadric()
    disarmed = mine["cooldown"] > 0.0
    blink = (int(mission_pulse_time * 4.0 + mine["phase"]) % 2 == 0) and not disarmed

    glPushMatrix()
    glTranslatef(mx, my, 0.0)
    set_lit_color(0.18, 0.20, 0.24, mx, my, mz * 0.5, base_ambient=0.14)
    gluCylinder(q, 2.0, 2.0, max(10.0, mz - 18.0), 6, 2)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(mx, my, mz)
    glRotatef((mission_pulse_time * 20.0 + mine["phase"] * 40.0) % 360.0, 0.0, 0.0, 1.0)

    if disarmed:
        set_lit_color(0.24, 0.26, 0.30, mx, my, mz, base_ambient=0.18)
    else:
        set_lit_color(0.22, 0.14, 0.16, mx, my, mz, base_ambient=0.18)
    gluSphere(q, 18.0, 12, 10)

    spikes = [
        (0.0, 0.0, 0.0),
        (180.0, 1.0, 0.0),
        (90.0, 1.0, 0.0),
        (-90.0, 1.0, 0.0),
        (90.0, 0.0, 1.0),
        (-90.0, 0.0, 1.0),
    ]
    for ang, rx, ry in spikes:
        glPushMatrix()
        if ang != 0.0:
            glRotatef(ang, rx, ry, 0.0)
        glTranslatef(0.0, 0.0, 15.0)
        set_lit_color(0.45, 0.48, 0.52, mx, my, mz, base_ambient=0.22)
        gluCylinder(q, 3.2, 0.8, 12.0, 6, 2)
        glPopMatrix()

    glTranslatef(0.0, 0.0, 19.0)
    if blink:
        glColor3f(1.0, 0.16, 0.12)
        gluSphere(q, 5.2, 8, 6)
    else:
        glColor3f(0.32, 0.08, 0.08)
        gluSphere(q, 4.0, 8, 6)

    glPopMatrix()


def draw_shark(shark):
    q = get_quadric()
    sx, sy, sz = shark["x"], shark["y"], shark["z"]
    wag = math.sin(shark["phase"]) * 20.0

    glPushMatrix()
    glTranslatef(sx, sy, sz)
    glRotatef(shark["yaw"], 0.0, 0.0, 1.0)

    # Sweeping tail fin
    glPushMatrix()
    glTranslatef(0.0, -48.0, 0.0)
    glRotatef(wag, 0.0, 0.0, 1.0)
    glRotatef(90.0, 1.0, 0.0, 0.0)
    set_lit_color(0.28, 0.36, 0.46, sx, sy, sz, base_ambient=0.18)
    gluCylinder(q, 7.0, 2.0, 26.0, 8, 2)
    glTranslatef(0.0, 0.0, 22.0)
    glScalef(0.14, 1.7, 0.65)
    glutSolidCube(24.0)
    glPopMatrix()

    # Pale underbelly drawn behind torso when viewed from above, in front when viewed from below
    def draw_shark_belly():
        glPushMatrix()
        glTranslatef(0.0, 4.0, -7.0)
        glScalef(0.38, 1.55, 0.32)
        set_lit_color(0.68, 0.74, 0.80, sx, sy, sz, base_ambient=0.18)
        gluSphere(q, 24.0, 10, 8)
        glPopMatrix()

    if camera_pos[2] >= sz:
        draw_shark_belly()

    # Main shark torso
    glPushMatrix()
    glScalef(0.46, 1.95, 0.54)
    set_lit_color(0.30, 0.40, 0.52, sx, sy, sz, base_ambient=0.18)
    gluSphere(q, 28.0, 14, 10)
    glPopMatrix()

    if camera_pos[2] < sz:
        draw_shark_belly()

    # Tall dorsal fin
    glPushMatrix()
    glTranslatef(0.0, -4.0, 18.0)
    glRotatef(-20.0, 1.0, 0.0, 0.0)
    glScalef(0.14, 0.85, 1.25)
    set_lit_color(0.24, 0.32, 0.42, sx, sy, sz, base_ambient=0.18)
    glutSolidCube(22.0)
    glPopMatrix()

    # Pectoral fins
    for side in (-1.0, 1.0):
        glPushMatrix()
        glTranslatef(side * 20.0, 8.0, -5.0)
        glRotatef(side * 22.0, 0.0, 1.0, 0.0)
        glScalef(1.2, 0.55, 0.12)
        set_lit_color(0.26, 0.34, 0.44, sx, sy, sz, base_ambient=0.18)
        glutSolidCube(22.0)
        glPopMatrix()

    # Glowing predator eyes
    for side in (-1.0, 1.0):
        glPushMatrix()
        glTranslatef(side * 9.5, 36.0, 3.0)
        glColor3f(1.0, 0.78, 0.18)
        gluSphere(q, 2.6, 6, 6)
        glPopMatrix()

    glPopMatrix()


# Submarine 3D model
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
    if damage_flash_timer > 0.0 and int(mission_pulse_time * 18.0) % 2 == 0:
        glColor3f(1.0, 0.32, 0.22)
    else:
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

    if boost_on:
        glColor3f(0.32, 0.96, 1.0)
    else:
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


# Simulation updates
def update_sub_systems(dt, now):
    global propeller_angle, claw_open_angle, claw_pulse_timer
    global port_turn_prop_angle, starboard_turn_prop_angle
    global port_roll_prop_angle, starboard_roll_prop_angle

    spin_rate = PROPELLER_SPIN_SPEED * (1.85 if boost_on else 1.0)
    if (now - last_move_time) < PROPELLER_ACTIVE_WINDOW:
        propeller_angle = (propeller_angle + propeller_spin_dir * spin_rate * dt) % 360.0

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


def update_survival(dt):
    global oxygen_level, battery_level, hull_hp, elapsed_time
    global spotlight_on, boost_on, game_over, game_over_reason
    global invuln_timer, damage_flash_timer, oxygen_warned

    if invuln_timer > 0.0:
        invuln_timer = max(0.0, invuln_timer - dt)
    if damage_flash_timer > 0.0:
        damage_flash_timer = max(0.0, damage_flash_timer - dt)

    if game_over or mission_complete:
        return

    elapsed_time += dt

    if is_submarine_at_base():
        oxygen_level = min(100.0, oxygen_level + 38.0 * dt)
        battery_level = min(100.0, battery_level + 42.0 * dt)
        hull_hp = min(100.0, hull_hp + 18.0 * dt)
        oxygen_warned = False
    else:
        depth_factor = 1.0 - clamp(sub_z / WATER_CEILING, 0.0, 1.0)
        o2_drain = 0.85 + 0.55 * depth_factor
        oxygen_level = max(0.0, oxygen_level - o2_drain * dt)

        if oxygen_level <= 25.0 and not oxygen_warned:
            oxygen_warned = True
            set_status_message("WARNING: Oxygen low! Return to Research Base to refill.", 3.5)

        if oxygen_level <= 0.0:
            game_over = True
            game_over_reason = "Oxygen Supply Depleted!"
            boost_on = False
            spotlight_on = False
            set_status_message("OXYGEN DEPLETED! Press R to retry.", 6.0)
            return

        bat_drain = 0.0
        if spotlight_on:
            bat_drain += 2.6
        if boost_on:
            bat_drain += 3.5

        if bat_drain > 0.0:
            battery_level = max(0.0, battery_level - bat_drain * dt)
            if battery_level <= 0.0:
                if spotlight_on:
                    spotlight_on = False
                if boost_on:
                    boost_on = False
                set_status_message("Battery drained! Recharge at the Research Base.", 3.0)
        else:
            battery_level = min(100.0, battery_level + 1.6 * dt)


def update_hazards(dt):
    if game_over or mission_complete:
        return

    safe_at_base = is_submarine_at_base()

    for m in sea_mines:
        m["z"] = m["base_z"] + math.sin(mission_pulse_time * 1.8 + m["phase"]) * 12.0
        if m["cooldown"] > 0.0:
            m["cooldown"] = max(0.0, m["cooldown"] - dt)
            continue
        dx = sub_x - m["x"]
        dy = sub_y - m["y"]
        dz = sub_z - m["z"]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        if dist < 56.0:
            m["cooldown"] = 8.0
            apply_hull_damage(25.0, dx, dy, dz, "Sea mine detonation!")

    for shark in sharks:
        if shark["attack_cd"] > 0.0:
            shark["attack_cd"] = max(0.0, shark["attack_cd"] - dt)

        dsx = sub_x - shark["x"]
        dsy = sub_y - shark["y"]
        dsz = sub_z - shark["z"]
        dist_sub = math.sqrt(dsx * dsx + dsy * dsy + dsz * dsz)

        chasing = (not safe_at_base) and (dist_sub < 270.0) and (shark["attack_cd"] <= 0.0)

        if chasing:
            tx, ty, tz = sub_x, sub_y, sub_z
            move_spd = shark["chase_speed"]
        else:
            path = shark["path"]
            next_idx = (shark["idx"] + 1) % len(path)
            tx, ty, tz = path[next_idx]
            move_spd = shark["speed"]

        dx = tx - shark["x"]
        dy = ty - shark["y"]
        dz = tz - shark["z"]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        step = move_spd * dt

        if dist <= step or dist < 1e-4:
            if not chasing:
                shark["x"], shark["y"], shark["z"] = tx, ty, tz
                shark["idx"] = (shark["idx"] + 1) % len(shark["path"])
        else:
            vx, vy, vz = dx / dist, dy / dist, dz / dist
            shark["x"] += vx * step
            shark["y"] += vy * step
            shark["z"] = clamp(shark["z"] + vz * step, 55.0, WATER_CEILING - 55.0)
            shark["yaw"] = math.degrees(math.atan2(-vx, vy))

        wag_rate = 10.5 if chasing else 6.2
        shark["phase"] = (shark["phase"] + dt * wag_rate) % (2.0 * math.pi)

        if dist_sub < 62.0 and shark["attack_cd"] <= 0.0 and not safe_at_base:
            shark["attack_cd"] = 2.8
            apply_hull_damage(20.0, dsx, dsy, dsz, "Abyssal shark strike!")


def update_world_life(dt):
    global mission_pulse_time
    mission_pulse_time += dt

    for fish in fish_list:
        fdx = fish["x"] - sub_x
        fdy = fish["y"] - sub_y
        fdz = fish["z"] - sub_z
        fdist = math.sqrt(fdx * fdx + fdy * fdy + fdz * fdz)
        if fdist < 165.0:
            fish["flee_timer"] = 1.4
        elif fish["flee_timer"] > 0.0:
            fish["flee_timer"] = max(0.0, fish["flee_timer"] - dt)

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

        spd = fish["speed"] * (1.85 if fish["flee_timer"] > 0.0 else 1.0)
        step = spd * dt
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

        wag_rate = 13.5 if fish["flee_timer"] > 0.0 else 7.5
        fish["phase"] = (fish["phase"] + dt * wag_rate) % (2.0 * math.pi)

    for b in seabed_bubbles:
        b["z"] += b["speed"] * dt
        b["wobble_phase"] += dt * 2.4
        if b["z"] >= WATER_CEILING - 12.0:
            b["z"] = 24.0
        b["x"] = b["base_x"] + math.sin(b["wobble_phase"]) * 12.0
        b["y"] = b["base_y"] + math.cos(b["wobble_phase"] * 0.8) * 10.0

    tail_x, tail_y, tail_z = sub_local_to_world(0.0, -78.0, 0.0)
    bubble_boost = 1.6 if boost_on else 1.0
    for b in sub_bubbles:
        b["z"] += b["speed"] * bubble_boost * dt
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


# Scene composer (back-to-front depth sort)
def draw_shapes():
    draw_ocean_floor()
    draw_abyss_walls()
    draw_water_surface()
    draw_submarine_shadow()

    scene_items = []

    bx, by, bz = BASE_POS
    scene_items.append((dist_sq_to_camera(bx, by, bz + 15.0), draw_research_base))

    sx, sy, sz = SHIPWRECK_POS
    scene_items.append((dist_sq_to_camera(sx, sy, sz + 40.0), draw_shipwreck))

    for vx, vy in BUBBLE_VENTS:
        scene_items.append((dist_sq_to_camera(vx, vy, 14.0), lambda x=vx, y=vy: draw_hydrothermal_vent(x, y)))

    for rock in abyss_rocks:
        rx, ry, _, rh, _ = rock
        scene_items.append((dist_sq_to_camera(rx, ry, rh * 0.5), lambda r=rock: draw_abyss_rock(r)))

    for cluster in bio_clusters:
        cx, cy, _ = cluster
        scene_items.append((dist_sq_to_camera(cx, cy, 18.0), lambda c=cluster: draw_bio_cluster(c)))

    for mine in sea_mines:
        scene_items.append((dist_sq_to_camera(mine["x"], mine["y"], mine["z"]), lambda m=mine: draw_sea_mine(m)))

    for shark in sharks:
        scene_items.append((dist_sq_to_camera(shark["x"], shark["y"], shark["z"]), lambda s=shark: draw_shark(s)))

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


# Camera system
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


# 2D HUD widgets: mission bar, survival bars, sonar minimap, depth gauge, overlays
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
    emit_quad_2d(x - border, y - border, width + border * 2.0, height + border * 2.0)

    glColor3f(0.05, 0.12, 0.22)
    emit_quad_2d(x, y, width, height)

    if carried_object_id is not None and deposited_count < total_required_objects:
        seg_w = width / float(total_required_objects)
        pulse = 0.65 + 0.35 * math.sin(mission_pulse_time * 5.0)
        glColor3f(0.92 * pulse, 0.60 * pulse, 0.14 * pulse)
        emit_quad_2d(x + deposited_count * seg_w, y, seg_w, height)

    if fill_w > 0.0:
        if mission_complete:
            pulse = 0.5 + 0.5 * math.sin(mission_pulse_time * 4.5)
            glColor3f(0.25 + 0.75 * pulse, 0.92, 0.30 + 0.15 * pulse)
        else:
            glColor3f(0.14, 0.86, 0.76)
        emit_quad_2d(x, y, fill_w, height)

        glColor3f(0.55, 0.98, 0.92)
        emit_quad_2d(x, y + height - 4.0, fill_w, 4.0)

    if total_required_objects > 1:
        seg_w = width / float(total_required_objects)
        glColor3f(0.03, 0.08, 0.16)
        for i in range(1, total_required_objects):
            emit_quad_2d(x + i * seg_w - 1.0, y, 2.0, height)
    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

    pct = int(round(ratio * 100.0))
    draw_text(x + width + 12, y + 4, f"{pct}%")


def draw_meter_bar(x, y, w, h, value, col_high, col_low, label):
    ratio = clamp(value / 100.0, 0.0, 1.0)
    low_blink = value < 25.0 and (int(mission_pulse_time * 6.0) % 2 == 0)
    fill_col = col_low if (value < 30.0 or low_blink) else col_high

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glBegin(GL_QUADS)
    glColor3f(0.95, 0.22, 0.18) if low_blink else glColor3f(0.20, 0.45, 0.62)
    emit_quad_2d(x - 2, y - 2, w + 4, h + 4)
    glColor3f(0.04, 0.09, 0.16)
    emit_quad_2d(x, y, w, h)
    if ratio > 0.0:
        glColor3f(fill_col[0], fill_col[1], fill_col[2])
        emit_quad_2d(x, y, w * ratio, h)
    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

    draw_text(x - 62, y + 1, label)
    draw_text(x + w + 8, y + 1, f"{int(round(value))}%")


def draw_depth_gauge():
    gx, gy, gw, gh = 970.0, 260.0, 14.0, 380.0
    ratio = clamp(sub_z / WATER_CEILING, 0.0, 1.0)
    marker_y = gy + ratio * (gh - 8.0)

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glBegin(GL_QUADS)
    glColor3f(0.18, 0.52, 0.68)
    emit_quad_2d(gx - 2, gy - 2, gw + 4, gh + 4)
    glColor3f(0.03, 0.08, 0.16)
    emit_quad_2d(gx, gy, gw, gh)

    glColor3f(0.12, 0.34, 0.48)
    for step in range(1, 4):
        emit_quad_2d(gx, gy + gh * (step / 4.0) - 1.0, gw, 2.0)

    glColor3f(1.0, 0.84, 0.16)
    emit_quad_2d(gx - 3, marker_y, gw + 6, 8.0)
    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

    draw_text(gx + 1, gy + gh + 6, "Z")


def draw_sonar_minimap():
    mx, my, size = 808.0, 68.0, 148.0
    half = size * 0.5
    cx, cy = mx + half, my + half
    scale = (half - 8.0) / float(ARENA_HALF_SIZE)

    def map_pt(wx, wy):
        px = clamp(cx + wx * scale, mx + 4.0, mx + size - 4.0)
        py = clamp(cy + wy * scale, my + 4.0, my + size - 4.0)
        return px, py

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glBegin(GL_QUADS)
    glColor3f(0.16, 0.68, 0.78)
    emit_quad_2d(mx - 2, my - 2, size + 4, size + 4)
    glColor3f(0.02, 0.09, 0.14)
    emit_quad_2d(mx, my, size, size)

    # Radar crosshair
    glColor3f(0.06, 0.24, 0.32)
    emit_quad_2d(mx + 2, cy - 0.5, size - 4, 1.0)
    emit_quad_2d(cx - 0.5, my + 2, 1.0, size - 4)

    # Research Base square
    bpx, bpy = map_pt(BASE_POS[0], BASE_POS[1])
    glColor3f(0.12, 0.92, 1.0)
    emit_quad_2d(bpx - 5.0, bpy - 5.0, 10.0, 10.0)

    # Uncollected research pods
    pod_pulse = 0.7 + 0.3 * math.sin(mission_pulse_time * 5.0)
    for obj in research_objects:
        if obj["state"] == "world":
            opx, opy = map_pt(obj["x"], obj["y"])
            glColor3f(1.0 * pod_pulse, 0.65 * pod_pulse, 0.15 * pod_pulse)
            emit_quad_2d(opx - 3.5, opy - 3.5, 7.0, 7.0)

    # Active mines and sharks (dim red radar blips)
    for m in sea_mines:
        if m["cooldown"] <= 0.0:
            mpx, mpy = map_pt(m["x"], m["y"])
            glColor3f(0.75, 0.16, 0.16)
            emit_quad_2d(mpx - 2.0, mpy - 2.0, 4.0, 4.0)
    for s in sharks:
        spx, spy = map_pt(s["x"], s["y"])
        glColor3f(1.0, 0.26, 0.28)
        emit_quad_2d(spx - 3.0, spy - 3.0, 6.0, 6.0)

    # Submarine dot and heading nose pip
    upx, upy = map_pt(sub_x, sub_y)
    glColor3f(1.0, 0.88, 0.16)
    emit_quad_2d(upx - 3.5, upy - 3.5, 7.0, 7.0)
    npx = clamp(upx + sub_forward[0] * 8.0, mx + 3.0, mx + size - 3.0)
    npy = clamp(upy + sub_forward[1] * 8.0, my + 3.0, my + size - 3.0)
    glColor3f(1.0, 1.0, 1.0)
    emit_quad_2d(npx - 2.0, npy - 2.0, 4.0, 4.0)
    glEnd()

    # Rotating radar sweep line
    sweep_deg = -(mission_pulse_time * 85.0) % 360.0
    glPushMatrix()
    glTranslatef(cx, cy, 0.0)
    glRotatef(sweep_deg, 0.0, 0.0, 1.0)
    glBegin(GL_QUADS)
    glColor3f(0.14, 0.56, 0.64)
    emit_quad_2d(-1.0, 0.0, 2.0, half - 4.0)
    glEnd()
    glPopMatrix()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

    draw_text(mx + 44, my + size + 8, "SONAR")


def draw_panel_box(x, y, w, h, border_col, bg_col=(0.03, 0.08, 0.16)):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glBegin(GL_QUADS)
    glColor3f(border_col[0], border_col[1], border_col[2])
    emit_quad_2d(x - 3, y - 3, w + 6, h + 6)
    glColor3f(bg_col[0], bg_col[1], bg_col[2])
    emit_quad_2d(x, y, w, h)
    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_damage_border():
    if damage_flash_timer <= 0.0:
        return
    t = 12.0
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glBegin(GL_QUADS)
    glColor3f(0.92, 0.14, 0.12)
    emit_quad_2d(0, 0, WINDOW_WIDTH, t)
    emit_quad_2d(0, WINDOW_HEIGHT - t, WINDOW_WIDTH, t)
    emit_quad_2d(0, 0, t, WINDOW_HEIGHT)
    emit_quad_2d(WINDOW_WIDTH - t, 0, t, WINDOW_HEIGHT)
    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_hud():
    mode_names = {
        0: "Follow",
        1: "Overview",
        2: "Cockpit",
    }
    spot_text = "ON" if spotlight_on else "OFF"
    claw_text = f"Pod #{carried_object_id}" if carried_object_id is not None else "Empty"
    mins = int(elapsed_time) // 60
    secs = int(elapsed_time) % 60

    draw_damage_border()

    # Top-left status & mission readout
    title = "UNDERWATER SUBMARINE EXPEDITION"
    if game_paused:
        title += "  [PAUSED]"
    elif boost_on:
        title += "  [TURBO]"
    draw_text(15, 768, title)
    draw_text(15, 740, f"Pos: X={sub_x:.0f} Y={sub_y:.0f} Z={sub_z:.0f} | Yaw={sub_yaw:.0f} Roll={sub_roll:.0f}")
    draw_text(15, 712, f"Cam: {mode_names[camera_mode]} | Light: {spot_text} | Claw: {claw_text}")
    draw_text(15, 684, f"Pods: {deposited_count}/{total_required_objects} | Score: {score} | Time: {mins:02d}:{secs:02d}")
    draw_progress_bar(15, 654, 240, 20)

    # Live compass hint
    if not mission_complete and not game_over:
        if carried_object_id is None:
            nearest_any, _ = find_nearest_collectible(max_radius=99999.0)
            if nearest_any is not None:
                dist_m, dir_txt = get_relative_direction_hint(nearest_any["x"], nearest_any["y"], nearest_any["z"])
                draw_text(15, 622, f"Compass -> Pod #{nearest_any['id']}: {dist_m}m ({dir_txt})")
        else:
            dist_m, dir_txt = get_relative_direction_hint(BASE_POS[0], BASE_POS[1], 40.0)
            draw_text(15, 622, f"Compass -> Research Base: {dist_m}m ({dir_txt})")

        if carried_object_id is None:
            near_obj, _ = find_nearest_collectible()
            if near_obj is not None:
                draw_text(15, 592, f"[Near Pod #{near_obj['id']} - Press F to collect]", color=(1.0, 0.90, 0.35))
            elif is_submarine_at_base():
                draw_text(15, 592, "[Docked at Base - Recharging O2 / Battery / Hull]", color=(0.35, 1.0, 0.72))
        else:
            if is_submarine_at_base():
                draw_text(15, 592, f"[At Base - Press F to deposit Pod #{carried_object_id}]", color=(0.35, 1.0, 0.72))

    if status_message and time.time() < status_message_until:
        draw_text(15, 562, status_message, color=(1.0, 0.92, 0.55))

    # Top-right survival gauges
    draw_meter_bar(785, 758, 145, 15, hull_hp, (0.20, 0.88, 0.45), (0.95, 0.25, 0.20), "HULL")
    draw_meter_bar(785, 730, 145, 15, oxygen_level, (0.22, 0.82, 1.0), (0.96, 0.32, 0.22), "O2")
    draw_meter_bar(785, 702, 145, 15, battery_level, (0.98, 0.84, 0.18), (0.95, 0.42, 0.14), "BAT")

    boost_label = "BOOST: ACTIVE" if boost_on else ("BOOST: LOW BAT" if battery_level < 10.0 else "BOOST: READY (B)")
    boost_col = (0.35, 0.98, 1.0) if boost_on else (0.78, 0.88, 0.96)
    draw_text(785, 672, boost_label, color=boost_col)

    # Right-edge depth gauge and bottom-right sonar minimap
    draw_depth_gauge()
    draw_sonar_minimap()

    # Center overlays (Mission Complete / Game Over / Pause / Help)
    if mission_complete:
        draw_panel_box(200, 340, 600, 175, (1.0, 0.86, 0.22))
        stars_txt = "*" * final_stars + " " + f"({final_stars}/3 Stars)"
        draw_text(266, 476, "MISSION COMPLETE! ALL 5 PODS DELIVERED!", color=(1.0, 0.92, 0.30))
        draw_text(340, 440, f"Time: {mins:02d}:{secs:02d}   |   Final Score: {score}")
        draw_text(382, 406, f"Expedition Rating: {stars_txt}", color=(0.35, 1.0, 0.72))
        draw_text(360, 366, "Press R to launch a new expedition")
    elif game_over:
        draw_panel_box(235, 350, 530, 155, (0.95, 0.22, 0.20))
        draw_text(415, 468, "EXPEDITION FAILED", color=(1.0, 0.35, 0.30))
        draw_text(350, 434, game_over_reason)
        draw_text(330, 402, f"Pods Delivered: {deposited_count}/{total_required_objects}  |  Score: {score}")
        draw_text(385, 368, "Press R to retry mission")
    elif game_paused:
        draw_panel_box(315, 390, 370, 95, (0.22, 0.78, 0.92))
        draw_text(440, 448, "GAME PAUSED", color=(0.40, 0.95, 1.0))
        draw_text(352, 412, "Press P to resume  |  R to reset")
    elif show_help:
        draw_panel_box(180, 270, 640, 275, (0.22, 0.78, 0.92))
        draw_text(378, 512, "SUBMARINE CONTROLS & TIPS", color=(0.40, 0.95, 1.0))
        draw_text(205, 478, "W / S : Forward / Reverse     |  A / D : Steer Left / Right")
        draw_text(205, 450, "Space / C : Rise / Descend    |  Q / E : 360-deg Roll")
        draw_text(205, 422, "B : Toggle Turbo Boost        |  L : Toggle Flashlight")
        draw_text(205, 394, "F : Claw Collect / Deposit    |  P : Pause  |  R : Reset")
        draw_text(205, 366, "Arrows / Right-Click : Orbit & Switch Camera Modes")
        draw_text(205, 330, "TIP: Watch Oxygen, Battery & Hull! Dock at the cyan Base")
        draw_text(205, 304, "     to recharge systems, and avoid sea mines & sharks.")
        draw_text(390, 278, "Press H to close help", color=(1.0, 0.90, 0.35))

    # Bottom control legend
    draw_text(15, 38, "WASD: Move/Steer | Space/C: Up/Down | Q/E: Roll | B: Boost | L: Light | F: Claw")
    draw_text(15, 14, "Arrows/Right-Click: Cam | P: Pause | H: Help | R: Reset/Restart")


# Input callbacks
def keyboardListener(key, x, y):
    global game_paused, show_help
    k = key.lower()

    if k == b'p':
        if not game_over and not mission_complete:
            game_paused = not game_paused
        glutPostRedisplay()
        return
    if k == b'h':
        show_help = not show_help
        glutPostRedisplay()
        return
    if k == b'r':
        reset_submarine()
        glutPostRedisplay()
        return

    if game_paused or game_over:
        glutPostRedisplay()
        return

    if k == b'w':
        move_submarine_forward(1.0)
    elif k == b's':
        move_submarine_forward(-1.0)
    elif k == b'a':
        steer_submarine(1.0)
    elif k == b'd':
        steer_submarine(-1.0)
    elif k == b' ':
        move_submarine_vertical(1.0)
    elif k == b'c':
        move_submarine_vertical(-1.0)
    elif k == b'q':
        roll_submarine(-1.0)
    elif k == b'e':
        roll_submarine(1.0)
    elif k == b'b':
        toggle_boost()
    elif k == b'l':
        toggle_spotlight()
    elif k == b'f':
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


# Main loop callbacks
def idle():
    global last_frame_time
    now = time.time()
    dt = clamp(now - last_frame_time, 0.0, 0.05)
    last_frame_time = now

    if not game_paused:
        update_sub_systems(dt, now)
        update_survival(dt)
        update_hazards(dt)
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
    glutCreateWindow(b"Underwater Submarine Expedition")

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()


if __name__ == "__main__":
    main()
