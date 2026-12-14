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
        # Create the base rectangular prism
        length = 1.0
        width = 0.1
        height = 1.25
    
        # Start with XY plane and create the prism
        prism = cq.Workplane("XY").box(length, width, height)
    
        # Create the hole dimensions
        hole_length = 0.5
        hole_width = 0.1
        hole_height = 0.075
        bottom_padding = 0.25
    
        # Calculate the position for the hole (centered horizontally, 0.25 from bottom)
        # Prism goes from -height/2 to +height/2
        # Hole bottom should be at -height/2 + bottom_padding
        # So hole center should be at (-height/2 + bottom_padding) + hole_height/2
        hole_z_position = -height/2 + bottom_padding + hole_height/2
    
        # Create the hole and cut it from the prism
        hole = (cq.Workplane("XY", origin=(0, 0, hole_z_position))
                .box(hole_length, hole_width, hole_height))
    
        # Cut the hole from the prism
        result = prism.cut(hole)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00521025/gpt_generated.stl')
