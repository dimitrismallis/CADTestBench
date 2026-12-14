import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Define the combined profile of square + right triangle
        # Square: (0,0), (10,0), (10,10), (0,10)
        # Right triangle attached to top of square:
        #   vertices: (0,10), (10,10), (0,20)
        #   - one leg from (0,10) to (10,10) = 10 (matches square top edge)
        #   - other leg from (0,10) to (0,20) = 10 (matches square side length)
        #   - right angle at (0,10)
        # Combined outline (removing shared edge): (0,0) -> (10,0) -> (10,10) -> (0,20) -> (0,0)
        # This is a 4-sided irregular quadrilateral (irregular rhombus)
    
        side = 10.0
        extrude_depth = 2.0
    
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(side, 0)
            .lineTo(side, side)
            .lineTo(0, 2 * side)
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00672359/gpt_generated.stl')
