import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    
    def _bb_dims(shape):
        bb = shape.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen)
    
    
    def create_cad() -> cq.Workplane:
        # Parameters
        bucket_thickness = 18.0  # extrusion height for rhombus "bucket"
        pts = [(-35.0, -12.0), (25.0, -22.0), (40.0, 16.0), (-20.0, 26.0)]  # irregular rhombus-like quad
        arm_len = 55.0
        arm_w = 18.0
        arm_h = 12.0
    
        # --- Step 1: Sketch irregular rhombus and extrude (bucket base) ---
        bucket = cq.Workplane("XY").polyline(pts).close().extrude(bucket_thickness)
    
        # --- Debug: Step 1 ---
        b1 = bucket.val()
        bb1, (x1, y1, z1) = _bb_dims(b1)
        print("[Step 1 - Rhombus extrude] BoundingBox (x,y,z): "
              f"{x1:.2f}, {y1:.2f}, {z1:.2f} (expected z~{bucket_thickness:.2f})")
        print(f"[Step 1 - Rhombus extrude] Z min/max: {bb1.zmin:.2f} / {bb1.zmax:.2f} (expected 0 / {bucket_thickness:.2f})")
        print(f"[Step 1 - Rhombus extrude] Volume: {b1.Volume():.2f} (expected > 0)")
        print(f"[Step 1 - Rhombus extrude] Faces: {bucket.faces().size()} (expected 6 for extruded quad)")
        print("[Step 1 - Rhombus extrude] "
              + ("PASS" if (abs(z1 - bucket_thickness) < 1e-3 and bucket.faces().size() == 6) else "MISMATCH: thickness or face count unexpected"))
    
        # --- Step 2: Attach rectangular prism to center of one side face (extruded edge) ---
        # Pick +X-most side face, make a COM-centered workplane on it, extrude outward.
        result = (
            bucket
            .faces(">X")
            .workplane(centerOption="CenterOfMass")
            .rect(arm_w, arm_h, centered=True)
            .extrude(arm_len, combine=True)
        )
    
        # --- Debug: Step 2 ---
        b2 = result.val()
        bb2, (x2, y2, z2) = _bb_dims(b2)
        print("[Step 2 - Arm prism attached] BoundingBox (x,y,z): "
              f"{x2:.2f}, {y2:.2f}, {z2:.2f} (expected x larger than Step 1)")
        print(f"[Step 2 - Arm prism attached] Volume: {b2.Volume():.2f} (expected > Step 1 volume)")
        print(f"[Step 2 - Arm prism attached] Faces: {result.faces().size()} (expected > 6)")
        print(f"[Step 2 - Arm prism attached] Planar faces: {result.faces('%Plane').size()} (expected all planar)")
        print("[Step 2 - Arm prism attached] "
              + ("PASS" if (x2 > x1 and b2.Volume() > b1.Volume() and result.faces('%Cylinder').size() == 0) else
                 "MISMATCH: arm may not have extended outward or unexpected cylinders"))
    
        # --- Step 3: Chamfer top edges for a bit more 'shovel lip' detail ---
        chamfer_size = 1.2
        result = result.faces(">Z").edges().chamfer(chamfer_size)
    
        # --- Debug: Step 3 ---
        b3 = result.val()
        bb3, (x3, y3, z3) = _bb_dims(b3)
        print("[Step 3 - Chamfer] BoundingBox (x,y,z): "
              f"{x3:.2f}, {y3:.2f}, {z3:.2f} (expected ~unchanged)")
        print(f"[Step 3 - Chamfer] Volume: {b3.Volume():.2f} (expected slightly less than Step 2)")
        print(f"[Step 3 - Chamfer] Faces: {result.faces().size()} (expected >= Step 2 faces)")
        print("[Step 3 - Chamfer] "
              + ("PASS" if (abs(x3 - x2) < 0.5 and abs(y3 - y2) < 0.5 and abs(z3 - z2) < 0.5 and b3.Volume() < b2.Volume()) else
                 "MISMATCH: chamfer changed outer size too much or volume not reduced"))
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # 1) Sanity: single solid, positive volume
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
        assert solid.Volume() > 0, f"Expected positive volume, got {solid.Volume()}"
    
        # 2) Bucket thickness preserved
        assert abs(bb.zlen - bucket_thickness) < 0.25, f"Expected Z thickness ~{bucket_thickness}, got {bb.zlen}"
    
        # 3) Presence of arm extension in +X direction beyond bucket original xmax
        assert bb.xmax > bb1.xmax + arm_len * 0.6, (
            f"Expected arm to extend overall xmax significantly. "
            f"Bucket xmax was {bb1.xmax:.2f}, final xmax is {bb.xmax:.2f}, arm_len={arm_len}"
        )
    
        # 4) No cylindrical faces introduced
        assert result.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        # 5) Face count increased beyond base extrusion
        assert result.faces().size() > 6, f"Expected more than 6 faces after arm/chamfer, got {result.faces().size()}"
    
        # 6) Robust inside-point check: use the center of the +X-most face (arm end face), then step inward
        end_face = result.faces(">X").val()
        end_c = end_face.CenterOfBoundBox()
        inside_arm_pt = (end_c.x - 2.0, end_c.y, end_c.z)  # step 2mm inward along -X from arm end face
        assert solid.isInside(inside_arm_pt, tolerance=1e-4), (
            f"Expected point {inside_arm_pt} to be inside the arm/solid, but it is not. "
            f"End face center was ({end_c.x:.2f}, {end_c.y:.2f}, {end_c.z:.2f})."
        )
    
        # 7) Outside point check
        outside_pt = (bb.xmin - 5.0, (bb.ymin + bb.ymax) / 2.0, (bb.zmin + bb.zmax) / 2.0)
        assert not solid.isInside(outside_pt, tolerance=1e-4), f"Expected point {outside_pt} to be outside, but it is inside."
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00999374/gpt_generated.stl')
