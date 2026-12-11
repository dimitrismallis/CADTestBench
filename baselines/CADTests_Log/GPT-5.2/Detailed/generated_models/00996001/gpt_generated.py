import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_str(bb):
        return (
            f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} "
            f"(xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
            f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f})"
        )
    
    def create_cad() -> cq.Workplane:
        # Given dimensions (units from prompt)
        t_h = 0.083333          # horizontal section thickness
        t_col = 0.416667        # upright column thickness
        extrude_h = 0.475
        hole_d = 0.1375
    
        # Choose an overall U envelope consistent with these thicknesses.
        # (This is a reasonable interpretation since the prompt doesn't provide outer span.)
        outer_w = 2.0 * t_col + t_h
        outer_h = t_col + t_h
        inner_w = outer_w - 2.0 * t_col   # should equal t_h
        inner_h = outer_h - t_h           # should equal t_col
    
        # Shift inner cut up so a bottom bar of thickness t_h remains
        inner_shift_y = t_h / 2.0
    
        # --- Step 1: Build U-profile face from outer and inner rectangle wires ---
        outer_wire = cq.Workplane("XY").rect(outer_w, outer_h).wires().val()
        inner_wire = (
            cq.Workplane("XY")
            .center(0, inner_shift_y)
            .rect(inner_w, inner_h)
            .wires()
            .val()
        )
        u_face = cq.Face.makeFromWires(outer_wire, [inner_wire])
        profile = cq.Workplane("XY").add(u_face)
    
        # --- Debug: Step 1 ---
        print("[Step 1 - U-profile] Created U-profile face from wires.")
        print(f"[Step 1 - U-profile] t_h={t_h:.6f}, t_col={t_col:.6f}")
        print(f"[Step 1 - U-profile] outer_w={outer_w:.6f}, outer_h={outer_h:.6f}, inner_w={inner_w:.6f}, inner_h={inner_h:.6f}, inner_shift_y={inner_shift_y:.6f}")
        print(f"[Step 1 - U-profile] Faces on stack: {profile.faces().size()} (expected: 1)")
        f = profile.val()
        expected_area = outer_w * outer_h - inner_w * inner_h
        print(f"[Step 1 - U-profile] Face area: {f.Area():.8f}, expected ~{expected_area:.8f}")
        print(f"[Step 1 - U-profile] {'PASS' if abs(f.Area()-expected_area)/expected_area < 1e-6 else 'MISMATCH: area unexpected'}")
    
        # --- Step 2: Extrude profile ---
        result = profile.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_vol = expected_area * extrude_h
        print(f"[Step 2 - Extrude] BoundingBox: {_bb_str(bb)}")
        print(f"[Step 2 - Extrude] Expected BB: xlen~{outer_w:.6f}, ylen~{outer_h:.6f}, zlen~{extrude_h:.6f}")
        print(f"[Step 2 - Extrude] Volume: {solid.Volume():.8f}, expected ~{expected_vol:.8f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}, Cyl faces: {result.faces('%Cylinder').size()} (expected: 0)")
        ok_dims = (abs(bb.xlen-outer_w) < 1e-4 and abs(bb.ylen-outer_h) < 1e-4 and abs(bb.zlen-extrude_h) < 1e-4)
        print(f"[Step 2 - Extrude] {'PASS' if ok_dims else 'MISMATCH: bounding box dims unexpected'}")
    
        # --- Step 3: Cut a through-hole at the center of the horizontal section (bottom bar in the U profile) ---
        # "Horizontal surface of the table" interpreted as the thin horizontal member.
        # Its centroid in Y is at y = -outer_h/2 + t_h/2.
        hole_center_y = (-outer_h / 2.0) + (t_h / 2.0)
    
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, hole_center_y)  # shift from top-face COM to the bar centerline
            .circle(hole_d / 2.0)
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        hole_r = hole_d / 2.0
        expected_vol_after = expected_vol - (math.pi * hole_r * hole_r * extrude_h)
        print(f"[Step 3 - Hole] Hole center (in XY of top workplane): x=0.000000, y={hole_center_y:.6f}")
        print(f"[Step 3 - Hole] BoundingBox: {_bb_str(bb2)} (should match Step 2)")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 3 - Hole] Volume: {solid.Volume():.8f}, expected ~{expected_vol_after:.8f}")
        ok_bb = (abs(bb2.xlen-bb.xlen)<1e-6 and abs(bb2.ylen-bb.ylen)<1e-6 and abs(bb2.zlen-bb.zlen)<1e-6)
        print(f"[Step 3 - Hole] {'PASS' if (cyl_faces==1 and ok_bb) else 'MISMATCH: hole or BB unexpected'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Dimensions
        assert abs(bb.xlen - outer_w) < TOL, f"Overall X length: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Overall Y length: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL, f"Overall Z length: expected {extrude_h}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Basic parameter sanity per prompt
        assert abs(t_h - 0.083333) < 1e-6, f"Horizontal thickness: expected 0.083333, got {t_h}"
        assert abs(t_col - 0.416667) < 1e-6, f"Column thickness: expected 0.416667, got {t_col}"
    
        # Hole checks: one cylindrical face for a simple through hole
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Check that the hole axis point is actually empty (not inside solid)
        # Use a point on the hole axis inside the part height.
        test_pt = (0, hole_center_y, extrude_h / 2.0)
        assert not solid.isInside(test_pt, tolerance=1e-7), f"Hole clearance: expected point {test_pt} to be void (not inside), but it is inside"
    
        # Volume check (relative tolerance)
        expected_area = outer_w * outer_h - inner_w * inner_h
        expected_vol = expected_area * extrude_h
        expected_vol_after = expected_vol - (math.pi * (hole_d/2.0)**2 * extrude_h)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol_after) / expected_vol_after
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol_after}, got {actual_vol} (rel_err={rel_err:.4f})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00996001/gpt_generated.stl')
