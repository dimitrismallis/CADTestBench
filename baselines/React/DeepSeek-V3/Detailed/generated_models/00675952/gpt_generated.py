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
        # Define the trapezoid parameters
        base_length = 1.49593
        top_length = 0.910569
        height = 0.382114
        x_shift = 0.026423
        extrusion_width = 0.589754
    
        # Calculate the side offsets for trapezoid
        side_offset = (base_length - top_length) / 2
    
        # Create trapezoid profile using line segments
        prism = (
            cq.Workplane("XY")
            .center(x_shift, 0)  # Apply x-axis shift
            .moveTo(-base_length/2, -height/2)  # Start at bottom left
            .hLine(base_length)  # Draw base
            .line(side_offset, height)  # Draw right side
            .hLine(-top_length)  # Draw top
            .line(-side_offset, -height)  # Draw left side
            .close()  # Close the profile
            .extrude(extrusion_width)  # Extrude to create prism
        )
    
        return prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00675952/gpt_generated.stl')
