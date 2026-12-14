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
        # Define dimensions
        base_length = 0.037173
        height = 0.759401
        thickness = 0.015931
        wall_thickness = 0.001  # Thickness of the walls for the hollow effect
    
        # Ensure wall thickness doesn't exceed reasonable limits
        max_wall_thickness = min(base_length, height) / 3
        wall_thickness = min(wall_thickness, max_wall_thickness)
    
        # Create the outer right-angled triangle
        # Place the right angle at origin (0,0)
        # Points: (0,0), (base_length, 0), (0, height)
        outer_triangle = cq.Workplane("XY").moveTo(0, 0).lineTo(base_length, 0).lineTo(0, height).close()
    
        # Create a workplane for the result and add the outer triangle
        result = outer_triangle.extrude(thickness)
    
        # Now we need to make it hollow by cutting an inner triangle from it
        # Create the inner triangle for hollow effect, offset inward by wall_thickness
        # We'll cut this from the solid extruded shape
        inner_cut = (
            cq.Workplane("XY")
            .moveTo(wall_thickness, wall_thickness)
            .lineTo(base_length - wall_thickness, wall_thickness)
            .lineTo(wall_thickness, height - wall_thickness)
            .close()
            .extrude(thickness)
        )
    
        # Cut the inner shape from the outer shape
        result = result.cut(inner_cut)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00980412/gpt_generated.stl')
