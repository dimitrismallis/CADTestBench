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
        length = 80.0   # longer dimension (X)
        width = 30.0    # shorter dimension (Y)
        height = 5.0    # small extrusion height (Z)
    
        hole_diameter = 4.0
        hole_depth = height  # through holes
    
        # Three holes aligned with the shorter side (Y direction),
        # spaced evenly across the width, positioned towards one end (near +X side)
        hole_spacing = width / 4.0  # spacing between holes along Y
        hole_x = length / 2 - 12.0  # offset towards one end (positive X side)
    
        # Create the base rectangular box
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
        )
    
        # Add three holes on the top face, aligned along Y (shorter side direction),
        # positioned towards one end of the rectangle
        result = (
            result
            .faces(">Z")
            .workplane()
            .pushPoints([
                (hole_x, -hole_spacing),
                (hole_x,  0),
                (hole_x,  hole_spacing),
            ])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00997373/gpt_generated.stl')
