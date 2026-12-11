import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_solid(wp: cq.Workplane):
        solid = wp.val()
        bb = solid.BoundingBox()
        return bb, solid
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L_handle = 140.0
        W_handle = 24.0
        D_small_end = 36.0
        D_large_end = 44.0
        thickness = 10.0
    
        hole_small_d = 18.0
        hole_large_d = 22.0
    
        rect_len = L_handle
        xL = -rect_len / 2.0
        xR = rect_len / 2.0
    
        TOL = 1e-2
    
        # --- Step 1: Extruded rectangle (handle) ---
        handle = cq.Workplane("XY").rect(rect_len, W_handle).extrude(thickness)
    
        # --- Debug: Step 1 ---
        bb, s = _bb_solid(handle)
        print("[Step 1 - Handle extrude] BoundingBox: "
              f"x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Handle extrude] Expected: x={rect_len:.2f}, y={W_handle:.2f}, z={thickness:.2f}")
        print(f"[Step 1 - Handle extrude] Volume: {s.Volume():.2f} (expected ~{rect_len*W_handle*thickness:.2f})")
        print(f"[Step 1 - Handle extrude] Faces: {handle.faces().size()} (expected: 6)")
        ok = (abs(bb.xlen-rect_len) < TOL) and (abs(bb.ylen-W_handle) < TOL) and (abs(bb.zlen-thickness) < TOL)
        print(f"[Step 1 - Handle extrude] {'PASS' if ok else 'MISMATCH: handle dims wrong'}")
    
        # --- Step 2: Two extruded end circles (bosses) and 3D union to form wrench blank ---
        end_small = cq.Workplane("XY").center(xL, 0).circle(D_small_end / 2.0).extrude(thickness)
        end_large = cq.Workplane("XY").center(xR, 0).circle(D_large_end / 2.0).extrude(thickness)
    
        blank = handle.union(end_small).union(end_large)
    
        # --- Debug: Step 2 ---
        bb, s = _bb_solid(blank)
        expected_x = rect_len + (D_small_end / 2.0) + (D_large_end / 2.0)
        expected_y = max(W_handle, D_small_end, D_large_end)
        print("[Step 2 - Union ends] BoundingBox: "
              f"x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Union ends] Expected approx: x={expected_x:.2f}, y={expected_y:.2f}, z={thickness:.2f}")
        print(f"[Step 2 - Union ends] Volume: {s.Volume():.2f}")
        print(f"[Step 2 - Union ends] Faces: {blank.faces().size()}")
        ok = (abs(bb.xlen-expected_x) < 0.3) and (abs(bb.ylen-expected_y) < 0.3) and (abs(bb.zlen-thickness) < TOL)
        print(f"[Step 2 - Union ends] {'PASS' if ok else 'MISMATCH: overall extents unexpected'}")
    
        # --- Step 3: Cut two through holes in circular ends ---
        result = (
            blank.faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(xL, 0.0)])
            .hole(hole_small_d)
        )
        result = (
            result.faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(xR, 0.0)])
            .hole(hole_large_d)
        )
    
        # --- Debug: Step 3 ---
        bb, s = _bb_solid(result)
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 3 - Cut holes] BoundingBox: "
              f"x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Cut holes] Volume: {s.Volume():.2f}")
        print(f"[Step 3 - Cut holes] Cylindrical faces: {cyl_faces} (expected: 2)")
        print(f"[Step 3 - Cut holes] {'PASS' if cyl_faces == 2 else 'MISMATCH: expected 2 cylindrical faces'}")
    
        # --- Final object verification ---
        bb, s = _bb_solid(result)
        expected_x = rect_len + (D_small_end / 2.0) + (D_large_end / 2.0)
        expected_y = max(W_handle, D_small_end, D_large_end)
    
        assert abs(bb.zlen - thickness) < TOL, f"Thickness: expected {thickness}, got {bb.zlen}"
        assert abs(bb.xlen - expected_x) < 0.3, f"Overall X: expected ~{expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < 0.3, f"Overall Y: expected ~{expected_y}, got {bb.ylen}"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two holes), got {cyl_faces}"
    
        solid = result.val()
        faces_small = solid.facesIntersectedByLine((xL, 0, 0), (0, 0, 1))
        faces_large = solid.facesIntersectedByLine((xR, 0, 0), (0, 0, 1))
        assert len(faces_small) >= 2, f"Small-hole line intersection: expected >=2 faces, got {len(faces_small)}"
        assert len(faces_large) >= 2, f"Large-hole line intersection: expected >=2 faces, got {len(faces_large)}"
    
        # Volume sanity: blank volume should be handle + circles - overlaps, then holes removed.
        # We compare to computed blank volume - exact hole cylinder volumes.
        blank_vol = blank.val().Volume()
        holes_vol = (math.pi * (hole_small_d/2.0)**2 + math.pi * (hole_large_d/2.0)**2) * thickness
        expected_vol = blank_vol - holes_vol
        actual_vol = s.Volume()
        rel_err = abs(actual_vol - expected_vol) / max(expected_vol, 1e-9)
        assert rel_err < 0.01, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.4f})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997229/gpt_generated.stl')
