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
        # Define trapezoid dimensions
        bottom_width = 30
        top_width = 20
        height = 15
        extrusion_height = 10
    
        # Calculate half dimensions for centered trapezoid
        half_bottom = bottom_width / 2
        half_top = top_width / 2
        half_height = height / 2
    
        # Create trapezoid profile using line drawing
        result = (
            cq.Workplane("XY")
            .moveTo(-half_bottom, -half_height)  # Start at bottom left
            .lineTo(half_bottom, -half_height)   # Bottom side
            .lineTo(half_top, half_height)       # Right side
            .lineTo(-half_top, half_height)      # Top side
            .close()                             # Close back to start
            .extrude(extrusion_height)           # Extrude to create prism
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_abstract/generation_20260305_153827/generated_models/00675952/gpt_generated.stl')
