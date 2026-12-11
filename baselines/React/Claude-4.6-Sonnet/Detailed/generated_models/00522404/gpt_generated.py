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
        base_width = 0.307377   # X dimension
        base_height = 0.307377  # Z dimension
        base_depth = 0.012295   # Y extrusion (base thickness)
    
        body_width = 0.307377   # X dimension (same length)
        body_height = 0.184426  # Z dimension (approximately half of base)
        body_depth = 0.737705   # Y extrusion (main body)
    
        # Create the base: square on XZ plane, extruded along Y
        # Using XZ plane as sketch plane, extrude in Y direction
        base = (
            cq.Workplane("XZ")
            .rect(base_width, base_height)
            .extrude(base_depth)
        )
    
        # Create the body: smaller rectangle on XZ plane, extruded along Y
        # Starting at Y = base_depth (on top of the base)
        body = (
            cq.Workplane("XZ", origin=(0, base_depth, 0))
            .rect(body_width, body_height)
            .extrude(body_depth)
        )
    
        # Combine base and body
        result = base.union(body)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00522404/gpt_generated.stl')
