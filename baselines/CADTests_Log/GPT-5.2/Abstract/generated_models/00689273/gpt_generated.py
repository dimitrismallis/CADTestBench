import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        cyl_radius = 15.0          # wide cylinder radius
        cyl_height = 8.0           # short cylinder height
    
        # Block: narrow, very short thickness (Y), longer than cylinder diameter (X)
        blk_len = 40.0             # longer than diameter (2*15=30)
        blk_thk = 6.0              # narrow in Y
        blk_h = 4.0                # very short height in Z
    
        # Placement: attach to cylinder curved surface on +Y side.
        # Put block bottom on cylinder top face (z = +cyl_height/2) and offset in +Y to protrude outward.
        blk_center_y = cyl_radius + blk_thk / 2.0
        blk_center_z = cyl_height / 2.0 + blk_h / 2.0
    
        # --- Step 1: Main body cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * cyl_radius**2 * cyl_height
        print(f"[Step 1 - Cylinder] BoundingBox (x,y,z)=({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) "
              f"expected (~{2*cyl_radius:.2f}, ~{2*cyl_radius:.2f}, {cyl_height:.2f})")
        print(f"[Step 1 - Cylinder] Z min/max=({bb1.zmin:.2f}, {bb1.zmax:.2f}) expected ({-cyl_height/2:.2f}, {cyl_height/2:.2f})")
        print(f"[Step 1 - Cylinder] Volume={s1.Volume():.2f} expected={expected_vol1:.2f}")
        print(f"[Step 1 - Cylinder] Faces={result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"[Step 1 - Cylinder] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 1)")
        ok1 = (abs(bb1.xlen - 2*cyl_radius) < 0.05 and
               abs(bb1.ylen - 2*cyl_radius) < 0.05 and
               abs(bb1.zlen - cyl_height) < 0.05 and
               abs(bb1.zmin + cyl_height/2) < 0.05 and
               abs(bb1.zmax - cyl_height/2) < 0.05 and
               result.faces("%Cylinder").size() == 1)
        print(f"[Step 1 - Cylinder] {'PASS' if ok1 else 'MISMATCH: cylinder dims/faces not as expected'}")
    
        # --- Step 2: Add rectangular block from a sector of the curved surface (union) ---
        block = (
            cq.Workplane("XY")
            .box(blk_len, blk_thk, blk_h, centered=True)
            .translate((0.0, blk_center_y, blk_center_z))
        )
        result = result.union(block)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
    
        expected_xlen2 = max(2 * cyl_radius, blk_len)
    
        expected_ymax2 = cyl_radius + blk_thk
        expected_ymin2 = -cyl_radius
        expected_ylen2 = expected_ymax2 - expected_ymin2
    
        expected_zmin2 = -cyl_height / 2.0
        expected_zmax2 = cyl_height / 2.0 + blk_h
        expected_zlen2 = expected_zmax2 - expected_zmin2
    
        print(f"[Step 2 - Union block] BoundingBox (x,y,z)=({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f})")
        print(f"[Step 2 - Union block] X expected ~{expected_xlen2:.2f} (block governs)")
        print(f"[Step 2 - Union block] Y min/max=({bb2.ymin:.2f}, {bb2.ymax:.2f}) expected ({expected_ymin2:.2f}, {expected_ymax2:.2f})")
        print(f"[Step 2 - Union block] Z min/max=({bb2.zmin:.2f}, {bb2.zmax:.2f}) expected ({expected_zmin2:.2f}, {expected_zmax2:.2f})")
        print(f"[Step 2 - Union block] Expected ylen~{expected_ylen2:.2f}, zlen~{expected_zlen2:.2f}")
        print(f"[Step 2 - Union block] Faces={result.faces().size()} Cylindrical faces={result.faces('%Cylinder').size()}")
        print(f"[Step 2 - Union block] Volume={s2.Volume():.2f}")
        approx_union_vol = expected_vol1 + (blk_len * blk_thk * blk_h)  # no overlap expected
        print(f"[Step 2 - Union block] Approx expected volume (no-overlap)={approx_union_vol:.2f}")
        ok2 = (
            abs(bb2.xlen - expected_xlen2) < 0.10 and
            abs(bb2.ymax - expected_ymax2) < 0.10 and
            abs(bb2.ymin - expected_ymin2) < 0.10 and
            abs(bb2.zmax - expected_zmax2) < 0.10 and
            abs(bb2.zmin - expected_zmin2) < 0.10 and
            (result.faces("%Cylinder").size() >= 1)
        )
        print(f"[Step 2 - Union block] {'PASS' if ok2 else 'MISMATCH: overall extents/placement unexpected'}")
    
        # --- Final object verification ---
        TOL = 0.15
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - expected_xlen2) < TOL, f"X length: expected {expected_xlen2}, got {bb.xlen}"
        assert abs(bb.ymin - expected_ymin2) < TOL, f"Y min: expected {expected_ymin2}, got {bb.ymin}"
        assert abs(bb.ymax - expected_ymax2) < TOL, f"Y max: expected {expected_ymax2}, got {bb.ymax}"
        assert abs(bb.zmin - expected_zmin2) < TOL, f"Z min: expected {expected_zmin2}, got {bb.zmin}"
        assert abs(bb.zmax - expected_zmax2) < TOL, f"Z max: expected {expected_zmax2}, got {bb.zmax}"
        assert abs(bb.zlen - expected_zlen2) < TOL, f"Z length: expected {expected_zlen2}, got {bb.zlen}"
    
        # Feature presence: still must have at least one cylindrical face (main body curved surface)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Expected cylindrical face(s) remaining from main cylinder, got {cyl_faces}"
    
        # Ensure the block truly protrudes beyond cylinder in +Y
        assert bb.ymax > cyl_radius + 0.5, f"Expected protrusion beyond cylinder radius in +Y, ymax={bb.ymax}, radius={cyl_radius}"
    
        # Ensure block is on the top: there should be material above cylinder top (+cyl_height/2)
        # (Using isInside to confirm point slightly above cylinder top and within the block region.)
        test_pt = (0.0, cyl_radius + blk_thk * 0.5, cyl_height / 2.0 + blk_h * 0.5)
        assert final.isInside(test_pt, tolerance=1e-6), f"Expected block material at point {test_pt}, but point is not inside solid"
    
        # Volume sanity: should be close to cylinder + block volume (overlap should be ~0 with our placement)
        expected_total = expected_vol1 + (blk_len * blk_thk * blk_h)
        actual_vol = final.Volume()
        rel_err = abs(actual_vol - expected_total) / expected_total
        assert rel_err < 0.02, f"Volume: expected ~{expected_total:.2f}, got {actual_vol:.2f}, rel_err={rel_err:.4f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00689273/gpt_generated.stl')
