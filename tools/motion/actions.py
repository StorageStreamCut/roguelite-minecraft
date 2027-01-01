"""Signature poses. Times are normalized within each gesture, never combat timing."""
import mage
import priest
import ranger
import warrior
from archery import DRAW, LOOSE, archery
from sweep import sweep

CARRY = {
    "warrior": warrior.carry, "ranger": ranger.carry,
    "mage": mage.carry, "priest": priest.carry,
}
ACTIONS = {
    "warrior": {"sweep": (1.54, sweep), "cleave": (1.85, warrior.cleave),
                "guard": (1.68, warrior.guard)},
    "ranger": {"draw": (DRAW, archery, False), "loose": (LOOSE, archery, True),
               "stab": (ranger.DURATION, ranger.stab)},
    "mage": {"staff": (1.47, mage.staff), "cast": (2.43, mage.cast)},
    "priest": {"hover": (3.62, priest.hover), "turn": (1.24, priest.turn),
               "invoke": (1.48, priest.invoke), "blessing": (2.53, priest.blessing)},
}
