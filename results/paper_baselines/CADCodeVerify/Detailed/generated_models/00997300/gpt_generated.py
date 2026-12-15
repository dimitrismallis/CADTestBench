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
        # Parameters
        cyl_height = 0.375
        cyl_diam = 1.5
        center_hole_diam = 0.1875
        small_hole_diam = 0.1125
        small_hole_offset = 0.24375  # radial distance from center
    
        # Main cylinder
        result = (
            cq.Workplane("XY")
            .cylinder(cyl_height, cyl_diam / 2)
        )
    
        # Central hole
        result = (
            result
            .faces(">Z").workplane()
            .hole(center_hole_diam)
        )
    
        # Three smaller holes in triangular formation
        # Use polar array (circular array) at specified radius
        angles = [0, 120, 240]
        points = [
            (
                small_hole_offset * math.cos(math.radians(a)),
                small_hole_offset * math.sin(math.radians(a))
            )
            for a in angles
        ]
    
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints(points)
            .hole(small_hole_diam)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997300/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997300/gpt_generated.step')
