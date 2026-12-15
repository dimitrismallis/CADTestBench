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
        # Parameters (mm)
        length = 80.0
        width = 50.0
        height = 15.0
        edge_fillet = 8.0
    
        # Keep fillet reasonable relative to part size
        edge_fillet = min(edge_fillet, 0.49 * min(length, width))
    
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
            # Fillet the vertical edges to match "round, filleted edges"
            .edges("|Z")
            .fillet(edge_fillet)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681463/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00681463/gpt_generated.step')
