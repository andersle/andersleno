"""Calculate radial distribution functions for a Lennard-Jones fluid.

The fluid is simulated with OpenMM at a reduced density of 0.8 and
four reduced temperatures. The radial distribution functions, g(r),
are written to a text file with r (in units of sigma) in the first
column and one column with g(r) for each temperature.

OpenMM is not among the requirements of this repository. The script
can be run with uv, which then installs OpenMM in a temporary
environment:

    uv run --no-project --with openmm --with numpy python lennard_jones.py

It takes about one minute per temperature on a laptop.
"""

import numpy as np
import openmm
from openmm import unit

# Lennard-Jones parameters for argon:
SIGMA = 0.3405  # nm
EPSILON = 0.996  # kJ/mol
EPSILON_KB = 119.8  # epsilon / kB in K
MASS = 39.948  # g/mol

DENSITY = 0.8  # Reduced density (number density times sigma^3).
TEMPERATURES = (0.8, 1.0, 1.5, 2.5)  # Reduced temperatures (kB T / epsilon).
CELLS = 5  # Number of FCC unit cells in each direction (500 atoms).
OUTPUT = "lennard_jones_gr.txt"


def create_lattice(cells, box):
    """Place atoms on a face-centered cubic lattice."""
    basis = np.array(
        [[0.0, 0.0, 0.0], [0.5, 0.5, 0.0], [0.5, 0.0, 0.5], [0.0, 0.5, 0.5]]
    )
    origins = np.array(
        [
            [i, j, k]
            for i in range(cells)
            for j in range(cells)
            for k in range(cells)
        ]
    )
    positions = origins[:, np.newaxis, :] + basis[np.newaxis, :, :]
    return positions.reshape(-1, 3) * box / cells


def create_system(atoms, box):
    """Create an OpenMM system with Lennard-Jones interactions."""
    system = openmm.System()
    system.setDefaultPeriodicBoxVectors([box, 0, 0], [0, box, 0], [0, 0, box])
    force = openmm.NonbondedForce()
    force.setNonbondedMethod(openmm.NonbondedForce.CutoffPeriodic)
    force.setCutoffDistance(min(3.0 * SIGMA, 0.49 * box))
    force.setUseDispersionCorrection(True)
    for _ in range(atoms):
        system.addParticle(MASS)
        force.addParticle(0.0, SIGMA, EPSILON)
    system.addForce(force)
    return system


def simulate(temperature, equilibration=20000, frames=1000, stride=50, seed=1):
    """Run a simulation and return r (in units of sigma) and g(r).

    Args:
        temperature: The reduced temperature.
        equilibration: The number of steps to run before sampling.
        frames: The number of configurations used for g(r).
        stride: The number of steps between the configurations.
        seed: The seed for the random number generators.
    """
    atoms = 4 * CELLS**3
    box = (atoms / DENSITY) ** (1.0 / 3.0) * SIGMA

    # Langevin dynamics with a friction of 1/ps and a time step of 5 fs:
    integrator = openmm.LangevinMiddleIntegrator(
        temperature * EPSILON_KB, 1.0, 0.005
    )
    integrator.setRandomNumberSeed(seed)
    context = openmm.Context(
        create_system(atoms, box),
        integrator,
        openmm.Platform.getPlatformByName("CPU"),
    )
    context.setPositions(create_lattice(CELLS, box))
    context.setVelocitiesToTemperature(temperature * EPSILON_KB, seed)
    integrator.step(equilibration)

    # Histogram of the distances, up to half the box length:
    bins = np.linspace(0.0, box / 2.0, 501)
    histogram = np.zeros(len(bins) - 1)
    pairs = np.triu_indices(atoms, k=1)
    for _ in range(frames):
        integrator.step(stride)
        state = context.getState(getPositions=True)
        positions = state.getPositions(asNumpy=True).value_in_unit(
            unit.nanometer
        )
        delta = positions[:, np.newaxis, :] - positions[np.newaxis, :, :]
        delta -= box * np.round(delta / box)  # Periodic boundaries.
        distance = np.sqrt((delta**2).sum(axis=-1))[pairs]
        histogram += np.histogram(distance, bins=bins)[0]

    # Normalise with the number of pairs expected for an ideal gas:
    shell = 4.0 / 3.0 * np.pi * (bins[1:] ** 3 - bins[:-1] ** 3)
    ideal = shell * atoms / box**3 * atoms / 2.0
    r = 0.5 * (bins[1:] + bins[:-1])
    return r / SIGMA, histogram / (ideal * frames)


def main():
    """Run the simulations and store the results."""
    columns = []
    for temperature in TEMPERATURES:
        r, g = simulate(temperature)
        columns.append(g)
        print(
            f"T* = {temperature}: the first peak is {g.max():.2f} "
            f"at r/sigma = {r[g.argmax()]:.2f}"
        )
    header = (
        "Radial distribution functions for a Lennard-Jones fluid at a\n"
        f"reduced density of {DENSITY}. Made by lennard_jones.py.\n"
        "r/sigma " + " ".join(f"g(r),T*={i}" for i in TEMPERATURES)
    )
    np.savetxt(OUTPUT, np.column_stack([r, *columns]), fmt="%.5f", header=header)


if __name__ == "__main__":
    main()
