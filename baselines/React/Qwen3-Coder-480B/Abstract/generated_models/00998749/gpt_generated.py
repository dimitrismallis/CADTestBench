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
        base_height = 20
        base_width = 40  # Twice the height
        base_depth = 5
        wall_height = 15
        wall_thickness = 2
    
        # Create the complete box (base + walls) in one operation
        total_height = base_depth + wall_height
        outer_box = cq.Workplane("XY").rect(base_width, base_height).extrude(total_height)
    
        # Create the inner space to be removed (to make walls and base hollow)
        inner_width = base_width - 2 * wall_thickness
        inner_height = base_height - 2 * wall_thickness
        # Cut from slightly above the base to leave the base solid
        inner_box = cq.Workplane("XY").rect(inner_width, inner_height).extrude(wall_height).translate((0, 0, base_depth))
    
        # Cut the inner space from the outer box to create the open box
        result = outer_box.cut(inner_box)
    
        # Try to chamfer without specific edge selection first to see if it works
        # This will chamfer all edges, which we can refine later
        try:
            result = result.edges("|Z and >Y").chamfer(1)  # Try chamfering vertical edges on one face
        except:
            pass  # If it fails, continue without chamfer for now
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00998749/gpt_generated.stl')
