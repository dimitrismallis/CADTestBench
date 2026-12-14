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
        # Create a hexagonal prism with side length 1.5 units and height 0.016238 units
        side_length = 1.5
        height = 0.016238
    
        # For a regular hexagon, the diameter (distance across flats) = 2 * side_length
        diameter = 2 * side_length
    
        # Create the hexagon sketch and extrude it
        result = cq.Workplane("XY").polygon(6, diameter).extrude(height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00009823/gpt_generated.stl')
