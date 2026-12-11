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
        # Base rectangle dimensions
        length = 0.345
        width = 0.0024
        height = 0.01  # Marginal extrusion
    
        # Create base rectangle and extrude
        base = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # Rod dimensions
        rod_length = 0.00375
        rod_width = 0.0075
        rod_height = 3 * length  # Height should be 3 times the base length = 1.035
    
        # Position rod at one corner of the base rectangle (let's use the front-right corner)
        # The base is centered at origin, so its corners are at (±length/2, ±width/2)
        # Place the rod at the (+length/2, +width/2) corner
        rod = (
            cq.Workplane("XY")
            .center(length/2 - rod_length/2, width/2 - rod_width/2)
            .rect(rod_length, rod_width)
            .extrude(rod_height)
        )
    
        # Combine base and rod
        result = base.union(rod)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00019066/gpt_generated.stl')
