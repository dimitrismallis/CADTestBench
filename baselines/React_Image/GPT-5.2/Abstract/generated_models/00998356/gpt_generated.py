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
    
    
    def create_cad() -> cq.Workplane:
        # ---- Parameters (mm) ----
        base_w = 80.0
        tri_h = 70.0
        thickness = 8.0
    
        bottom_fillet = 8.0
    
        top_cut_y = 52.0
        hole_d = 3.0
        hole_offset = 10.0
    
        # Triangle vertices in XY
        p_left = (-base_w / 2.0, 0.0)
        p_right = (base_w / 2.0, 0.0)
        p_top = (0.0, tri_h)
    
        # 1) Triangular prism
        part = (
            cq.Workplane("XY")
            .moveTo(*p_left)
            .lineTo(*p_right)
            .lineTo(*p_top)
            .close()
            .extrude(thickness)
        )
    
        # 2) Fillet bottom corners by selecting the vertical edge nearest each bottom corner
        # (robust against selector-chain quirks)
        # Determine approximate target points in 3D near the two bottom corners, mid-height in Z.
        z_mid = thickness / 2.0
        target_left = (p_left[0], p_left[1], z_mid)
        target_right = (p_right[0], p_right[1], z_mid)
    
        left_edge_sel = selectors.NearestToPointSelector(target_left)
        right_edge_sel = selectors.NearestToPointSelector(target_right)
    
        part = part.edges(left_edge_sel).fillet(bottom_fillet)
        part = part.edges(right_edge_sel).fillet(bottom_fillet)
    
        # 3) Truncate top: cut away everything with y > top_cut_y using a large cutter box
        cutter = (
            cq.Workplane("XY")
            .center(0, top_cut_y + tri_h)
            .box(base_w * 5.0, tri_h * 5.0, thickness * 5.0, centered=True)
        )
        part = part.cut(cutter)
    
        # 4) Holes near corners (2 bottom + 1 near top edge)
        hole_pts = [
            (p_left[0] + hole_offset, p_left[1] + hole_offset),
            (p_right[0] - hole_offset, p_right[1] + hole_offset),
            (0.0, top_cut_y - hole_offset),
        ]
    
        part = (
            part
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        return part
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998356/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00998356/gpt_generated.step')
