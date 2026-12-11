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
        outer_radius = 15
        ring_width = 2
        inner_radius = outer_radius - ring_width
        thickness = 3  # Z thickness of the ring
    
        hole_diameter = 1  # Must be smaller than ring_width
        hole_offset = (inner_radius + outer_radius) / 2  # Place holes at mid-width of ring
    
        # Create the ring by subtracting two cylinders
        ring = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .circle(inner_radius)
            .extrude(thickness)
        )
    
        # Create three holes in a triangular formation
        # Place holes at 0, 120, 240 degrees
        angles_deg = [0, 120, 240]
        hole_centers = [
            (
                hole_offset * math.cos(math.radians(a)),
                hole_offset * math.sin(math.radians(a))
            )
            for a in angles_deg
        ]
    
        ring_with_holes = (
            ring
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(hole_centers)
            .hole(hole_diameter)
        )
    
        return ring_with_holes
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521000/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521000/gpt_generated.step')
