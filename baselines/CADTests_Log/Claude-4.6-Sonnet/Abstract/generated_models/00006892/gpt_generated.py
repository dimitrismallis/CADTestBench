import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 100.0   # along X
        width  = 20.0    # along Y
        height = 20.0    # along Z
        semi_r = 10.0    # radius of semi-circle = half the width
    
        # --- Step 1: Create the long rectangular prism ---
        prism = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = prism.val().BoundingBox()
        vol = prism.val().Volume()
        expected_vol = length * width * height
        print(f"[Step 1 - Prism] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Prism] Expected: {length} x {width} x {height}")
        print(f"[Step 1 - Prism] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Prism] Faces: {prism.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Prism] {'PASS' if abs(bb.xlen - length) < 0.01 and abs(bb.ylen - width) < 0.01 and abs(bb.zlen - height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the semi-circular cutter ---
        # The semi-circle cross-section is in the YZ plane, centered at the workplane origin.
        # The prism top face is at Z=+10. The semi-circle is centered at (Y=0, Z=+10)
        # and curves downward (into the prism) with radius=10mm.
        #
        # Since semi_r == width/2 == 10, the semi-circle exactly spans the full width (Y: -10 to +10)
        # and cuts from Z=+10 (top) down to Z=0 (mid-height).
        # This means the top face of the prism is entirely consumed by the cut.
        #
        # Profile in local YZ plane (origin at top-center of prism):
        #   Start: (-semi_r, 0) → arc midpoint: (0, -semi_r) → End: (semi_r, 0)
        #   Close: straight line from (semi_r, 0) back to (-semi_r, 0)
        #
        # Use both=True with length/2 so total extrusion = length (centered at X=0)
        cutter = (
            cq.Workplane(cq.Plane(origin=(0, 0, height / 2), xDir=(0, 1, 0), normal=(1, 0, 0)))
            .moveTo(-semi_r, 0)                        # left edge at top face level
            .threePointArc((0, -semi_r), (semi_r, 0))  # arc curving downward into prism
            .close()                                    # straight line closing across top
            .extrude(length / 2, both=True)             # extrude ±50mm along X → total 100mm
        )
    
        # --- Debug: Step 2 ---
        bb2 = cutter.val().BoundingBox()
        vol2 = cutter.val().Volume()
        expected_cutter_vol = 0.5 * math.pi * semi_r**2 * length
        print(f"[Step 2 - Cutter] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cutter] Expected: x={length:.2f}, y={2*semi_r:.2f}, z={semi_r:.2f}")
        print(f"[Step 2 - Cutter] Volume: {vol2:.2f} (expected half-cylinder: {expected_cutter_vol:.2f})")
        print(f"[Step 2 - Cutter] Faces: {cutter.faces().size()}")
        x_ok = abs(bb2.xlen - length) < 0.5
        y_ok = abs(bb2.ylen - 2 * semi_r) < 0.5
        z_ok = abs(bb2.zlen - semi_r) < 0.5
        vol_ok = abs(vol2 - expected_cutter_vol) / expected_cutter_vol < 0.02
        print(f"[Step 2 - Cutter] {'PASS' if x_ok and y_ok and z_ok and vol_ok else 'MISMATCH: cutter geometry off'}")
    
        # --- Step 3: Cut the semi-circle from the prism ---
        result = prism.cut(cutter)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol_after_cut = length * width * height - 0.5 * math.pi * semi_r**2 * length
        print(f"[Step 3 - After Cut] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - After Cut] Volume: {vol3:.2f} (expected: {expected_vol_after_cut:.2f})")
        print(f"[Step 3 - After Cut] Total faces: {result.faces().size()}")
        print(f"[Step 3 - After Cut] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 3 - After Cut] Planar faces: {result.faces('%Plane').size()}")
        vol_pass = abs(vol3 - expected_vol_after_cut) / expected_vol_after_cut < 0.02
        print(f"[Step 3 - After Cut] {'PASS' if vol_pass else 'MISMATCH: volume after cut is off'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_f = result.val().BoundingBox()
    
        # Bounding box: prism outer dims unchanged (cut is inward from top)
        assert abs(bb_f.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb_f.zlen}"
    
        # Volume: prism minus half-cylinder
        vol_f = result.val().Volume()
        expected_vol_f = length * width * height - 0.5 * math.pi * semi_r**2 * length
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.02, \
            f"Volume: expected ~{expected_vol_f:.2f}, got {vol_f:.2f}"
    
        # Must have exactly 1 cylindrical face (the semi-circle cut channel)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, \
            f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # Face count analysis:
        # Since semi_r == width/2, the semi-circle spans the full width and fully removes the top face.
        # Remaining planar faces: bottom (1) + front/back Y-faces (2) + left/right X-end faces (2) = 5
        # Plus 1 cylindrical face = 6 total faces.
        total_faces = result.faces().size()
        planar_faces = result.faces("%Plane").size()
        print(f"[Final] Total faces: {total_faces} (expected: 6)")
        print(f"[Final] Planar faces: {planar_faces} (expected: 5 — bottom + 2 side Y-faces + 2 end X-faces)")
        assert total_faces == 6, \
            f"Total faces: expected 6, got {total_faces}"
        assert planar_faces == 5, \
            f"Planar faces: expected 5 (bottom + front + back + 2 ends), got {planar_faces}"
    
        # The cut should go into the prism from the top:
        # Point at center of the channel (Y=0, Z=5, X=0) — inside the semi-circle cut-out
        cut_point = (0, 0, height / 2 - semi_r / 2)  # (0, 0, 5) — inside the cut
        solid_shape = result.val()
        assert not solid_shape.isInside(cut_point), \
            f"Point {cut_point} should be inside the cut-out (not in solid), but isInside returned True"
    
        # A point deep in the prism body should still be inside
        body_point = (0, 0, -height / 4)  # (0, 0, -5) — well inside the prism body
        assert solid_shape.isInside(body_point), \
            f"Point {body_point} should be inside the solid body, but isInside returned False"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00006892/gpt_generated.stl')
