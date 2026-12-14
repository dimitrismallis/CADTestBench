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
        L = 60.0          # nominal base length in X direction for the parallelogram
        H2d = 40.0        # height in Y direction for the parallelogram
        skew = 15.0       # X offset of the top edge relative to bottom edge
        thickness = 20.0  # extrusion height in Z
    
        square_side = 20.0  # square cut size (must fit inside top face)
    
        TOL = 1e-2
    
        # --- Step 1: Sketch parallelogram and extrude ---
        # Define points of a parallelogram in XY:
        # A(0,0), B(L,0), C(L+skew, H2d), D(skew, H2d)
        A = (0.0, 0.0)
        B = (L, 0.0)
        C = (L + skew, H2d)
        D = (skew, H2d)
    
        base = (
            cq.Workplane("XY")
            .moveTo(*A)
            .lineTo(*B)
            .lineTo(*C)
            .lineTo(*D)
            .close()
            .extrude(thickness)
        )
    
        # --- Debug: Step 1 ---
        base_solid = base.val()
        bb1 = base_solid.BoundingBox()
        area_parallelogram = L * H2d  # base*height; skew doesn't change area for a parallelogram
        expected_vol1 = area_parallelogram * thickness
        print("[Step 1 - Parallelogram extrude] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f})")
        print(f"[Step 1 - Parallelogram extrude] Expected approx: xlen={L+skew:.2f}, ylen={H2d:.2f}, zlen={thickness:.2f}")
        print(f"[Step 1 - Parallelogram extrude] Volume: {base_solid.Volume():.2f}, expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Parallelogram extrude] Faces: {base.faces().size()} (expected: 6)")
        print("[Step 1 - Parallelogram extrude] " +
              ("PASS" if (abs(bb1.xlen - (L + skew)) < 0.2 and abs(bb1.ylen - H2d) < TOL and abs(bb1.zlen - thickness) < TOL) else
               "MISMATCH: bounding box dimensions differ from expected"))
    
        # --- Step 2: Cut a square hole through all ---
        # Put square centered on the top face. The prism is not centered because our sketch starts at A(0,0),
        # so use centerOption="CenterOfMass" to reliably place square inside the face.
        result = (
            base
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(square_side, square_side)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        res_solid = result.val()
        bb2 = res_solid.BoundingBox()
        expected_vol2 = expected_vol1 - (square_side * square_side * thickness)
        print("[Step 2 - Square cutThruAll] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) (should match Step 1)")
        print(f"[Step 2 - Square cutThruAll] Volume: {res_solid.Volume():.2f}, expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Square cutThruAll] Faces: {result.faces().size()} (expected: 10; +4 internal faces from square hole)")
        print(f"[Step 2 - Square cutThruAll] Planar faces: {result.faces('%Plane').size()} (expected: 10)")
        print(f"[Step 2 - Square cutThruAll] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print("[Step 2 - Square cutThruAll] " +
              ("PASS" if (abs(bb2.xlen - bb1.xlen) < TOL and abs(bb2.ylen - bb1.ylen) < TOL and abs(bb2.zlen - bb1.zlen) < TOL) else
               "MISMATCH: overall dimensions changed after cut"))
        print("[Step 2 - Square cutThruAll] " +
              ("PASS" if abs(res_solid.Volume() - expected_vol2) / expected_vol2 < 0.02 else
               "MISMATCH: volume differs more than 2% from expected"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents (note: X extent should be L+skew, Y extent H2d, Z extent thickness)
        assert abs(bb.xlen - (L + skew)) < 0.2, f"X length: expected {(L+skew)}, got {bb.xlen}"
        assert abs(bb.ylen - H2d) < TOL, f"Y length: expected {H2d}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z length: expected {thickness}, got {bb.zlen}"
    
        # Volume check (parallelogram prism minus square prism)
        vol = solid.Volume()
        assert abs(vol - expected_vol2) / expected_vol2 < 0.02, f"Volume: expected {expected_vol2}, got {vol}"
    
        # Face type checks: should be entirely planar
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"All faces planar expected; planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # Deterministic face count for a through square cut in a prism: 6 external + 4 internal = 10
        assert result.faces().size() == 10, f"Total faces: expected 10, got {result.faces().size()}"
    
        # Hole sanity: a point at the center of mass projected through should be empty along the hole column.
        # We'll test a point in the middle of the hole path: choose the solid COM, but slightly above mid-plane,
        # and ensure it's not inside the solid (should be in the void).
        com = cq.Shape.centerOfMass(solid)
        test_pt = (com.x, com.y, thickness / 2.0)
        assert not solid.isInside(test_pt, tolerance=1e-6), f"Expected point {test_pt} to be inside the square void, but it is inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00039365/gpt_generated.stl')
