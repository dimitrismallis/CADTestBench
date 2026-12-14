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
        outer_length = 1.5
        outer_fillet_radius = 0.157235
        inner_length = 1.44759
        inner_fillet_radius = 0.13103
        height = 0.655147
    
        # Create the outer box
        base_solid = cq.Workplane("XY").box(outer_length, outer_length, height)
    
        # Fillet the vertical edges (parallel to Z-axis) to create rounded corners
        filleted_solid = base_solid.edges("|Z").fillet(outer_fillet_radius)
    
        # Create the inner cavity as a separate solid
        inner_solid = (
            cq.Workplane("XY", origin=(0, 0, -height/2))
            .box(inner_length, inner_length, height)
            .edges("|Z")
            .fillet(inner_fillet_radius)
        )
    
        # Subtract the inner solid from the outer solid to create the hollow space
        mold = filleted_solid.cut(inner_solid)
    
        # The object is already centered since we used box which centers by default
        # But we need to adjust for the fact that the inner solid was positioned differently
        final_result = mold.translate((0, 0, height/2))
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997753/gpt_generated.stl')
