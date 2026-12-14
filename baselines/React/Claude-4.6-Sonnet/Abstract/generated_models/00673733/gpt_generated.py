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
        outer_radius = 30.0      # Radius of the outer (larger) circle
        inner_radius = 24.0      # Radius of the inner (smaller) circle
        offset = 18.0            # Horizontal offset of the inner circle
        extrude_depth = 10.0     # Extrusion depth
    
        # Create the outer cylinder (full moon shape)
        outer = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(extrude_depth)
        )
    
        # Create the inner cylinder offset to one side (the "bite" taken out)
        inner = (
            cq.Workplane("XY")
            .transformed(offset=cq.Vector(offset, 0, -1))
            .circle(inner_radius)
            .extrude(extrude_depth + 2)  # slightly taller to ensure clean cut
        )
    
        # Subtract the inner cylinder from the outer to create crescent
        result = outer.cut(inner)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00673733/gpt_generated.stl')
