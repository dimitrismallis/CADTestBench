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
        base_length = 0.337772
        base_width = 0.75
        base_height = 0.021792
        margin = 0.01816
    
        # Outer rectangle (base)
        # Inner rectangle (cutout): leaves margin on both sides and the top
        cutout_length = base_length - 2 * margin
        cutout_width = base_width - margin  # margin only on top, not bottom
    
        # The cutout is centered in X, but shifted in Y to leave margin at top
        # The center of the cutout should be shifted downward by (margin/2)
        cutout_center_y = - (margin / 2)
    
        # Create the U-shaped sketch and extrude
        u_shape = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .center(0, cutout_center_y)
            .rect(cutout_length, cutout_width)
            .extrude(base_height)
        )
    
        return u_shape
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00672098/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00672098/gpt_generated.step')
