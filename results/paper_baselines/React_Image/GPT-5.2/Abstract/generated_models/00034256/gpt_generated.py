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
        outer_w = 40.0
        outer_h = 30.0
        wall = 6.0
    
        cap_overhang = 10.0
        cap_h = 10.0
    
        thickness = 12.0
    
        # Derived
        inner_w = outer_w - 2.0 * wall
        inner_h = outer_h - wall  # inner cavity spans y=wall..outer_h (open at top)
    
        if inner_w <= 0 or inner_h <= 0:
            raise ValueError("Invalid dimensions: wall too large for outer size.")
    
        cap_w = outer_w + 2.0 * cap_overhang
    
        # --- Build wires in XY and create a face with a hole (outer - inner) ---
        # Place outer rect centered at (0, outer_h/2)
        outer_wire = (
            cq.Workplane("XY")
            .center(0, outer_h / 2.0)
            .rect(outer_w, outer_h)
            .wire()
            .val()
        )
    
        # Place inner rect centered at (0, (wall+outer_h)/2)
        inner_wire = (
            cq.Workplane("XY")
            .center(0, (wall + outer_h) / 2.0)
            .rect(inner_w, inner_h)
            .wire()
            .val()
        )
    
        u_face = cq.Face.makeFromWires(outer_wire, [inner_wire])
    
        u_solid = cq.Workplane("XY").add(u_face).extrude(thickness)
    
        # --- Closing cap: a rectangle above the opening, wider than the U ---
        cap_solid = (
            cq.Workplane("XY")
            .center(0, outer_h + cap_h / 2.0)
            .rect(cap_w, cap_h)
            .extrude(thickness)
        )
    
        # Combine into final bracket
        result = u_solid.union(cap_solid)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00034256/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00034256/gpt_generated.step')
