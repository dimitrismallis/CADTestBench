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
        outer_width = 100.0  # Outer dimension of the mold
        inner_width = 80.0   # Inner dimension of the cavity
        height = 50.0        # Height of the mold
        corner_radius = 10.0 # Radius for rounded corners
    
        # Create the outer mold shape using Sketch API
        outer_profile = (
            cq.Sketch()
            .rect(outer_width, outer_width)
            .vertices()
            .fillet(corner_radius)
        )
    
        # Create the mold by extruding the outer profile
        mold = cq.Workplane("XY").placeSketch(outer_profile).extrude(height)
    
        # Create the inner cavity profile using Sketch API
        inner_profile = (
            cq.Sketch()
            .rect(inner_width, inner_width)
            .vertices()
            .fillet(corner_radius * 0.8)
        )
    
        # Create the mold with cavity by cutting the inner profile
        mold_with_cavity = (
            mold
            .faces(">Z")
            .workplane()
            .placeSketch(inner_profile)
            .cutBlind(-height)
        )
    
        return mold_with_cavity
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997753/gpt_generated.stl')
