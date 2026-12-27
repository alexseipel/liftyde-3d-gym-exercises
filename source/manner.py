# SPDX-License-Identifier: GPL-3.0-or-later
"""How the body goes along with every exercise. Read by life.py. An exercise that is not listed stands still but for its breath and small
shifts of weight.

    hands   where the hands go: 'path' as the exercise asks (machines, cables, floor, a bar that is pressed or pulled),
            'hang' with the shoulders (a weight in hanging or curling arms), 'chest' or 'hips' with a bar that lies there
    bar     one bar for both hands; apart: two dumbbells, how much they differ; tilt: how much the bar tips
    feet    'floor', or 'free' when the body hangs
    lying   which way the pad pushes, for a back that must stay on it
    balance a bar on the shoulders stays over the middle of the foot, the hips give way for it
    touch   how far a full breath lifts the bar that rests on the chest at p = 1, mm
    small   how much weight shifts and shoulders wander; breath: how much the ribs lift; lag: how late the trunk follows
    stance  how uneven the feet stand; set: how much the chest rises before a lift; much: size of all movements below
    full    how much of a full breath shows on the skin (1: 16 mm at the breastbone)
    beats   another tempo than in the poses
    carry   steps and jumps: the hips give way until the ground can carry the movement (carry.py). load: kg in the hands, levels: heights feet stand on,
            stride: the step of somebody who walks, m
    work    when the muscles pull, for movements with their own rhythm: [(seconds, 0 to 1), ...] over the whole round
    round   1: the poses go once round, there and back on different ways (p = .5 is the far end, 1 is the start again);
            'even': the same at one speed all the time, for walking

Movements, each a list of (what drives it, how much, how softly and how late it follows, seconds):
    pitch   hips tip forward (+) or back, degrees      back    hips go back (+) or forward, mm     up    hips rise, mm
    spine   bends forward (+) or arches, degrees       neck, head   nod forward (+), degrees
    shrug   shoulders rise, degrees                    blades  shoulder blades come together, degrees
    knees, elbows   swing outward round the line of the limb, degrees      wrist   the hand rolls round the bar, degrees
    swing   the hanging arms swing back (+) or forward, degrees      legs   hanging legs swing, degrees
Drivers: p (how far along), mid (halfway), late (the last part), reach (how far the weight is in front of the body),
    jolt (how the weight is thrown up, +, or held back), catch (it arrives at the bottom),
    effort, brace (getting set before the lift), air.
Most exercises belong to a family and only say what is different about them.
"""
SOFT, FIRM = (.15, .08), (.09, .04)

# How the figure trains altogether. Nothing swings past its place, and a movement goes there and back once per rep.
#   size    of all movements below      kick   of those driven by jolt and catch: the give when a weight is stopped
#   drift   weight shifts, wandering    lungs  how much a breath lifts shoulders and chest     set   getting set before a lift
#   sides   how much left and right differ
MANNERS = {
    'calm': dict(size=.50, kick=0, drift=.45, lungs=.50, set=.30, sides=.5),
    'loose': dict(size=.85, kick=.30, drift=.75, lungs=.75, set=.60, sides=.8),
}
UP, FRONT, BEHIND = (0, 0, 1), (0, -1, 0), (0, 1, 0)         # which way a pad pushes: from below, on the back, on the chest

# Standing with a weight in hanging or curling arms: hips and shoulders balance it, the knees give when it comes down.
STAND = dict(up=[('catch', -8, *FIRM), ('jolt', -2, *FIRM)], knees=[('catch', 1.5, *FIRM)])
CURL = dict(STAND, much=1.25, hands='hang', apart=1, back=[('reach', 9, *SOFT)], pitch=[('reach', -.7, *SOFT), ('jolt', -.5, *FIRM)], spine=[('reach', -.8, *SOFT), ('jolt', -.9, *FIRM), ('catch', 1.4, *FIRM)],
            head=[('reach', 1.6, *SOFT), ('catch', 1.5, *SOFT)], shrug=[('mid', 2.0, *FIRM), ('catch', -2, *FIRM)], swing=[('late', -4, *FIRM), ('p', -1.2, *FIRM), ('one', -.8)], blades=[('mid', 2, *SOFT)],
            elbows=[('mid', 3, *SOFT)], wrist=[('jolt', 3, *FIRM), ('late', -3, *SOFT)])
RAISE = dict(STAND, much=1.35, hands='hang', apart=1, back=[('reach', 9, *SOFT)], pitch=[('jolt', -.5, *FIRM)], spine=[('p', -1.0, *SOFT), ('jolt', -.9, *FIRM), ('catch', 1.2, *FIRM)],
             head=[('p', 1.4, *SOFT), ('catch', 1.5, *SOFT)], shrug=[('late', 3.0, *FIRM), ('catch', -2, *FIRM)], wrist=[('jolt', 3, *FIRM)])
CARRY = dict(hands='hang', apart=.6, stance=0, spine=[('jolt', -1.2, *FIRM), ('p', -.8, *SOFT)], head=[('jolt', 2.0, *SOFT), ('p', -1.2, *SOFT)], neck=[('p', -1.2, *SOFT)], shrug=[('jolt', -2.0, *FIRM)],
             knees=[('mid', 2, *SOFT)], swing=[('jolt', 2, *SOFT)], wrist=[('jolt', 2, *SOFT)])
SQUAT = dict(hands='chest', stance=.5, spine=[('jolt', -1.4, *FIRM), ('p', -1.0, *SOFT)], head=[('jolt', 2.2, *SOFT), ('p', -1.5, *SOFT)], neck=[('p', -1.5, *SOFT)], knees=[('effort', 2.5, *FIRM), ('p', 1.5, *SOFT)])
HINGE = dict(stance=.4, spine=[('jolt', 1.0, *FIRM), ('effort', -.8, *SOFT)], shrug=[('jolt', -2.0, *FIRM)], head=[('jolt', 2.0, *SOFT)], neck=[('jolt', 1.0, *SOFT)], knees=[('effort', 1.5, *FIRM)], breath=.7)
STEP = [[2.35, 1], [.15, 1], [1.45, 0], [.45, 0]]            # a step takes its time
PULL = [[1.70, 1], [.35, 1], [2.00, 0], [.45, 0]]            # a heavy bar leaves the floor slowly
# Standing at a cable: the hands stay on their line, the body leans against the pull.
CABLE = dict(STAND, back=[('effort', 9, *SOFT)], pitch=[('effort', .8, *SOFT)], spine=[('jolt', 1.0, *FIRM)], shrug=[('mid', 1.5, *FIRM)], head=[('effort', 1.2, *SOFT)], elbows=[('mid', 1.5, *SOFT)])
# Back, chest or seat on a pad: what is left are ribs, shoulders, elbows and a little of the head.
PAD = dict(lying=UP, small=.3, lag=0, stance=0, neck=[('effort', -1.0, *SOFT)], head=[('effort', 1.3, *SOFT)])
PRESS = dict(PAD, stance=1, blades=[('p', 4, *FIRM), ('one', -2)], back=[('effort', 4, *FIRM)], shrug=[('p', -2, *FIRM)], elbows=[('p', -2, *SOFT), ('effort', 2.5, *FIRM)], knees=[('effort', 3, *FIRM)])
PUSH = dict(PAD, lying=FRONT, blades=[('p', -3, *FIRM), ('one', 2)], shrug=[('mid', 1.5, *FIRM)], elbows=[('mid', 2, *SOFT)], knees=[('effort', 2, *FIRM)])
SEAT = dict(small=.35, stance=0, spine=[('p', -2.0, *SOFT), ('jolt', -.9, *FIRM)], blades=[('p', 4, *FIRM)], head=[('p', 1.6, *SOFT)], shrug=[('p', -3, *FIRM)], elbows=[('mid', 2, *SOFT)])
MACHINE_LEGS = dict(PAD, lying=FRONT, shrug=[('effort', 2, *SOFT)], elbows=[('effort', 3, *SOFT)])
HANG = dict(feet='free', small=1.2, back=[('jolt', -12, *SOFT)], legs=[('jolt', 5, *SOFT), ('p', 2, *SOFT)], head=[('p', -2.0, *SOFT)], spine=[('p', -1.2, *SOFT)], blades=[('p', 4, *FIRM)], elbows=[('mid', 2, *SOFT)], breath=.7)
PUSHUP = dict(stance=0, small=.4, breath=.4, blades=[('p', 6, *FIRM), ('one', -2)], head=[('p', -2.5, *SOFT), ('jolt', 1.5, *SOFT)], spine=[('effort', -.6, *SOFT)])

EXERCISES = {
    # barbell
    'squat': dict(SQUAT, bar=1, balance=1),
    'bench': dict(PRESS, bar=1, tilt=1, full=.6, touch=11),
    'rdl': dict(HINGE, bar=1),
    'deadlift': dict(HINGE, bar=1, beats=PULL),
    'press': dict(much=1, bar=1, tilt=1, full=.8, stance=.6, beats=[[1.30, 1], [.40, 1], [1.85, 0], [.60, 0]],
                  back=[('jolt', -9, *FIRM), ('catch', 8, *FIRM)], up=[('one', -3), ('catch', -16, *FIRM), ('jolt', -4, *FIRM)], pitch=[('jolt', 1.2, *SOFT)],
                  spine=[('jolt', 2.0, *FIRM), ('catch', 4.0, *FIRM)], neck=[('catch', 2.0, *SOFT)], head=[('jolt', 2.6, *SOFT), ('catch', 3.0, *SOFT)],
                  shrug=[('jolt', -2.5, *FIRM), ('catch', -5, *FIRM)], elbows=[('mid', -3, *SOFT)], wrist=[('jolt', 4, *FIRM), ('p', -3, *SOFT)], knees=[('catch', 2, *FIRM)]),
    'row': dict(HINGE, bar=1, tilt=.6, spine=[('p', -1.8, *FIRM), ('jolt', -.8, *FIRM)], blades=[('p', 6, *FIRM)]),
    'thrust': dict(PAD, hands='hips', bar=1, small=.2),
    'inclinebar': dict(PRESS, bar=1, tilt=1, full=.6, touch=3),
    'closegrip': dict(PRESS, corners=.12, bar=1, tilt=1, full=.6, touch=9),
    'decline': dict(PRESS, bar=1, tilt=1, full=.6, touch=9, stance=0, knees=[]),
    'frontsquat': dict(SQUAT, bar=1, balance=1, full=.6),
    'sumo': dict(HINGE, bar=1, beats=PULL),
    'trapbar': dict(HINGE, beats=PULL),
    'goodmorning': dict(HINGE, hands='chest', bar=1),
    'pendlay': dict(HINGE, bar=1, spine=[('p', -1.0, *FIRM)], blades=[('p', 6, *FIRM)], beats=[[1.10, 1], [.25, 1], [1.50, 0], [.65, 0]]),
    'tbarrow': dict(HINGE, spine=[('p', -1.5, *FIRM), ('jolt', -.8, *FIRM)], blades=[('p', 5, *FIRM)]),
    'uprightrow': dict(HINGE, bar=1, spine=[('p', -.8, *SOFT), ('jolt', -.5, *FIRM)], shrug=[], knees=[]),
    'barcurl': dict(CURL, apart=0, bar=1, swing=[('late', -3, *FIRM), ('one', -2.4)]),
    'ezcurl': dict(CURL, apart=0, bar=1, swing=[('late', -3, *FIRM), ('one', -2.4)]),
    'preacher': dict(PAD, lying=BEHIND, bar=1),
    'skullcrusher': dict(PRESS, bar=1, tilt=1, blades=[]),
    # dumbbells
    'incline': dict(PRESS, apart=1),
    'dbbench': dict(PRESS, apart=1),
    'dbpress': dict(PUSH, apart=1, shrug=[('late', 4, *FIRM)]),
    'lateral': dict(RAISE),
    'curl': dict(CURL),
    'hammer': dict(CURL),
    'split': dict(CARRY),
    'lunge': dict(CARRY, corners=.10, beats=STEP, carry=dict(load=24)),
    'dbrow': dict(stance=0, small=.6, breath=.7, spine=[('p', -1.2, *FIRM)], blades=[('p', 5, *FIRM)], head=[('jolt', 1.5, *SOFT)]),
    'dbfly': dict(PRESS, apart=1),
    'pullover': dict(PRESS, blades=[]),
    'dbstandpress': dict(STAND, much=1, apart=1, corners=.14, shrug=[('late', 4, *FIRM)], spine=[('p', -1.2, *SOFT), ('jolt', -.9, *FIRM)]),
    'arnold': dict(PUSH, apart=1, beats=[[1.45, 1], [.30, 1], [2.05, 0], [.45, 0]], shrug=[('late', 4, *FIRM)]),
    'frontraise': dict(RAISE, back=[('reach', 14, *SOFT)], spine=[('reach', -1.6, *SOFT), ('jolt', -.9, *FIRM)]),
    'reversefly': dict(HINGE, hands='hang', apart=1, spine=[('p', -1.6, *FIRM), ('jolt', -1.0, *FIRM)], blades=[('p', 5, *FIRM)]),
    'shrugs': dict(CARRY, spine=[('jolt', -.8, *FIRM)], shrug=[], head=[('p', -2, *SOFT)], neck=[('p', 1.5, *SOFT)]),
    'inclinecurl': dict(PAD, lying=FRONT, apart=1, blades=[('mid', 2, *SOFT)], wrist=[('jolt', 2, *FIRM)]),
    'concentration': dict(stance=0, small=.25, breath=.6, head=[('effort', 1.3, *SOFT)]),
    'overheaddb': dict(PAD, spine=[('p', 1.2, *SOFT), ('jolt', .8, *FIRM)]),
    'kickback': dict(stance=0, small=.25, breath=.6, head=[('effort', 1.3, *SOFT)]),
    'goblet': dict(SQUAT, full=.5),
    'dbrdl': dict(HINGE, apart=.6),
    'reverselunge': dict(CARRY, corners=.10, beats=STEP, carry=dict(load=24)),
    'walkinglunge': dict(stance=0, small=.3, breath=.7, round='even', hands='hang', apart=.4, beats=[[1.65, 1], [.25, 1], [1.65, 0], [.25, 0]], carry=dict(load=24, stride=.88)),
    'stepup': dict(CARRY, corners=.10, beats=[[1.45, 1], [.35, 1], [2.10, 0], [.50, 0]], carry=dict(load=24, levels=(0, .40))),
    'carrydb': dict(stance=0, small=.3, breath=.5, round='even', corners=.02, feet='free', hands='hang', apart=.5, beats=[[1.20, 1], [0, 1], [1.20, 0], [0, 0]]),
    # bodyweight
    'pullup': dict(HANG),
    'pushup': dict(PUSHUP),
    'dip': dict(HANG, legs=[('jolt', 4, *SOFT), ('p', -3, *SOFT)], blades=[('p', 3, *FIRM)]),
    'plank': dict(stance=0, small=.8, breath=.6, head=[('p', 2, *SOFT)]),
    'legraise': dict(HANG, back=[('p', 12, *SOFT), ('jolt', -8, *SOFT)], blades=[], legs=[('jolt', 3, *SOFT)]),
    'chinup': dict(HANG),
    'widepullup': dict(HANG),
    'invertedrow': dict(stance=0, small=.3, breath=.5, blades=[('p', 5, *FIRM)], head=[('p', -1.5, *SOFT)]),
    'inclinepushup': dict(PUSHUP),
    'declinepushup': dict(PUSHUP),
    'kneepushup': dict(PUSHUP),
    'diamondpushup': dict(PUSHUP),
    'benchdip': dict(stance=0, small=.3, breath=.7, blades=[('p', 3, *FIRM)], head=[('p', -2.0, *SOFT)]),
    'backext': dict(stance=0, hands='chest', small=.25, lag=.4, breath=.5, neck=[('jolt', 1.5, *SOFT)], head=[('jolt', 2.0, *SOFT)]),
    'bodysquat': dict(SQUAT),
    'bodylunge': dict(CARRY, corners=.10, beats=STEP, hands='hips', wrist=[], carry=dict()),
    'glutebridge': dict(PAD, small=.2),
    'burpee': dict(stance=0, small=.2, breath=.4, round='even', corners=.012, beats=[[3.53, 1], [.34, 1], [.81, 0], [.40, 0]], feet='free'),
    # core
    'crunch': dict(stance=0, hands='chest', small=.15, lag=.4, breath=.3, head=[('p', 2.5, *SOFT)]),
    'situp': dict(stance=0, hands='chest', small=.15, lag=.4, breath=.3),
    'bicyclecrunch': dict(stance=0, small=.12, lag=.3, breath=.4, beats=[[1.10, 1], [.25, 1], [1.10, 0], [.25, 0]]),
    'kneeraise': dict(HANG, back=[('p', 12, *SOFT), ('jolt', -8, *SOFT)], blades=[], legs=[('jolt', 3, *SOFT)]),
    'sideplank': dict(stance=0, small=.3, breath=.5),
    'deadbug': dict(stance=0, small=.12, lag=.3, breath=.4),
    'mountainclimber': dict(stance=0, small=.2, breath=.4, round='even', feet='free', beats=[[1.90, 1], [0, 1], [1.90, 0], [0, 0]]),
    'russiantwist': dict(stance=0, small=.15, lag=.3, breath=.4),
    'abwheel': dict(stance=0, small=.2, breath=.4),
    # machines
    'legpress': dict(MACHINE_LEGS),
    'legextension': dict(MACHINE_LEGS),
    'legcurl': dict(MACHINE_LEGS),
    'calfraise': dict(stance=0, small=.4, breath=.4, head=[('p', 1.5, *SOFT)], neck=[('jolt', 1.0, *SOFT)]),
    'chestpress': dict(PUSH),
    'machinefly': dict(PUSH),
    'reardelt': dict(PAD, lying=BEHIND, full=.5, back=[('air', 5)], blades=[('p', 5, *FIRM)]),
    'shoulderpress': dict(PUSH, shrug=[('late', 4, *FIRM)]),
    'machinerow': dict(PAD, lying=BEHIND, full=.5, back=[('air', 5)], blades=[('p', 6, *FIRM)]),
    'chestrow': dict(PAD, lying=BEHIND, full=.5, back=[('air', 5)], blades=[('p', 6, *FIRM)]),
    'assistedpullup': dict(HANG, small=.3, back=[], legs=[]),
    'hacksquat': dict(MACHINE_LEGS),
    'lyinglegcurl': dict(PAD, lying=UP, shrug=[('effort', 2, *SOFT)], elbows=[('effort', 3, *SOFT)]),
    'abduction': dict(MACHINE_LEGS),
    'adduction': dict(MACHINE_LEGS),
    'seatedcalf': dict(PAD, spine=[('p', -1.0, *SOFT)]),
    # cables
    'cablefly': dict(CABLE, spine=[('p', 1.6, *SOFT), ('jolt', 1.0, *FIRM)], blades=[('p', -5, *FIRM), ('one', 2)]),
    'facepull': dict(CABLE, blades=[('p', 6, *FIRM)], spine=[('p', -1.6, *SOFT), ('jolt', -.8, *FIRM)]),
    'pulldown': dict(SEAT),
    'seatedrow': dict(SEAT, spine=[('p', -3.0, *SOFT), ('jolt', -.8, *FIRM)]),
    'pushdown': dict(CABLE, spine=[('p', 1.4, *SOFT), ('jolt', 1.0, *FIRM)], shrug=[('p', -2.5, *FIRM)]),
    'cablelateral': dict(CABLE, corners=.14, shrug=[('late', 3, *FIRM)]),
    'straightarm': dict(CABLE, spine=[('p', 1.4, *SOFT), ('jolt', 1.0, *FIRM)]),
    'cablecurl': dict(CABLE, back=[('effort', 9, *SOFT)], pitch=[('effort', -.8, *SOFT)], spine=[('jolt', -1.0, *FIRM)]),
    'overheadtri': dict(CABLE, spine=[('p', 1.2, *SOFT), ('jolt', 1.0, *FIRM)]),
    'cablecrunch': dict(stance=0, small=.3, lag=.5, breath=.4),
}
