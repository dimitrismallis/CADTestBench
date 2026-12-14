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
        length = 1.08869
        width = 0.870954
        height = 0.108869
        fillet_radius = 0.217746
        hole_diameter = 0.195965
        hole_offset_left = 0.228625
    
        # Sketch rectangle on XY, bottom left at (0,0)
        tag = (
            cq.Workplane("XY")
            .rect(length, width, centered=False)
            .extrude(height)
        )
    
        # Fillet the top two corners (at (0,width) and (length,width))
        tag = (
            tag.edges("|Z and >Y")  # vertical edges at top
            .fillet(fillet_radius)
        )
    
        # Position for the hole: offset from left, just below the top edge
        # The center Y is at width - fillet_radius (just below the fillet)
        hole_center_x = hole_offset_left
        hole_center_y = width - fillet_radius
    
        tag = (
            tag.faces(">Z")
            .workplane()
            .center(hole_center_x, hole_center_y)
            .hole(hole_diameter)
        )
    
        return tag
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670266/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670266/gpt_generated.step')
