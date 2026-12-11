import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions (units as provided)
        length = 1.5     # X
        width  = 0.016304  # Y (very thin)
        height = 1.22283   # Z
    
        hole_d = 0.130435
        hole_count = 3
        spacing = 0.195652
    
        # Hole center: 0.433378 from the left edge along X
        x_hole = -length / 2.0 + 0.433378
    
        # "Aligned along the height" -> distribute along Z
        # Put the middle hole at Z=0 for symmetry unless otherwise specified
        z0 = -spacing  # centers at -s, 0, +s
        zs = [z0 + i * spacing for i in range(hole_count)]
    
        base = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # Drill from the +Y face through the width (axis along Y), at (X,Z) positions
        result = (
            base
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .pushPoints([(x_hole, z) for z in zs])
            .hole(hole_d)  # through-all along the workplane normal (here, -Y)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997373/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997373/gpt_generated.step')
