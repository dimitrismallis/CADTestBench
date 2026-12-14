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
        # --- Parameters (mm) ---
        bottom_width = 60.0   # longer base
        top_width = 30.0      # shorter base
        trap_height = 25.0    # distance between bases (in sketch plane)
        prism_height = 40.0   # extrusion height (+Z)
    
        # Corner points of an isosceles trapezoid centered on X=0
        # Using Y as "vertical" in the sketch plane:
        p1 = (-bottom_width / 2, 0)               # bottom-left
        p2 = ( bottom_width / 2, 0)               # bottom-right
        p3 = ( top_width / 2, trap_height)        # top-right
        p4 = (-top_width / 2, trap_height)        # top-left
    
        trapezoid_prism = (
            cq.Workplane("XY")
            .polyline([p1, p2, p3, p4])
            .close()
            .extrude(prism_height)
        )
    
        return trapezoid_prism
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00985494/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00985494/gpt_generated.step')
