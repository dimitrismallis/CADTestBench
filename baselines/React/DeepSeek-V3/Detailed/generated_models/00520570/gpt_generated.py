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
        # Convert dimensions from meters to millimeters
        base_width = 0.767871 * 1000
        top_width = 1.04978 * 1000
        height = 0.576632 * 1000
        length = 0.012814 * 1000
    
        # Calculate the angle for the trapezoid sides
        angle = math.degrees(math.atan((top_width - base_width)/2 / height))
    
        # Create the trapezoidal profile using Sketch API
        trapezoid = (
            cq.Sketch()
            .trapezoid(top_width, height, angle)  # Using positional arguments
        )
    
        # Extrude the profile to create the 3D shape
        result = (
            cq.Workplane("XY")
            .placeSketch(trapezoid)
            .extrude(length)  # Single direction extrusion
            .translate((0, 0, length/2))  # Center along Z-axis
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00520570/gpt_generated.stl')
