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
        # Parameters for the U shape
        outer_width = 40
        outer_height = 30
        wall_thickness = 8
        extrusion = 5
    
        # The inner cutout dimensions
        inner_width = outer_width - 2 * wall_thickness
        inner_height = outer_height - wall_thickness
    
        # Create the outer rectangle
        wp = cq.Workplane("XY").rect(outer_width, outer_height)
    
        # Cut the inner rectangle (shifted up by wall_thickness/2 to leave the base)
        wp = wp.extrude(extrusion)
        wp = wp.faces(">Z").workplane().transformed(offset=(0, wall_thickness/2, 0)).rect(inner_width, inner_height).cutBlind(-extrusion)
    
        return wp
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672098/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672098/gpt_generated.step')
