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
        cylinder_height = 0.381001
        cylinder_diameter = 1.5
        cylinder_radius = cylinder_diameter / 2
    
        hole_diameter = 0.060198
    
        # Create the outer cylinder by extruding a circle
        cylinder = cq.Workplane("XY").circle(cylinder_radius).extrude(cylinder_height)
    
        # Create the central hole using the hole() method
        result = cylinder.faces(">Z").workplane().hole(hole_diameter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520776/gpt_generated.stl')
