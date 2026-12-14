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
        # Page dimensions (like a standard sheet of paper, scaled down)
        page_width = 85   # mm (roughly A4 width)
        page_height = 110  # mm (roughly A4 height)
        page_thickness = 2  # mm (thin, like a page)
    
        # Hole parameters
        hole_diameter = 6   # mm
        hole_x = -page_width / 2 + 12  # 12mm from left edge
        hole_y_top = page_height / 2 - 15   # 15mm from top
        hole_y_bottom = -page_height / 2 + 15  # 15mm from bottom
    
        # Create the rectangular page
        result = (
            cq.Workplane("XY")
            .rect(page_width, page_height)
            .extrude(page_thickness)
            # Select top face and add workplane for holes
            .faces(">Z")
            .workplane()
            # Push hole positions and drill through
            .pushPoints([(hole_x, hole_y_top), (hole_x, hole_y_bottom)])
            .hole(hole_diameter)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670454/gpt_generated.stl')
