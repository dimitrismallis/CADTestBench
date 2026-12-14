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
        door_length = 100   # X dimension
        door_width = 50     # Y dimension
        door_thickness = 10 # Z dimension
    
        hinge_length = door_width       # Y dimension (same as door width for alignment)
        hinge_width = door_thickness*1.8  # Z dimension (almost twice door thickness)
        hinge_thickness = door_length/4   # X dimension (smaller than door length)
    
        # Create the door (in X-Y plane, extruded along Z)
        door = cq.Workplane("XY").box(door_length, door_width, door_thickness)
    
        # Create the hinge (in Y-Z plane, extruded along X)
        # Position it to connect to the left edge of the door (at X = -door_length/2)
        hinge = (
            cq.Workplane("YZ")
            .center(0, 0)  # Center in Y-Z plane
            .rect(hinge_length, hinge_width)
            .extrude(hinge_thickness/2, both=True)  # Extrude symmetrically
            .translate((-door_length/2 - hinge_thickness/2, 0, 0))  # Move to connect with door edge
        )
    
        # Combine the door and hinge
        result = door.union(hinge)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00524912/gpt_generated.stl')
