import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        outer_len = 200.0   # X
        outer_wid = 40.0    # Y
        outer_h   = 30.0    # Z
        wall      = 3.0     # uniform wall thickness
    
        inner_len = outer_len - 2 * wall
        inner_wid = outer_wid - 2 * wall
        inner_h   = outer_h   # through opening (pipe), so inner cut spans full height
    
        # Tolerances for checks
        TOL = 1e-2
    
        # --- Step 1: Outer rectangular prism ---
        result = cq.Workplane("XY").box(outer_len, outer_wid, outer_h, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_outer_vol = outer_len * outer_wid * outer_h
        print("[Step 1 - Outer box] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} "
              f"(expected {outer_len:.2f}, {outer_wid:.2f}, {outer_h:.2f})")
        print(f"[Step 1 - Outer box] Volume: {s1.Volume():.2f} (expected {expected_outer_vol:.2f})")
        print(f"[Step 1 - Outer box] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Outer box] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0)")
        print("[Step 1 - Outer box] " +
              ("PASS" if (abs(bb1.xlen-outer_len) < TOL and abs(bb1.ylen-outer_wid) < TOL and abs(bb1.zlen-outer_h) < TOL
                         and abs(s1.Volume()-expected_outer_vol) / expected_outer_vol < 1e-6)
               else "MISMATCH: outer box dimensions/volume"))
    
        # --- Step 2: Cut inner rectangular prism to form pipe (through opening) ---
        # Build inner box and cut it from outer. Keep centered so walls are uniform.
        inner_cut = cq.Workplane("XY").box(inner_len, inner_wid, inner_h, centered=True)
        result = result.cut(inner_cut)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_inner_vol = inner_len * inner_wid * inner_h
        expected_final_vol = expected_outer_vol - expected_inner_vol
    
        print("[Step 2 - Hollow cut] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} "
              f"(expected unchanged {outer_len:.2f}, {outer_wid:.2f}, {outer_h:.2f})")
        print(f"[Step 2 - Hollow cut] Volume: {s2.Volume():.2f} (expected {expected_final_vol:.2f})")
        print(f"[Step 2 - Hollow cut] Faces: {result.faces().size()} (expected 10 for a simple rectangular tube)")
        print(f"[Step 2 - Hollow cut] Planar faces: {result.faces('%Plane').size()} (expected 10)")
        print(f"[Step 2 - Hollow cut] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0)")
        print("[Step 2 - Hollow cut] " +
              ("PASS" if (abs(bb2.xlen-outer_len) < TOL and abs(bb2.ylen-outer_wid) < TOL and abs(bb2.zlen-outer_h) < TOL
                         and abs(s2.Volume()-expected_final_vol) / expected_final_vol < 1e-6)
               else "MISMATCH: tube dimensions/volume"))
    
        # --- Step 3: (Optional) sanity check via line intersection (detect opening along Z) ---
        # A line through the center along +Z should hit two faces (bottom and top annulus) and *not* hit any "cap" blocking it.
        # This isn't perfect, but can flag accidental closed solid.
        faces_hit = s2.facesIntersectedByLine((0, 0, 0), (0, 0, 1))
        print(f"[Step 3 - Line check] Faces intersected by center Z-line: {len(faces_hit)} (expected 0 at exact center since hollow)")
        print("[Step 3 - Line check] " +
              ("PASS" if len(faces_hit) == 0 else "MISMATCH: centerline intersects faces (tube may not be open)"))
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
    
        # Dimensional checks
        assert abs(bb.xlen - outer_len) < TOL, f"Overall X length: expected {outer_len}, got {bb.xlen}"
        assert abs(bb.ylen - outer_wid) < TOL, f"Overall Y width: expected {outer_wid}, got {bb.ylen}"
        assert abs(bb.zlen - outer_h) < TOL, f"Overall Z height: expected {outer_h}, got {bb.zlen}"
    
        # Centered at origin checks (since centered=True)
        c = final_solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, f"Solid center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
    
        # Volume check
        assert abs(vol - expected_final_vol) / expected_final_vol < 1e-6, (
            f"Volume: expected {expected_final_vol}, got {vol}"
        )
    
        # Topology checks
        # A rectangular tube made by subtracting a same-height inner box should have 10 planar faces:
        # 4 outer sides + 4 inner sides + 2 annular (rectangular ring) faces at top/bottom.
        face_count = result.faces().size()
        planar_count = result.faces("%Plane").size()
        cyl_count = result.faces("%Cylinder").size()
        assert face_count == 10, f"Face count: expected 10, got {face_count}"
        assert planar_count == 10, f"Planar face count: expected 10, got {planar_count}"
        assert cyl_count == 0, f"Cylindrical faces: expected 0, got {cyl_count}"
    
        # Wall thickness check using bounding boxes of extreme faces:
        # Compare outer top face outer extents vs inner top face extents.
        # Select the top-most faces; there should be one outer ring face at >Z, which is planar.
        top_faces = result.faces(">Z").vals()
        assert len(top_faces) == 1, f"Top face selection (>Z): expected 1 face (ring), got {len(top_faces)}"
        top_bb = top_faces[0].BoundingBox()
        assert abs(top_bb.xlen - outer_len) < TOL and abs(top_bb.ylen - outer_wid) < TOL, (
            f"Top ring BB: expected {outer_len}x{outer_wid}, got {top_bb.xlen}x{top_bb.ylen}"
        )
    
        # Ensure the hollow region exists by checking that a point at center is NOT inside the solid,
        # while a point near the wall is inside.
        assert not final_solid.isInside((0, 0, 0), tolerance=1e-6), "Center point should be hollow (not inside solid)"
        assert final_solid.isInside((outer_len/2 - wall/2, 0, 0), tolerance=1e-6), "Point in wall should be inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670259/gpt_generated.stl')
