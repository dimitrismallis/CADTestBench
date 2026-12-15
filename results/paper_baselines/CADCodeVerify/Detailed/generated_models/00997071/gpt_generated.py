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
        main_length = 0.636792
        main_width = 0.56638
        tab_width = 0.141509
        tab_extension = 0.113207
        tab_length = main_length + 2 * tab_extension
        height = 0.099057
        hole_diameter = 0.318396
    
        # Calculate tab Y offset from center
        tab_y_offset = (main_width / 2) + (tab_width / 2)
    
        # Start sketching on XY plane
        wp = (
            cq.Workplane("XY")
            # Main rectangle
            .rect(main_length, main_width)
            # Top tab
            .center(0, tab_y_offset)
            .rect(tab_length, tab_width)
            # Bottom tab
            .center(0, -2 * tab_y_offset)
            .rect(tab_length, tab_width)
        )
    
        # Extrude the combined profile
        solid = wp.extrude(height)
    
        # Cut the central hole from the top face only
        result = (
            solid
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997071/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997071/gpt_generated.step')
