
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    height = 0.48649
    outer_radius = 0.75
    cutout_diameter = 0.243243243243244
    
    result = (
        cq.Workplane("XY")
        .cylinder(height, outer_radius)
        .faces(">Z").workplane()
        .hole(cutout_diameter)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00001490/gpt_generated.stl")