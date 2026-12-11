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
        # Define a "house-shaped" pentagon:
        # Lower part is rectangular, upper part is triangular (peak)
        # 5 vertices total:
        # Bottom-left, Bottom-right, Right, Peak, Left (going around)
    
        width = 40.0      # width of the rectangular base
        rect_height = 30.0  # height of the rectangular portion
        peak_height = 20.0  # additional height for the triangular peak
        extrude_depth = 50.0  # depth of the prism
    
        # Define the 5 vertices of the pentagon (house shape):
        # Starting from bottom-left, going clockwise
        half_w = width / 2.0
    
        # Vertices:
        # 1. Bottom-left:  (-half_w, 0)
        # 2. Bottom-right: ( half_w, 0)
        # 3. Right:        ( half_w, rect_height)
        # 4. Peak (top):   ( 0,      rect_height + peak_height)
        # 5. Left:         (-half_w, rect_height)
    
        result = (
            cq.Workplane("XY")
            .moveTo(-half_w, 0)
            .lineTo(half_w, 0)
            .lineTo(half_w, rect_height)
            .lineTo(0, rect_height + peak_height)
            .lineTo(-half_w, rect_height)
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670105/gpt_generated.stl')
