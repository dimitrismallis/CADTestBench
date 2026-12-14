
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create a cylinder with height=1.5 and radius=0.014425
    # CadQuery's cylinder() takes height and radius as parameters
    final_result = cq.Workplane("XY").cylinder(height=1.5, radius=0.014425)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00001411/gpt_generated.stl")