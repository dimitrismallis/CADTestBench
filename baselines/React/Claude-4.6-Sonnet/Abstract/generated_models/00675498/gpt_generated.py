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
        # Define the combined 2D profile:
        # Rectangle: 20 wide x 10 tall (smaller sides ~half of larger)
        # Right trapezoid: longer base = 10 (height of rectangle end),
        #                  shorter top = 5, attached to right end of rectangle
        #
        # Combined profile vertices (closed polygon):
        # (0,0) -> (30,0) -> (30,5) -> (20,10) -> (0,10) -> back to (0,0)
        #
        # This creates a tiered shape:
        # - Left portion: full rectangle 20x10
        # - Right portion: right trapezoid with longer base 10, shorter side 5
        #   Right angles at (20,0) and (30,0)
    
        extrude_depth = 10  # depth of extrusion
    
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(30, 0)       # bottom edge (full width)
            .lineTo(30, 5)       # right side of trapezoid (shorter side)
            .lineTo(20, 10)      # slanted top of trapezoid
            .lineTo(0, 10)       # top of rectangle
            .close()             # back to (0,0)
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00675498/gpt_generated.stl')
