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
        hex_flat_to_flat = 60.0     # distance between opposite sides of hex
        hex_height = 20.0
    
        square_side = 28.0          # smaller than hex top footprint
        square_height = 18.0
        square_rotation_deg = 45.0  # ensures not parallel to hex edges (which are at 0/60/120 deg)
    
        # Regular hexagon defined by its circumscribed circle diameter.
        # For a regular hexagon: flat-to-flat = sqrt(3) * Rcircum, where Rcircum is circumradius.
        # CadQuery polygon(diameter=...) expects diameter of circumscribed circle = 2*Rcircum.
        r_circum = hex_flat_to_flat / math.sqrt(3.0)
        hex_circum_diam = 2.0 * r_circum
    
        base = (
            cq.Workplane("XY")
            .polygon(6, hex_circum_diam)
            .extrude(hex_height)
        )
    
        top = (
            base
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(square_side, square_side)
            .rotate((0, 0, 0), (0, 0, 1), square_rotation_deg)
            .extrude(square_height)
        )
    
        return top
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997785/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00997785/gpt_generated.step')
