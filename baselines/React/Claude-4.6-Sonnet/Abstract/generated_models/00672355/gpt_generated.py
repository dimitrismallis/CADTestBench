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
        cyl_radius = 10.0
        cyl_height = 20.0
    
        diameter = 2 * cyl_radius  # 20mm
    
        rect_width = (4.0 / 5.0) * diameter   # 16mm
        rect_height = (1.0 / 10.0) * rect_width  # 1.6mm
        rect_extrude = cyl_height / 2.0  # 10mm
    
        # Create the cylinder
        result = (
            cq.Workplane("XY")
            .circle(cyl_radius)
            .extrude(cyl_height)
            # Select the top face and create a workplane on it
            .faces(">Z")
            .workplane()
            # Draw the thin rectangle centered on the workplane origin
            .rect(rect_width, rect_height)
            # Extrude the rectangle upward
            .extrude(rect_extrude)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00672355/gpt_generated.stl')
