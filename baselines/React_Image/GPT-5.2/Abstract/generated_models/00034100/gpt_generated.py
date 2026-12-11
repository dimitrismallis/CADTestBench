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
        block_len = 80.0   # X
        block_wid = 40.0   # Y (shorter direction)
        block_thk = 12.0   # Z
    
        hole_r = 10.0
        # Place hole "above midpoint" but still leaving room to the +Y short edge
        hole_center_y = 4.0  # ensures hole top is at y=14 < y_edge=20
    
        slit_w = 1.2  # thin slit width
    
        # --- Derived geometry for slit ---
        y_edge_plus = block_wid / 2.0
        y_hole_top = hole_center_y + hole_r
    
        # Clamp to ensure a valid slit length (and keep a tiny land if needed)
        if y_hole_top >= y_edge_plus:
            hole_center_y = y_edge_plus - hole_r - 1.0
            y_hole_top = hole_center_y + hole_r
    
        slit_len_y = y_edge_plus - y_hole_top
        slit_center_y = (y_edge_plus + y_hole_top) / 2.0
    
        # --- Model ---
        base = cq.Workplane("XY").rect(block_len, block_wid).extrude(block_thk)
    
        # Circular through-hole
        part = (
            base
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, hole_center_y)
            .circle(hole_r)
            .cutThruAll()
        )
    
        # Wire-cutter slit: narrow rectangular cut from hole top tangent to +Y short edge
        part = (
            part
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, slit_center_y)
            .rect(slit_w, slit_len_y)
            .cutThruAll()
        )
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00034100/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00034100/gpt_generated.step')
