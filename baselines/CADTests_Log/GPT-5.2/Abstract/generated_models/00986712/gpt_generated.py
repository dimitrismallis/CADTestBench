import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_info(shape: cq.Shape) -> str:
        bb = shape.BoundingBox()
        return (
            f"x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f} "
            f"(xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}, "
            f"ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}, "
            f"zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f})"
        )
    
    
    def create_cad() -> cq.Workplane:
        # ---------------- Parameters ----------------
        L = 80.0      # overall length (X)
        W = 30.0      # overall width  (Y)
        T = 8.0       # thickness (Z)
    
        fillet_r = 6.0
    
        hole_d = 4.0
        edge_inset = 7.0
        hole_pts = [
            (+(L / 2 - edge_inset), +(W / 2 - edge_inset)),
            (-(L / 2 - edge_inset), +(W / 2 - edge_inset)),
        ]
    
        # --- Step 1: Create rectangle sketch (Sketch API) ---
        sk = cq.Sketch().rect(L, W)
    
        # --- Debug: Step 1 ---
        # Robustly inspect by creating a thin temporary solid from the sketch.
        tmp1 = cq.Workplane("XY").placeSketch(sk).extrude(1.0)
        tmp1_s = tmp1.val()
        bb1 = tmp1_s.BoundingBox()
        print("[Step 1 - Rectangle sketch] Temp solid from sketch")
        print(f"[Step 1 - Rectangle sketch] BoundingBox: {_bb_info(tmp1_s)} | expected x={L:.2f}, y={W:.2f}, z=1.00")
        print(f"[Step 1 - Rectangle sketch] Volume: {tmp1_s.Volume():.2f} | expected {L*W*1.0:.2f}")
        print(f"[Step 1 - Rectangle sketch] Faces: {tmp1.faces().size()} | expected 6")
        print("[Step 1 - Rectangle sketch] PASS/MISMATCH:",
              "PASS" if abs(bb1.xlen - L) < 1e-6 and abs(bb1.ylen - W) < 1e-6 and abs(bb1.zlen - 1.0) < 1e-6 else "MISMATCH")
    
        # --- Step 2: Round two corners on the same long edge (+Y edge) in 2D ---
        sk2 = sk.vertices(">Y").fillet(fillet_r)
    
        # --- Debug: Step 2 ---
        tmp2 = cq.Workplane("XY").placeSketch(sk2).extrude(1.0)
        tmp2_s = tmp2.val()
        bb2 = tmp2_s.BoundingBox()
        # Cross-check: top face edges should include circular edges now
        circ_edges = tmp2.faces(">Z").edges("%Circle").size()
        print("[Step 2 - 2D fillet two +Y corners] Temp solid from filleted sketch")
        print(f"[Step 2 - 2D fillet two +Y corners] BoundingBox: {_bb_info(tmp2_s)} | expected x={L:.2f}, y={W:.2f}, z=1.00")
        print(f"[Step 2 - 2D fillet two +Y corners] Volume: {tmp2_s.Volume():.2f} | expected < {L*W*1.0:.2f}")
        print(f"[Step 2 - 2D fillet two +Y corners] Top-face circular edges: {circ_edges} | expected 2 (two rounded corners)")
        print("[Step 2 - 2D fillet two +Y corners] PASS/MISMATCH:",
              "PASS" if abs(bb2.xlen - L) < 1e-6 and abs(bb2.ylen - W) < 1e-6 and abs(bb2.zlen - 1.0) < 1e-6 and circ_edges == 2 else "MISMATCH")
    
        # --- Step 3: Extrude to final thickness ---
        plate = cq.Workplane("XY").placeSketch(sk2).extrude(T)
    
        # --- Debug: Step 3 ---
        plate_s = plate.val()
        bb3 = plate_s.BoundingBox()
        print("[Step 3 - Extrude plate]")
        print(f"[Step 3 - Extrude plate] BoundingBox: {_bb_info(plate_s)} | expected x={L:.2f}, y={W:.2f}, z={T:.2f}")
        print(f"[Step 3 - Extrude plate] Volume: {plate_s.Volume():.2f}")
        print(f"[Step 3 - Extrude plate] Cylindrical faces: {plate.faces('%Cylinder').size()} | expected 0")
        print("[Step 3 - Extrude plate] PASS/MISMATCH:",
              "PASS" if abs(bb3.xlen - L) < 1e-6 and abs(bb3.ylen - W) < 1e-6 and abs(bb3.zlen - T) < 1e-6 else "MISMATCH")
    
        # --- Step 4: Add two through-holes near those rounded corners (same +Y side) ---
        result = (
            plate
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        # --- Debug: Step 4 ---
        final_solid = result.val()
        bb4 = final_solid.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 4 - Add holes]")
        print(f"[Step 4 - Add holes] BoundingBox: {_bb_info(final_solid)} | expected unchanged x={L:.2f}, y={W:.2f}, z={T:.2f}")
        print(f"[Step 4 - Add holes] Volume: {final_solid.Volume():.2f}")
        print(f"[Step 4 - Add holes] Cylindrical faces: {cyl_faces} | expected 2")
        print("[Step 4 - Add holes] PASS/MISMATCH:",
              "PASS" if abs(bb4.xlen - L) < 1e-6 and abs(bb4.ylen - W) < 1e-6 and abs(bb4.zlen - T) < 1e-6 and cyl_faces == 2 else "MISMATCH")
    
        # --- Final object verification ---
        TOL = 1e-4
        bbF = final_solid.BoundingBox()
        assert abs(bbF.xlen - L) < TOL, f"Overall X length: expected {L}, got {bbF.xlen}"
        assert abs(bbF.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bbF.ylen}"
        assert abs(bbF.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bbF.zlen}"
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical faces: expected 2 (two holes), got {result.faces('%Cylinder').size()}"
        )
    
        # Validate holes are void at their centerlines (mid-thickness)
        z_mid = 0.0
        for i, (x, y) in enumerate(hole_pts):
            assert y > 0, f"Hole {i}: expected on +Y side. Got y={y}"
            assert final_solid.isInside((x, y, z_mid), tolerance=1e-6) is False, (
                f"Hole {i}: expected hole center point to be void at {(x, y, z_mid)}, but isInside=True"
            )
    
        # Volume expectation (area after two corner fillets) - two cylindrical holes
        rect_area = L * W
        removed_corner_area_each = fillet_r * fillet_r - (math.pi * fillet_r * fillet_r / 4.0)
        area_after_fillet = rect_area - 2.0 * removed_corner_area_each
        plate_vol_expected = area_after_fillet * T
        hole_vol = 2.0 * (math.pi * (hole_d / 2.0) ** 2) * T
        vol_expected = plate_vol_expected - hole_vol
    
        actual_vol = final_solid.Volume()
        rel_err = abs(actual_vol - vol_expected) / vol_expected
        assert rel_err < 0.03, f"Volume: expected ~{vol_expected:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3%})"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00986712/gpt_generated.stl')
