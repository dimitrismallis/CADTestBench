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
        # Outer dimensions
        outer_size = 1.5
        outer_fillet = 0.157235
        height = 0.655147
    
        # Inner dimensions
        inner_size = 1.44759
        inner_fillet = 0.13103
    
        # Create outer box with fillets
        outer = (
            cq.Workplane("XY")
            .rect(outer_size, outer_size)
            .extrude(height)
            .edges("|Z")
            .fillet(outer_fillet)
        )
    
        # Create inner cutout with fillets
        inner = (
            cq.Workplane("XY")
            .rect(inner_size, inner_size)
            .extrude(height)
            .edges("|Z")
            .fillet(inner_fillet)
        )
    
        # Subtract inner from outer to create mold
        mold = outer.cut(inner)
    
        # Center the mold vertically
        mold = mold.translate((0, 0, -height/2))
    
        return mold
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997753/gpt_generated.stl')
