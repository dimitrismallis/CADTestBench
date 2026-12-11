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
        length = 1.10769
        width  = 0.474725
        height = 0.18989
    
        cyl_d = 0.5 * length          # ~half the base length
        cyl_r = cyl_d / 2.0
        cyl_h = width                 # cylinder height = base width
    
        conn_xy = cyl_d               # connector box side length equal to cylinder diameter
        conn_h  = cyl_h / 2.0
    
        inner_d = 0.194358
        inner_r = inner_d / 2.0
    
        arm_pts = [
            (0.0, 0.316484),
            (-0.056, 0.483119),
            (length / 2.0, 0.613244),
            (length / 2.0, 0.434708),
        ]
    
        # --- Base ---
        part = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # --- Main cylinder (on top of base), shifted so it protrudes beyond +X side ---
        overhang = 0.20 * length
        cyl_center_x = (length / 2.0) - cyl_r + overhang
        cyl_base_z = height / 2.0
    
        cyl = (
            cq.Workplane("XY", origin=(cyl_center_x, 0, cyl_base_z))
            .circle(cyl_r)
            .extrude(cyl_h, combine=False)   # extrudes +Z from cyl_base_z
        )
        part = part.union(cyl)
    
        # --- Connector box centered on top of cylinder ---
        conn = (
            cq.Workplane("XY", origin=(cyl_center_x, 0, cyl_base_z + cyl_h))
            .box(conn_xy, conn_xy, conn_h, centered=(True, True, False))
        )
        part = part.union(conn)
    
        # --- Cuts: inner cylinder + inner box slot through cylinder+connector(+base a bit) ---
        cut_depth = height + cyl_h + conn_h + 0.2  # generous through-cut
    
        # Make cutters as solids and boolean cut them from the part (reliable context)
        inner_cyl_cutter = (
            cq.Workplane("XY", origin=(cyl_center_x, 0, -cut_depth * 0.25))
            .circle(inner_r)
            .extrude(cut_depth * 1.5, combine=False)
        )
        inner_box_cutter = (
            cq.Workplane("XY", origin=(cyl_center_x, 0, -cut_depth * 0.25))
            .rect(inner_d, inner_d)
            .extrude(cut_depth * 1.5, combine=False)
        )
    
        part = part.cut(inner_cyl_cutter).cut(inner_box_cutter)
    
        # --- Arm: closed polyline, extruded along the width of the base ---
        arm = (
            cq.Workplane("XY")
            .moveTo(arm_pts[0][0], arm_pts[0][1])
            .polyline(arm_pts[1:])
            .close()
            .extrude(width, combine=False)  # along +Z by base width
        )
    
        # Place arm so it attaches near the base region (reasonable interpretation)
        arm = arm.translate((0, -width * 0.25, 0))  # slight Y shift
    
        part = part.union(arm)
    
        # --- Final rotate/translate for presentation ---
        part = part.rotate((0, 0, 0), (1, 0, 0), 90)
    
        # Put model on Z=0
        bb = part.val().BoundingBox()
        part = part.translate((0, 0, -bb.zmin))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520638/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00520638/gpt_generated.step')
