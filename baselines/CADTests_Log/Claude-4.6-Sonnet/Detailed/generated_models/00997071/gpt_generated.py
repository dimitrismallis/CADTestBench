import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        main_len = 0.636792       # X dimension of main rectangle
        main_wid = 0.56638        # Y dimension of main rectangle
        tab_extra = 0.113207      # extra on each side of tab in X
        tab_len = main_len + 2 * tab_extra  # = 0.863206
        tab_wid = 0.141509        # Y dimension of each tab rectangle
        height = 0.099057         # extrusion height
        hole_dia = 0.318396       # hole diameter
        hole_rad = hole_dia / 2   # = 0.159198
    
        print(f"[Params] main_len={main_len}, main_wid={main_wid}")
        print(f"[Params] tab_len={tab_len:.6f}, tab_wid={tab_wid}")
        print(f"[Params] height={height}, hole_dia={hole_dia}")
    
        # Tab centers in Y: ±(main_wid/2 + tab_wid/2)
        tab_y_offset = main_wid / 2 + tab_wid / 2
        print(f"[Params] tab_y_offset={tab_y_offset:.6f}")
    
        # --- Step 1: Build the 2D profile using Sketch API ---
        # Main rectangle centered at origin
        # Two tab rectangles centered at (0, +tab_y_offset) and (0, -tab_y_offset)
        sketch = (
            cq.Sketch()
            .rect(main_len, main_wid)                          # main rectangle
            .reset()
            .push([(0, tab_y_offset)])
            .rect(tab_len, tab_wid)                            # top tab
            .reset()
            .push([(0, -tab_y_offset)])
            .rect(tab_len, tab_wid)                            # bottom tab
            .reset()
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Sketch] Sketch created with main rect + 2 tabs")
        print(f"[Step 1 - Sketch] Expected total Y span: {main_wid + 2*tab_wid:.6f}")
        print(f"[Step 1 - Sketch] Expected total X span: {tab_len:.6f}")
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(sketch).extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected x={tab_len:.6f}, y={main_wid + 2*tab_wid:.6f}, z={height:.6f}")
        expected_vol = (main_len * main_wid + 2 * tab_len * tab_wid) * height
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}")
        x_ok = abs(bb.xlen - tab_len) < 0.001
        y_ok = abs(bb.ylen - (main_wid + 2*tab_wid)) < 0.001
        z_ok = abs(bb.zlen - height) < 0.001
        print(f"[Step 2 - Extrude] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: bounding box wrong'}")
    
        # --- Step 3: Cut circular hole through center ---
        result = (
            result
            .faces(">Z")
            .workplane()
            .hole(hole_dia)
        )
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        print(f"[Step 3 - Hole] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        actual_vol_hole = result.val().Volume()
        hole_vol = math.pi * hole_rad**2 * height
        expected_vol_hole = expected_vol - hole_vol
        print(f"[Step 3 - Hole] Volume: {actual_vol_hole:.6f}, Expected: {expected_vol_hole:.6f}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 3 - Hole] {'PASS' if cyl_faces == 1 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - tab_len) < TOL, \
            f"X bbox: expected {tab_len:.6f}, got {bb.xlen:.6f}"
        assert abs(bb.ylen - (main_wid + 2*tab_wid)) < TOL, \
            f"Y bbox: expected {main_wid + 2*tab_wid:.6f}, got {bb.ylen:.6f}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z bbox: expected {height:.6f}, got {bb.zlen:.6f}"
    
        # Volume: combined profile minus hole
        combined_area = main_len * main_wid + 2 * tab_len * tab_wid
        hole_area = math.pi * hole_rad**2
        expected_vol_final = (combined_area - hole_area) * height
        actual_vol_final = result.val().Volume()
        assert abs(actual_vol_final - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {actual_vol_final:.6f}"
    
        # Cylindrical face (the hole)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Hole passes through center: check that a point at center is NOT inside solid
        # (0,0,height/2) is at the center of the hole
        center_point = (0, 0, height / 2)
        solid = result.val()
        assert not solid.isInside(center_point), \
            f"Center point should be inside hole (not solid), but isInside returned True"
    
        # Check a point clearly inside the main body IS inside the solid
        # Use (0.25, 0, height/2): X=0.25 is inside main rect (half-width=0.318396),
        # distance from hole center = 0.25 > hole_rad=0.159198, so it's in solid material
        body_point = (0.25, 0, height / 2)
        dist_from_center = math.sqrt(0.25**2 + 0.0**2)
        print(f"[Final] Body point distance from hole center: {dist_from_center:.6f} (hole_rad={hole_rad:.6f})")
        assert dist_from_center > hole_rad, \
            f"Body point must be outside hole radius, dist={dist_from_center:.6f}, hole_rad={hole_rad:.6f}"
        assert solid.isInside(body_point), \
            f"Body point {body_point} should be inside solid, but isInside returned False"
    
        # Z extents: bottom at 0, top at height
        assert abs(bb.zmin) < TOL, f"Z min: expected 0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height:.6f}, got {bb.zmax:.6f}"
    
        # Symmetry: center of mass should be near (0, 0, height/2)
        com = cq.Shape.centerOfMass(solid)
        print(f"[Final] Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
        assert abs(com.x) < TOL, f"CoM X: expected ~0, got {com.x:.6f}"
        assert abs(com.y) < TOL, f"CoM Y: expected ~0, got {com.y:.6f}"
        assert abs(com.z - height / 2) < TOL, f"CoM Z: expected {height/2:.6f}, got {com.z:.6f}"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997071/gpt_generated.stl')
