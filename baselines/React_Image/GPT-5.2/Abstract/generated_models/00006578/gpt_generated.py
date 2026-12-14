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
        plate_length = 80.0   # X size
        plate_width  = 50.0   # Y size
        plate_thk    = 5.0    # Z thickness
    
        hole_d = 4.0          # hole diameter
        edge_margin = 7.0     # distance from each edge to hole center
    
        # --- Model ---
        result = (
            cq.Workplane("XY")
            .box(plate_length, plate_width, plate_thk, centered=(True, True, False))  # bottom at Z=0
            .faces(">Z").workplane(centerOption="CenterOfMass")
            # Construction rectangle defines the 4 corner hole locations (inset by margin)
            .rect(plate_length - 2 * edge_margin, plate_width - 2 * edge_margin, forConstruction=True)
            .vertices()
            .hole(hole_d)  # through-hole (default depth=None => thru all)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00006578/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00006578/gpt_generated.step')
