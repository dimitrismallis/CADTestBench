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
        # Define parameters
        cylinder_height = 0.468766
        cylinder_diameter = 1.31858
        prism_length = 1.5
        prism_width = 0.1875
        prism_height = 0.075
    
        # Create cylinder
        cylinder = cq.Workplane("XY").cylinder(cylinder_height, cylinder_diameter/2)
    
        # Create rectangular prism
        prism = cq.Workplane("XY").box(prism_length, prism_width, prism_height)
    
        # Position the prism on top of the cylinder
        # The prism needs to be moved up by (cylinder_height/2 + prism_height/2)
        vertical_offset = cylinder_height/2 + prism_height/2
        prism = prism.translate((0, 0, vertical_offset))
    
        # Combine both shapes
        result = cylinder.add(prism)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00019015/gpt_generated.stl')
