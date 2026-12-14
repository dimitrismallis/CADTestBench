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
        length_x = 80.0   # longer side
        width_y  = 30.0   # smaller side
        thickness = 6.0   # small extrusion
    
        hole_d = 4.0
        hole_count = 3
        hole_spacing = 8.0      # spacing along the smaller side (Y direction)
        edge_offset_x = 12.0    # move the hole line toward one end in X
        y_center = 0.0          # centered along Y
    
        # --- Base solid: sketch rectangle then extrude ---
        base = (
            cq.Workplane("XY")
            .rect(length_x, width_y)
            .extrude(thickness)
        )
    
        # --- Holes: aligned with smaller side (Y), toward one X side ---
        # Place 3 points along Y at fixed X near the -X side, then cut through.
        y_positions = [-(hole_spacing), 0.0, (hole_spacing)]
        hole_points = [(-(length_x/2 - edge_offset_x), y, 0.0) for y in y_positions]
    
        result = (
            base
            .faces(">Z").workplane()
            .pushPoints([(p[0], p[1]) for p in hole_points])
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997373/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997373/gpt_generated.step')
