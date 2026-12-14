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
        # --- Parameters (units as given) ---
        base_len = 0.231564   # along X
        base_wid = 0.028954   # along Y
        base_h   = 0.926255   # along Z
    
        hole_len = 0.12897    # along X
        hole_wid = 0.479215   # (given as "height" in prompt, but for an XY sketch this is along Y)
        clearance_bottom = 0.005463  # gap between bottom (min Y) of hole and bottom (min Y) of base
    
        translate_vec = (-0.050509, -0.014477, 0.286873)
    
        # --- Base solid (centered in XY, extruded +Z from Z=0) ---
        part = (
            cq.Workplane("XY")
            .rect(base_len, base_wid)
            .extrude(base_h)
        )
    
        # --- Compute hole center position so its bottom is clearance_bottom above base bottom ---
        # Base spans Y: [-base_wid/2, +base_wid/2]
        # Hole spans Y: [yc - hole_wid/2, yc + hole_wid/2]
        # Constraint: (yc - hole_wid/2) = (-base_wid/2 + clearance_bottom)
        hole_center_y = (-base_wid / 2.0 + clearance_bottom) + hole_wid / 2.0
    
        # --- Cut the rectangular hole (cut through entire thickness in Z) ---
        part = (
            part
            .faces(">Z").workplane()
            .center(0, hole_center_y)
            .rect(hole_len, hole_wid)
            .cutThruAll()
        )
    
        # --- Final placement translation ---
        part = part.translate(translate_vec)
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00684686/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00684686/gpt_generated.step')
