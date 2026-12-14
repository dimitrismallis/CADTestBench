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
        # --- Parameters (as given) ---
        base_len = 0.03547      # X length
        base_wid = 1.27689      # Y width
        base_h   = 0.14188      # Z height
    
        hole_len = 0.03547      # X length
        hole_wid = 0.5677508    # Y width
        padding_y = 0.047292    # gap between holes in Y
    
        y_offset = 0.111555
    
        # Symmetric hole centers along Y
        hole_center_y = padding_y / 2.0 + hole_wid / 2.0
    
        # Base plate: centered in X,Y; extruded from Z=0..base_h
        result = cq.Workplane("XY").box(base_len, base_wid, base_h, centered=(True, True, False))
    
        # Cut two rectangular holes through thickness
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(0, -hole_center_y), (0, hole_center_y)])
            .rect(hole_len, hole_wid)
            .cutThruAll()
        )
    
        # Keep as a single solid
        solid = result.findSolid()
        result = cq.Workplane("XY").newObject([solid])
    
        # Rotate for clearer visualization (does not change shape, just orientation)
        result = result.rotate((0, 0, 0), (1, 0, 0), 90)
    
        # Apply requested translation: y offset and Z-centering (based on base_h)
        # After rotation, the "thickness" is still base_h but now aligned differently in world;
        # still honor the prompt by centering in world Z by shifting -base_h/2.
        result = result.translate((0, y_offset, -base_h / 2.0))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521437/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00521437/gpt_generated.step')
