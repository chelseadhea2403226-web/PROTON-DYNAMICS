"""Proton dynamics in a prescribed uniform magnetic field."""
from .physics import Parameters, analytical, derived, initial_state, kinetic_energy
from .numerical import simulate, rk4
