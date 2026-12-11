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
        cyl_d = 40      # Cylinder diameter
        cyl_h = 10      # Cylinder height
        center_hole_d = cyl_d / 8  # Central hole diameter
        small_hole_d = cyl_d / 16  # Smaller holes diameter
        tri_radius = cyl_d / 4     # Distance from center to small holes
    
        # Create main cylinder
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_d / 2)
    
        # Central through-hole
        result = result.faces(">Z").workplane().hole(center_hole_d)
    
        # Positions for three holes in triangular formation
        angles_deg = [0, 120, 240]
        points = [
            (
                tri_radius * math.cos(math.radians(a)),
                tri_radius * math.sin(math.radians(a))
            )
            for a in angles_deg
        ]
    
        # Drill three smaller holes through the cylinder
        result = (
            result
            .faces(">Z")
            .workplane()
            .pushPoints(points)
            .hole(small_hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997300/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997300/gpt_generated.step')
