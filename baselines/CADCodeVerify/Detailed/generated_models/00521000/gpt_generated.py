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
        height = 0.010714
        outer_d = 1.5
        inner_d = outer_d - 0.342858
        hole_d = 0.105429
    
        # Calculate the radius for the holes' centers
        ring_thickness = (outer_d - inner_d)
        hole_radius = (outer_d / 2) - (ring_thickness / 4)
    
        # Create the ring
        ring = (
            cq.Workplane("XY")
            .cylinder(height, outer_d / 2)
            .cut(
                cq.Workplane("XY").cylinder(height + 0.001, inner_d / 2)
            )
        )
    
        # Create the three holes in a triangular formation
        angles_deg = [0, 120, 240]
        hole_centers = [
            (
                hole_radius * math.cos(math.radians(a)),
                hole_radius * math.sin(math.radians(a))
            )
            for a in angles_deg
        ]
    
        ring_with_holes = (
            ring
            .faces(">Z").workplane()
            .pushPoints(hole_centers)
            .hole(hole_d)
        )
    
        # Rotate the final object by -90 degrees around Z
        final_result = ring_with_holes.rotate((0,0,0), (0,0,1), -90)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521000/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521000/gpt_generated.step')
