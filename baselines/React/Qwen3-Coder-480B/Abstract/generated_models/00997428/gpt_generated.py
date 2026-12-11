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
        outer_diameter = 50
        inner_diameter = 40
        height = 60
        hole_depth = 50  # Less than total height
        rod_diameter = 8
        rod_length = outer_diameter + 15  # Slightly larger than cylinder diameter to extend beyond walls
    
        # Create outer cylinder
        bucket = cq.Workplane("XY").circle(outer_diameter/2).extrude(height)
    
        # Create inner hole (not going all the way through)
        bucket = bucket.faces(">Z").workplane().circle(inner_diameter/2).cutBlind(-hole_depth)
    
        # Create horizontal rod near the top
        # Position the rod at the top of the cylinder minus a small offset
        rod_z_position = height - 10
        rod = cq.Workplane("YZ", origin=(0, 0, rod_z_position)).circle(rod_diameter/2).extrude(rod_length/2, both=True)
    
        # Combine bucket and rod
        result = bucket.add(rod)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997428/gpt_generated.stl')
