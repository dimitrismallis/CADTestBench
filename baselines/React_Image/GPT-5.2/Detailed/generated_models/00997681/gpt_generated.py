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
        # Dimensions (units as given)
        length = 0.058594
        width  = 0.75
        height = 0.216797
    
        # Fillet radius per spec
        fillet_r = height - 0.1875  # 0.029297
    
        # Create 2D sketch and fillet ONLY the two vertices on one long edge (y = +width/2)
        # In the sketch, the top edge is at y=+width/2. The two corners there are the last two
        # vertices when sorted by Y then X, so we select vertices with max Y (top edge) and fillet them.
        sk = (
            cq.Sketch()
            .rect(length, width)
            .vertices(">Y")
            .fillet(fillet_r)
        )
    
        # Extrude into 3D
        result = cq.Workplane("XY").placeSketch(sk).extrude(height)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997681/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00997681/gpt_generated.step')
