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
        outer_radius = 15.0
        inner_radius = 10.0
        length = 100.0
        notch_radius = outer_radius + 2  # slightly larger than outer radius to ensure clean cut
    
        # Step 1: Create a long hollow cylinder (tube)
        # Draw annular profile (ring) and extrude along Z axis
        hollow_cylinder = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .circle(inner_radius)
            .extrude(length)
        )
    
        # Step 2: Create a semi-circular cutter at the middle of the cylinder
        # The cutter is a half-cylinder oriented to cut through the tube from one side
        mid_z = length / 2.0
    
        # Create a semi-circular profile on the XZ plane at the midpoint
        # The semi-circle will cut through the wall of the hollow cylinder
        cutter = (
            cq.Workplane("XY", origin=(0, 0, mid_z))
            .moveTo(0, 0)
            .lineTo(notch_radius, 0)
            .threePointArc((0, notch_radius), (-notch_radius, 0))
            .lineTo(0, 0)
            .close()
            .extrude(outer_radius * 2)  # extrude along Z to create a thick slab
        )
    
        # Step 3: Cut the semi-circular shape from the hollow cylinder
        result = hollow_cylinder.cut(cutter)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00520402/gpt_generated.stl')
