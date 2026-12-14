"""The paper's code-generating baselines, one file per method."""
from .cadtests import CADTests
from .cadtests_log import CADTestsLog
from .react import React
from .skilled import Skilled
from .ten_shots import TenShots

# Method name (as in results/paper_baselines/) -> class, in the order of the paper table.
METHODS = {cls.name: cls for cls in (TenShots, Skilled, React, CADTests, CADTestsLog)}

__all__ = ["METHODS", "CADTests", "CADTestsLog", "React", "Skilled", "TenShots"]
