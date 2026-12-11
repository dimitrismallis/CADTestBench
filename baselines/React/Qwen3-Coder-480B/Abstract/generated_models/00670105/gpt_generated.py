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
        # Create a pentagon where the lower part is rectangular
        # This represents a "house" shape: rectangle with a triangle on top
        # Define the points for the pentagon
        points = [
            (-20, 0),    # Bottom left corner
            (20, 0),     # Bottom right corner
            (20, 30),    # Upper right corner of rectangle
            (0, 40),     # Peak of triangle (roof)
            (-20, 30)    # Upper left corner of rectangle
        ]
    
        # Create the pentagon and extrude it
        result = (
            cq.Workplane("XY")
            .polyline(points)
            .close()
            .extrude(10)  # Extrude to create prism
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00670105/gpt_generated.stl')
