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
        rect_length = 80  # length of the straight section (excluding semicircles)
        width = 20        # width of the plate
        thickness = 4     # extrusion thickness
        end_radius = width / 2  # radius for semicircular ends
        hole_diameter = 7       # diameter of holes
        hole_offset = 0         # holes at the center of each semicircle
    
        # Sketch the profile: rectangle with semicircular ends
        # The total length is rect_length + 2*end_radius
        total_length = rect_length + 2 * end_radius
    
        # Start at left center, draw right, add semicircles at each end
        profile = (
            cq.Workplane("XY")
            .moveTo(-rect_length/2, -width/2)
            .hLine(rect_length)
            .threePointArc((rect_length/2 + end_radius, 0), (rect_length/2, width/2))
            .hLine(-rect_length)
            .threePointArc((-rect_length/2 - end_radius, 0), (-rect_length/2, -width/2))
            .close()
        )
    
        # Extrude the profile
        solid = profile.extrude(thickness)
    
        # Add holes at the center of each semicircular end
        # The centers are at (-rect_length/2, 0) and (+rect_length/2, 0)
        holes = (
            solid.faces(">Z")
            .workplane()
            .pushPoints([
                (-rect_length/2, 0),
                (rect_length/2, 0)
            ])
            .hole(hole_diameter)
        )
    
        return holes
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00032961/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00032961/gpt_generated.step')
