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
        outer_length = 0.06   # meters -> 60mm
        outer_width  = 0.06   # meters -> 60mm
        height       = 0.75   # meters -> 750mm
        padding      = 0.0045 # meters -> 4.5mm
    
        # Convert to mm
        L = outer_length * 1000   # 60 mm
        W = outer_width  * 1000   # 60 mm
        H = height       * 1000   # 750 mm
        P = padding      * 1000   # 4.5 mm
    
        inner_L = L - 2 * P       # 60 - 9 = 51 mm
        inner_W = W - 2 * P       # 60 - 9 = 51 mm
    
        print(f"[Params] Outer: {L} x {W} x {H} mm")
        print(f"[Params] Inner: {inner_L} x {inner_W} mm (wall thickness: {P} mm)")
    
        # --- Step 1: Create outer rectangular solid ---
        result = cq.Workplane("XY").box(L, W, H)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * H
        print(f"[Step 1 - Outer box] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Outer box] Expected: {L} x {W} x {H}")
        print(f"[Step 1 - Outer box] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 1 - Outer box] Faces: {result.faces().size()} (expected: 6 for a solid box)")
        print(f"[Step 1 - Outer box] {'PASS' if abs(bb.xlen - L) < 0.01 and abs(bb.ylen - W) < 0.01 and abs(bb.zlen - H) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut inner rectangular channel to create hollow pipe ---
        result = (
            result
            .faces(">Z").workplane()
            .rect(inner_L, inner_W)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        outer_vol = L * W * H
        inner_vol  = inner_L * inner_W * H
        expected_vol = outer_vol - inner_vol
        face_count = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Hollow pipe] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Hollow pipe] Expected BBox: {L} x {W} x {H}")
        print(f"[Step 2 - Hollow pipe] Volume: {vol:.4f}")
        print(f"[Step 2 - Hollow pipe] Expected volume: {expected_vol:.4f}")
        print(f"[Step 2 - Hollow pipe] Volume diff: {abs(vol - expected_vol):.4f}")
        print(f"[Step 2 - Hollow pipe] Total faces: {face_count}")
        print(f"[Step 2 - Hollow pipe] Planar faces: {planar_faces}")
        # A rectangular pipe has:
        # - 2 top/bottom annular faces (each is a planar face with a hole)
        # - 4 outer side faces
        # - 4 inner side faces
        # Total = 10 planar faces
        print(f"[Step 2 - Hollow pipe] Expected planar faces: 10 (2 annular end caps + 4 outer + 4 inner sides)")
        print(f"[Step 2 - Hollow pipe] BBox {'PASS' if abs(bb.xlen - L) < 0.01 and abs(bb.ylen - W) < 0.01 and abs(bb.zlen - H) < 0.01 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 2 - Hollow pipe] Volume {'PASS' if abs(vol - expected_vol) < 1.0 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Hollow pipe] Faces {'PASS' if face_count == 10 else f'MISMATCH: expected 10 faces, got {face_count}'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - L) < TOL, f"X dimension: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y dimension: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z dimension: expected {H}, got {bb.zlen}"
    
        # Volume check
        outer_vol = L * W * H
        inner_vol  = inner_L * inner_W * H
        expected_vol = outer_vol - inner_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.001, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face count check: 10 planar faces for a rectangular hollow pipe
        total_faces = result.faces().size()
        assert total_faces == 10, f"Total faces: expected 10, got {total_faces}"
    
        # All faces should be planar (no curved surfaces)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 10, f"Planar faces: expected 10, got {planar_faces}"
    
        # Check top and bottom faces exist
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces >= 1, f"Top face: expected at least 1, got {top_faces}"
        assert bot_faces >= 1, f"Bottom face: expected at least 1, got {bot_faces}"
    
        # Check the pipe is hollow: a point in the center channel should be outside the solid
        center_inside = result.val().isInside((0, 0, H / 2))
        assert not center_inside, "Center of pipe channel should be outside the solid (hollow)"
    
        # Check a point in the wall is inside the solid
        wall_point_x = (L / 2 - P / 2)  # midpoint of wall thickness on +X side
        wall_inside = result.val().isInside((wall_point_x, 0, 0))
        assert wall_inside, f"Wall point ({wall_point_x}, 0, 0) should be inside the solid"
    
        print("[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670259/gpt_generated.stl')
