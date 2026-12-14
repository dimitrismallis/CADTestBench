import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    from cadquery import selectors
    
    
    def _sector_wire_on_workplane(wp: cq.Workplane, r: float, angle_deg: float) -> cq.Workplane:
        half = math.radians(angle_deg) / 2.0
        p1 = (r * math.cos(-half), r * math.sin(-half))
        p2 = (r * math.cos(half), r * math.sin(half))
        return (
            wp.moveTo(0, 0)
            .lineTo(p1[0], p1[1])
            .threePointArc((r, 0), (p2[0], p2[1]))
            .close()
        )
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        r_outer = 0.18
        r_inner = 0.179  # marginally smaller for hollow
        sector_angle = 20.0  # minor sector angle (not specified)
    
        path_w = 0.0075
        path_h = 0.750037
        path_center = (-0.00375, 0.0)
    
        # --- Path wire on XY ---
        path_wire = (
            cq.Workplane("XY")
            .center(*path_center)
            .rect(path_w, path_h)
            .wire()
            .val()
        )
    
        # --- Outer sweep (sector on XZ) along rectangular path ---
        outer = _sector_wire_on_workplane(cq.Workplane("XZ"), r_outer, sector_angle).sweep(
            path_wire, makeSolid=True, isFrenet=False
        )
    
        # --- Create inner sector sketch on a single top planar face and cut through ---
        # Strategy: select all planar faces at maximum Z, then pick the largest-area one.
        hollowed = (
            outer
            .faces(">Z")
            .faces("%PLANE")
            .faces(selectors.AreaNthSelector(-1))
            .workplane(centerOption="CenterOfMass")
            .transformed(rotate=cq.Vector(90, 0, 0))  # align sketch plane to global XZ
        )
        hollowed = _sector_wire_on_workplane(hollowed, r_inner, sector_angle).cutThruAll()
    
        # --- Final transform ---
        result = (
            hollowed
            .translate((0.180047, -0.375015, 0.0))
            .rotate((0, 0, 0), (0, 0, 1), 180)
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00684841/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00684841/gpt_generated.step')
