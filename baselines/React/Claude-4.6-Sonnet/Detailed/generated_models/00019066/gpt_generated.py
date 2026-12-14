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
        base_length = 0.345
        base_width = 0.0024
        base_height = 0.001  # marginal extrusion
    
        # Rod dimensions: 0.00375 x 0.75 x 0.0075
        # The rod points upward, so height = 0.75
        rod_x = 0.00375
        rod_height = 0.75
        rod_z = 0.0075
    
        # Create the base extruded rectangle
        # Centered at origin by default
        base = (
            cq.Workplane("XY")
            .box(base_length, base_width, base_height, centered=True)
        )
    
        # The corner of the base rectangle (centered at origin):
        # Corner is at (±base_length/2, ±base_width/2, base_height/2)
        # Place rod at one corner, e.g., (+x, +y) corner
        corner_x = base_length / 2 - rod_x / 2
        corner_y = base_width / 2 - rod_z / 2
        rod_z_center = base_height / 2 + rod_height / 2
    
        # Create the rod
        rod = (
            cq.Workplane("XY")
            .box(rod_x, rod_z, rod_height, centered=True)
            .translate((corner_x, corner_y, rod_z_center))
        )
    
        # Combine base and rod
        result = base.union(rod)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00019066/gpt_generated.stl')
