import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (proportional, as requested) ---
        H = 60.0                     # base rectangle height (Y)
        W = 2.0 * H                  # base rectangle width (X)
        D = H / 4.0                  # extrusion depth (Z)
    
        hole_w = (5.0 / 12.0) * W    # each hole width
        hole_h = (7.0 / 10.0) * H    # each hole height
        corner_r = min(hole_w, hole_h) * 0.08  # rounded corner radius
    
        gap = 0.12 * W
        half_center_spacing = (hole_w / 2.0) + (gap / 2.0)
    
        side_margin = (W - (2 * hole_w + gap)) / 2.0
        top_bottom_margin = (H - hole_h) / 2.0
    
        print("[Step 0 - Params] W x H x D = "
              f"{W:.2f} x {H:.2f} x {D:.2f}")
        print("[Step 0 - Params] Hole w x h = "
              f"{hole_w:.2f} x {hole_h:.2f}, corner_r={corner_r:.2f}")
        print("[Step 0 - Params] gap={:.2f}, side_margin={:.2f}, top_bottom_margin={:.2f}".format(
            gap, side_margin, top_bottom_margin
        ))
        print("[Step 0 - Params] {}".format(
            "PASS" if (side_margin > 0 and top_bottom_margin > 0 and corner_r > 0) else "MISMATCH: invalid derived params"
        ))
    
        # --- Step 1: Create the main block ---
        result = cq.Workplane("XY").box(W, H, D, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        print(f"[Step 1 - Base block] BoundingBox (x,y,z)=({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) "
              f"expected=({W:.2f}, {H:.2f}, {D:.2f})")
        print(f"[Step 1 - Base block] Volume={s1.Volume():.2f} expected={(W*H*D):.2f}")
        print(f"[Step 1 - Base block] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Base block] {'PASS' if (abs(bb1.xlen-W)<1e-6 and abs(bb1.ylen-H)<1e-6 and abs(bb1.zlen-D)<1e-6) else 'MISMATCH: base dims'}")
    
        # --- Step 2: Create a rounded-rectangle sketch to use as the hole profile ---
        hole_sk = (
            cq.Sketch()
            .rect(hole_w, hole_h)
            .vertices()
            .fillet(corner_r)
        )
    
        # --- Debug: Step 2 ---
        print(f"[Step 2 - Hole sketch] Using Sketch rounded-rect: w={hole_w:.2f}, h={hole_h:.2f}, r={corner_r:.2f}")
        print("[Step 2 - Hole sketch] {}".format(
            "PASS" if (corner_r < (min(hole_w, hole_h) / 2.0)) else "MISMATCH: fillet radius too large"
        ))
    
        # --- Step 3: Cut two symmetric holes through all ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(-half_center_spacing, 0.0), (half_center_spacing, 0.0)])
            .placeSketch(hole_sk)
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        face_count = result.faces().size()
        vol3 = s3.Volume()
    
        hole_area = (hole_w * hole_h) - (4.0 * (corner_r ** 2)) + (math.pi * (corner_r ** 2))
        expected_vol3 = (W * H * D) - (2.0 * hole_area * D)
    
        print(f"[Step 3 - Cut holes] BoundingBox (x,y,z)=({bb3.xlen:.2f}, {bb3.ylen:.2f}, {bb3.zlen:.2f}) "
              f"expected unchanged=({W:.2f}, {H:.2f}, {D:.2f})")
        print(f"[Step 3 - Cut holes] Volume={vol3:.2f} expected~{expected_vol3:.2f}")
        print(f"[Step 3 - Cut holes] Faces total={face_count} (should be > 6)")
        print(f"[Step 3 - Cut holes] Cylindrical faces=%Cylinder count={cyl_faces} (expected 8: 4 rounded corners × 2 holes)")
        print("[Step 3 - Cut holes] {}".format(
            "PASS" if (abs(bb3.xlen-W) < 1e-6 and abs(bb3.ylen-H) < 1e-6 and abs(bb3.zlen-D) < 1e-6 and cyl_faces == 8)
            else "MISMATCH: dims changed and/or cylinder face count not 8"
        ))
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - W) < TOL, f"Overall X length: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y length: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - D) < TOL, f"Overall Z length: expected {D}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Base should start at z=0: expected zmin 0, got {bb.zmin}"
    
        # Check rounded corners manifested as cylindrical faces
        assert result.faces("%Cylinder").size() == 8, (
            f"Cylindrical faces: expected 8 (rounded corners of 2 holes), got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check (approx)
        expected_vol = (W * H * D) - (2.0 * hole_area * D)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.3%})"
    
        # Symmetry check
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 5e-3, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
        assert abs(com.y) < 5e-3, f"Center of mass Y: expected ~0 due to symmetry, got {com.y}"
    
        # Through-hole sanity via ray casting from below each hole center along +Z
        for x0 in (-half_center_spacing, half_center_spacing):
            faces_hit = solid.facesIntersectedByLine((x0, 0.0, -1.0), (0, 0, 1))
            assert len(faces_hit) >= 2, (
                f"Ray test (+Z) at x={x0:.2f}: expected >=2 face hits (enter/exit), got {len(faces_hit)}"
            )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997878/gpt_generated.stl')
