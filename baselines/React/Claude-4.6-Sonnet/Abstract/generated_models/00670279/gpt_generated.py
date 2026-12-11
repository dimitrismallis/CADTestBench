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
        # Create a ring by drawing two concentric circles on the XZ plane
        # then extruding along the Y-axis
    
        outer_radius = 15.0  # outer radius of the ring
        inner_radius = 10.0  # inner radius of the ring (hole)
        extrude_length = 40.0  # length of extrusion along Y-axis
    
        # Work on the XZ plane so extrusion goes along Y-axis
        result = (
            cq.Workplane("XZ")
            .circle(outer_radius)   # outer circle
            .circle(inner_radius)   # inner circle (creates a hole when extruded)
            .extrude(extrude_length)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670279/gpt_generated.stl')
