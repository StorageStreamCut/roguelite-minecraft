"""Blender 4.3.2 • assemble each stamp from the actual game quads and UV maps."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "architecture"))
from studio_kit import main

if __name__ == "__main__":
    main(
        "ruins",
        {
            "statues": (-2.47, 6.83, 1.52),
            "mourner": (-1.41, 6.46, 1.34),
            "helm": (-3.72, 6.55, 2.44),
            "graves": (-3.6, 6.22, 2.47),
            "tomb": (-5.85, 4.27, 3.8),
            "cross": (-2.74, 6.21, 1.34),
            "columns": (-3.44, 6.1, 2.6),
            "arches": (-1.65, 6.31, 1.59),
            "altar": (-2.33, 6.23, 2.4),
            "lectern": (-3.42, 6.15, 3.81),
            "stones": (-2.49, 6.64, 1.84),
            "hanging": (-3.17, 6.1, 1.59),
            "prison": (-3.45, 5.51, 2.55),
            "wall": (-1.91, 6.28, 1.22),
            "arms": (-2.17, 6.51, 1.85),
            "siege": (-3.01, 6.3, 1.83),
            "debris": (-3.14, 4.61, 4.25),
            "scrap": (-1.75, 3.08, 5.97),
            "carts": (-3.45, 5.71, 2.37),
        },
    )
