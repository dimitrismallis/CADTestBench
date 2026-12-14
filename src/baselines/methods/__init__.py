"""The paper's code-generating baselines, one file per method."""
from .cadtests import CADTests
from .cadtests_log import CADTestsLog
from .five_shots import FiveShots
from .react import React
from .skilled import Skilled

# Method name (as in results/paper_baselines/) -> class, in the order of the paper table.
METHODS = {cls.name: cls for cls in (FiveShots, Skilled, React, CADTests, CADTestsLog)}

__all__ = ["METHODS", "CADTests", "CADTestsLog", "FiveShots", "React", "Skilled"]
