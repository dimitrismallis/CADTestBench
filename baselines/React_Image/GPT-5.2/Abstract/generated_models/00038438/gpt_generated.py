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
        # --- Parameters ---
        diag_x = 60.0   # length of horizontal diagonal (mm)
        diag_y = 30.0   # length of vertical diagonal (mm)
        height = 15.0   # extrusion height (mm)
    
        # Rhombus vertices (centered at origin): (±dx/2, 0), (0, ±dy/2)
        dx = diag_x / 2.0
        dy = diag_y / 2.0
        pts = [( dx, 0.0), (0.0,  dy), (-dx, 0.0), (0.0, -dy)]
    
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00038438/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00038438/gpt_generated.step')
