import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        base_len = 0.3
        top_len = 0.225
        trap_h = 0.1875
        extrude_len = 0.75
    
        # Tolerances
        TOL = 1e-6
        AREA_TOL = 1e-8
        VOL_TOL = 1e-8
    
        # --- Step 1: Define centered isosceles trapezium points on XY plane ---
        y_bot = -trap_h / 2.0
        y_top = +trap_h / 2.0
    
        x_bot_l = -base_len / 2.0
        x_bot_r = +base_len / 2.0
        x_top_l = -top_len / 2.0
        x_top_r = +top_len / 2.0
    
        pts = [
            (x_bot_l, y_bot),
            (x_bot_r, y_bot),
            (x_top_r, y_top),
            (x_top_l, y_top),
        ]
    
        # Create a very thin solid for area inspection (extrude in +Z only)
        t_thin = 0.001
        thin = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(t_thin, both=False, combine=False)
        )
    
        # --- Debug: Step 1 ---
        s1 = thin.val()
        bb1 = s1.BoundingBox()
        expected_area = (base_len + top_len) * 0.5 * trap_h
        actual_area = s1.Volume() / t_thin
        midx1 = (bb1.xmin + bb1.xmax) * 0.5
        midy1 = (bb1.ymin + bb1.ymax) * 0.5
        print("[Step 1 - Trapezium profile] Points:", pts)
        print(f"[Step 1 - Trapezium profile] Thin solid BBox: xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}, zlen={bb1.zlen:.6f}")
        print(f"[Step 1 - Trapezium profile] Expected: xlen={base_len:.6f}, ylen={trap_h:.6f}, zlen={t_thin:.6f}")
        print(f"[Step 1 - Trapezium profile] BBox mids: ({midx1:.6f}, {midy1:.6f}) (expected ~0,0)")
        print(f"[Step 1 - Trapezium profile] Area (vol/thickness): {actual_area:.9f}, expected: {expected_area:.9f}")
        print(f"[Step 1 - Trapezium profile] Faces: {thin.faces().size()} (expected: 6)")
        print("[Step 1 - Trapezium profile] " +
              ("PASS" if (abs(bb1.xlen - base_len) < 1e-6 and abs(bb1.ylen - trap_h) < 1e-6 and abs(bb1.zlen - t_thin) < 1e-9)
               else "MISMATCH: profile dimensions/thickness"))
    
        # --- Step 2: Extrude trapezium by 0.75 to form prism ---
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrude_len, both=False)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol = expected_area * extrude_len
        v2 = s2.Volume()
        midx2 = (bb2.xmin + bb2.xmax) * 0.5
        midy2 = (bb2.ymin + bb2.ymax) * 0.5
        midz2 = (bb2.zmin + bb2.zmax) * 0.5
        cen2 = s2.Center()
        print(f"[Step 2 - Extrude prism] BBox: xlen={bb2.xlen:.6f}, ylen={bb2.ylen:.6f}, zlen={bb2.zlen:.6f}")
        print(f"[Step 2 - Extrude prism] Expected: xlen={base_len:.6f}, ylen={trap_h:.6f}, zlen={extrude_len:.6f}")
        print(f"[Step 2 - Extrude prism] BBox mids: ({midx2:.6f}, {midy2:.6f}, {midz2:.6f}) (expected ~0,0,{extrude_len/2:.6f})")
        print(f"[Step 2 - Extrude prism] Volume: {v2:.9f}, expected: {expected_vol:.9f}")
        print(f"[Step 2 - Extrude prism] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 2 - Extrude prism] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
        print(f"[Step 2 - Extrude prism] Centroid (Center): ({cen2.x:.6f}, {cen2.y:.6f}, {cen2.z:.6f}) (y offset expected)")
        print("[Step 2 - Extrude prism] " +
              ("PASS" if (abs(bb2.xlen - base_len) < 1e-6 and abs(bb2.ylen - trap_h) < 1e-6 and abs(bb2.zlen - extrude_len) < 1e-6)
               else "MISMATCH: prism dimensions"))
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box dimensions
        assert abs(bb.xlen - base_len) < TOL, f"X length: expected {base_len}, got {bb.xlen}"
        assert abs(bb.ylen - trap_h) < TOL, f"Y length: expected {trap_h}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_len) < TOL, f"Z length: expected {extrude_len}, got {bb.zlen}"
    
        # Centered in XY by bounding box
        assert abs((bb.xmin + bb.xmax) * 0.5) < TOL, f"BB centered in X: expected 0, got {(bb.xmin + bb.xmax) * 0.5}"
        assert abs((bb.ymin + bb.ymax) * 0.5) < TOL, f"BB centered in Y: expected 0, got {(bb.ymin + bb.ymax) * 0.5}"
    
        # Extrusion along +Z from z=0
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_len) < TOL, f"Z max: expected {extrude_len}, got {bb.zmax}"
    
        # Area and volume consistency (using formula)
        expected_area = (base_len + top_len) * 0.5 * trap_h
        expected_vol = expected_area * extrude_len
        assert abs(vol - expected_vol) < VOL_TOL, f"Volume: expected {expected_vol}, got {vol}"
    
        # Face types/counts
        assert result.faces().size() == 6, f"Total face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998283/gpt_generated.stl')
