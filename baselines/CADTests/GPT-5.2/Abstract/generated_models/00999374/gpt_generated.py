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
        # Parameters
        pts = [(-30, 0), (-10, 18), (32, 6), (10, -20)]  # irregular rhombus-like quad
        base_thk = 12.0
    
        arm_len = 60.0
        arm_w = 18.0
        arm_h = 22.0
    
        # --- Step 1: Sketch irregular rhombus-like profile and extrude ---
        base = (
            cq.Workplane("XY")
            .polyline(pts).close()
            .extrude(base_thk)
        )
    
        # --- Step 2: Attach a rectangular prism to the center of one extruded edge (side face) ---
        result = (
            base
            .faces(">X").workplane(centerOption="CenterOfMass")
            .rect(arm_h, arm_w)
            .extrude(arm_len, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
    
        # Single solid after union
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Bounding boxes: base vs final (ensure arm actually increased overall extents)
        bb_base = base.val().BoundingBox()
        bb = solid.BoundingBox()
    
        # Base extents should match polyline extents in X/Y, and base thickness in Z
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        exp_base_xlen = max(xs) - min(xs)
        exp_base_ylen = max(ys) - min(ys)
    
        assert abs(bb_base.xlen - exp_base_xlen) < 0.2, (
            f"Base X len: expected ~{exp_base_xlen:.2f}, got {bb_base.xlen:.2f}"
        )
        assert abs(bb_base.ylen - exp_base_ylen) < 0.2, (
            f"Base Y len: expected ~{exp_base_ylen:.2f}, got {bb_base.ylen:.2f}"
        )
        assert abs(bb_base.zlen - base_thk) < TOL, f"Base Z len: expected {base_thk:.2f}, got {bb_base.zlen:.2f}"
    
        # Final should extend beyond base in at least one of X/Y (arm protrudes from a side face)
        assert (bb.xlen > bb_base.xlen + 1.0) or (bb.ylen > bb_base.ylen + 1.0), (
            f"Overall span increase: expected arm to increase X or Y span by >1mm; "
            f"got base (xlen={bb_base.xlen:.2f}, ylen={bb_base.ylen:.2f}) vs final (xlen={bb.xlen:.2f}, ylen={bb.ylen:.2f})"
        )
    
        # Because we used faces('>X'), arm should push bb.xmax outward
        assert bb.xmax > bb_base.xmax + 1.0, (
            f"X max increase: expected final xmax > base xmax + 1mm; got base xmax={bb_base.xmax:.2f}, final xmax={bb.xmax:.2f}"
        )
    
        # Volume check: base volume + arm volume (they meet at a face; overlap volume should be ~0)
        area2 = 0.0
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            area2 += x1 * y2 - x2 * y1
        poly_area = abs(area2) / 2.0
        base_vol = poly_area * base_thk
        arm_vol = arm_len * arm_h * arm_w
        exp_vol = base_vol + arm_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 0.03, (
            f"Volume: expected ~{exp_vol:.1f} (base {base_vol:.1f} + arm {arm_vol:.1f}), got {actual_vol:.1f}"
        )
    
        # Face-type expectations: only planar faces in this model
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        planar_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert planar_faces == total_faces, (
            f"All faces planar: expected planar_faces == total_faces, got planar_faces={planar_faces}, total_faces={total_faces}"
        )
        # Should have more faces than the base prism (which has 6)
        assert total_faces > 6, f"Total faces: expected > 6 after adding arm, got {total_faces}"
        # Sanity upper bound (avoid wildly fragmented geometry)
        assert total_faces < 40, f"Total faces: expected < 40, got {total_faces}"
    
        # Center of mass should shift toward +X due to arm on the max-X side
        com = cq.Shape.centerOfMass(solid)
        assert com.x > 0, f"Center of mass X: expected > 0 due to arm on +X side, got {com.x:.2f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00999374/gpt_generated.stl')
