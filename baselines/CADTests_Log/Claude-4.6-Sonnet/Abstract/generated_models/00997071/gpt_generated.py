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
        main_w = 60.0    # main rectangle width (X)
        main_h = 40.0    # main rectangle height (Y)
        tab_w  = 15.0    # tab width (X)
        tab_h  = 15.0    # tab height (Y)
        thickness = 10.0 # extrusion depth (Z)
        hole_d = 20.0    # hole diameter
    
        # --- Step 1: Build the 2D profile using Sketch API ---
        # Main rectangle centered at origin
        # Two tabs: one on top (center of top long edge), one on bottom (center of bottom long edge)
        # Top tab: centered at (0, main_h/2 + tab_h/2)
        # Bottom tab: centered at (0, -(main_h/2 + tab_h/2))
    
        s = (
            cq.Sketch()
            .rect(main_w, main_h)                                          # main rectangle
            .push([(0,  main_h/2 + tab_h/2)])                             # top tab position
            .rect(tab_w, tab_h)                                            # top tab
            .push([(0, -(main_h/2 + tab_h/2))])                           # bottom tab position
            .rect(tab_w, tab_h)                                            # bottom tab
            .clean()
        )
    
        # --- Debug: Step 1 ---
        # Sketch doesn't expose bounding box directly, so we'll check after extrusion
        print(f"[Step 1 - Sketch] Sketch created with main rect {main_w}x{main_h} and two tabs {tab_w}x{tab_h}")
        print(f"[Step 1 - Sketch] Expected total Y span: {main_h + 2*tab_h:.1f} mm (from -{main_h/2+tab_h:.1f} to +{main_h/2+tab_h:.1f})")
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(s).extrude(thickness)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        expected_xlen = main_w
        expected_ylen = main_h + 2 * tab_h
        expected_zlen = thickness
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected:    x={expected_xlen:.2f}, y={expected_ylen:.2f}, z={expected_zlen:.2f}")
        # Volume: main rect + 2 tabs
        vol_main = main_w * main_h * thickness
        vol_tabs = 2 * tab_w * tab_h * thickness
        expected_vol = vol_main + vol_tabs
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f}, Expected: {expected_vol:.2f}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.xlen - expected_xlen) < 0.1 and abs(bb.ylen - expected_ylen) < 0.1 and abs(bb.zlen - expected_zlen) < 0.1 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(actual_vol - expected_vol) < 1.0 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Face count: {result.faces().size()}")
    
        # --- Step 3: Cut a large circular hole at the center ---
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_d)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        hole_vol = math.pi * (hole_d / 2) ** 2 * thickness
        expected_vol_with_hole = expected_vol - hole_vol
        actual_vol = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Hole] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Hole] Volume: {actual_vol:.2f}, Expected: {expected_vol_with_hole:.2f}")
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 3 - Hole] Volume {'PASS' if abs(actual_vol - expected_vol_with_hole) < 1.0 else 'MISMATCH'}")
        print(f"[Step 3 - Hole] Cylinder faces {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - main_w) < TOL, \
            f"X extent: expected {main_w}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - (main_h + 2 * tab_h)) < TOL, \
            f"Y extent: expected {main_h + 2*tab_h}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - thickness) < TOL, \
            f"Z extent: expected {thickness}, got {bb.zlen:.4f}"
    
        # Volume check (main + tabs - hole)
        vol_main = main_w * main_h * thickness
        vol_tabs = 2 * tab_w * tab_h * thickness
        hole_vol = math.pi * (hole_d / 2) ** 2 * thickness
        expected_vol_final = vol_main + vol_tabs - hole_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.2f}, got {actual_vol:.2f}"
    
        # Cylindrical face (the hole)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Center of mass should be near origin (symmetric shape)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y:.4f}"
        assert abs(com.z - thickness / 2) < TOL, \
            f"Center of mass Z: expected {thickness/2}, got {com.z:.4f}"
    
        # Hole passes through center: check that a point at center is NOT inside solid
        center_point = (0, 0, thickness / 2)
        assert not result.val().isInside(center_point), \
            "Center point should be inside the hole (not inside solid)"
    
        # A point in the main body (offset from center) should be inside
        body_point = (20, 0, thickness / 2)
        assert result.val().isInside(body_point), \
            f"Point {body_point} should be inside the main body"
    
        # A point in the tab should be inside
        tab_point = (0, main_h / 2 + tab_h / 2, thickness / 2)
        assert result.val().isInside(tab_point), \
            f"Point {tab_point} should be inside the top tab"
    
        # A point outside the shape should not be inside
        outside_point = (main_w, main_h, thickness / 2)
        assert not result.val().isInside(outside_point), \
            f"Point {outside_point} should be outside the shape"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997071/gpt_generated.stl')
