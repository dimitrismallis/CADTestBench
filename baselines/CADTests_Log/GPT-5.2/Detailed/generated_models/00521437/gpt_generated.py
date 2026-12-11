import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_info(obj):
        bb = obj.BoundingBox()
        return bb, (bb.xlen, bb.ylen, bb.zlen), (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
    
    
    def create_cad() -> cq.Workplane:
        # -----------------------------
        # Parameters (units as given)
        # -----------------------------
        L = 0.03547     # overall length (X)
        W = 1.27689     # overall width  (Y)
        H = 0.14188     # overall height (Z)
    
        hole_L = 0.03547        # hole length in X (same as plate)
        hole_W = 0.5677508      # hole width in Y
        hole_depth = 0.094585   # cut depth in Z (down from top)
    
        padding = 0.047292      # gap between the two holes (in Y)
    
        y_offset = 0.111555     # final translation in +Y
    
        TOL = 1e-4
    
        # -----------------------------
        # Step 1: Base plate
        # -----------------------------
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1, (x1, y1, z1), ext1 = _bb_info(solid1)
        print("[Step 1 - Base plate]")
        print(f"  BB lens: x={x1:.6f}, y={y1:.6f}, z={z1:.6f} | expected x={L}, y={W}, z={H}")
        print(f"  Volume: {solid1.Volume():.9f} | expected ~{L*W*H:.9f}")
        print(f"  Faces: {result.faces().size()} | expected 6")
        print(
            "  PASS"
            if (abs(x1 - L) < TOL and abs(y1 - W) < TOL and abs(z1 - H) < TOL and result.faces().size() == 6)
            else "  MISMATCH: base plate dims/faces"
        )
    
        # -----------------------------
        # Step 2: Cut two symmetric rectangular pockets (holes)
        # -----------------------------
        # Place hole centers symmetrically about Y=0 with specified gap padding between them:
        # gap between inner edges = padding
        # => center-to-center distance = hole_W + padding
        dy = (hole_W + padding) / 2.0
        hole_centers = [(0.0, -dy), (0.0, dy)]
    
        # Cut from the top face down by hole_depth (blind cut)
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_centers)
            .rect(hole_L, hole_W)
            .cutBlind(-hole_depth)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2, (x2, y2, z2), ext2 = _bb_info(solid2)
        expected_removed = 2.0 * (hole_L * hole_W * hole_depth)
        expected_vol2 = L * W * H - expected_removed
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 2 - Two rectangular pocket cuts]")
        print(f"  Hole center offsets in Y: ±{dy:.6f}; expected gap padding={padding}")
        print(f"  BB lens: x={x2:.6f}, y={y2:.6f}, z={z2:.6f} | expected unchanged x={L}, y={W}, z={H}")
        print(f"  Volume: {solid2.Volume():.9f} | expected ~{expected_vol2:.9f} (base - 2 pockets)")
        print(f"  Total faces: {result.faces().size()} (should be > 6 after cuts)")
        print(f"  Cylindrical faces: {cyl_faces} | expected 0 (rectangular cuts)")
        # Soft-check that inner edges don't hit outer plate edges in Y and that holes don't touch each other
        margin_y = (W - (2 * hole_W + padding)) / 2.0
        print(f"  Computed Y margin to edges: {margin_y:.6f} (must be > 0)")
        print(
            "  PASS"
            if (abs(x2 - L) < TOL and abs(y2 - W) < TOL and abs(z2 - H) < TOL and margin_y > 0 and result.faces().size() > 6)
            else "  MISMATCH: cut dims/margins/faces"
        )
    
        # -----------------------------
        # Step 3: Translate final part
        # - Center with offset in Y (i.e., shift by +y_offset)
        # - Center in Z based on height => set bbox center Z to 0
        # -----------------------------
        solid3_pre = result.val()
        bb3_pre = solid3_pre.BoundingBox()
        z_center_pre = (bb3_pre.zmin + bb3_pre.zmax) / 2.0
        result = result.translate((0.0, y_offset, -z_center_pre))
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3, (x3, y3, z3), ext3 = _bb_info(solid3)
        center3 = solid3.Center()
        print("[Step 3 - Translation]")
        print(f"  BB lens: x={x3:.6f}, y={y3:.6f}, z={z3:.6f} | expected unchanged x={L}, y={W}, z={H}")
        print(f"  BB center after translation: ({(bb3.xmin+bb3.xmax)/2:.6f}, {(bb3.ymin+bb3.ymax)/2:.6f}, {(bb3.zmin+bb3.zmax)/2:.6f})")
        print(f"  Solid Center(): ({center3.x:.6f}, {center3.y:.6f}, {center3.z:.6f})")
        print(
            "  PASS"
            if (abs((bb3.ymin + bb3.ymax) / 2 - y_offset) < 5*TOL and abs((bb3.zmin + bb3.zmax) / 2) < 5*TOL)
            else "  MISMATCH: translation center/offset"
        )
    
        # -----------------------------
        # Final object verification
        # -----------------------------
        final_solid = result.val()
        bbF = final_solid.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bbF.xlen - L) < TOL, f"Overall X length: expected {L}, got {bbF.xlen}"
        assert abs(bbF.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bbF.ylen}"
        assert abs(bbF.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bbF.zlen}"
    
        # Translation: bbox center Y should be y_offset; bbox center Z should be ~0
        bb_center_y = (bbF.ymin + bbF.ymax) / 2.0
        bb_center_z = (bbF.zmin + bbF.zmax) / 2.0
        assert abs(bb_center_y - y_offset) < 5 * TOL, f"Y center: expected {y_offset}, got {bb_center_y}"
        assert abs(bb_center_z - 0.0) < 5 * TOL, f"Z center: expected 0, got {bb_center_z}"
    
        # Hole layout constraints: margins positive and gap equals padding (by construction)
        margin_y = (W - (2 * hole_W + padding)) / 2.0
        assert margin_y > 0, f"Y margin to edges must be > 0; computed {margin_y}"
    
        # Ensure cuts exist: face count increased, and there are no cylindrical faces (rectangular pockets)
        face_count = result.faces().size()
        assert face_count > 6, f"Faces: expected > 6 after pocket cuts, got {face_count}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume close to expected (boolean operations can introduce small tolerance differences)
        expected_removed = 2.0 * (hole_L * hole_W * hole_depth)
        expected_vol = L * W * H - expected_removed
        actual_vol = final_solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.3%})"
    
        # Sanity: points in the middle of each pocket (near the top surface) should be outside the solid.
        # Compute Z just below the top surface:
        z_top = bbF.zmax
        z_probe = z_top - hole_depth / 2.0
        for (px, py) in [(0.0, y_offset - dy), (0.0, y_offset + dy)]:
            inside = final_solid.isInside((px, py, z_probe), tolerance=1e-6)
            assert inside is False, f"Pocket probe point expected to be void (outside solid) at {(px,py,z_probe)}, but isInside returned {inside}"
    
        # And a point between pockets (in the gap) should still be solid near the top
        gap_probe_y = y_offset  # midway between the two pockets
        gap_inside = final_solid.isInside((0.0, gap_probe_y, z_top - hole_depth / 2.0), tolerance=1e-6)
        assert gap_inside is True, f"Gap probe point expected solid at {(0.0,gap_probe_y,z_top - hole_depth/2.0)}, but isInside returned {gap_inside}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00521437/gpt_generated.stl')
