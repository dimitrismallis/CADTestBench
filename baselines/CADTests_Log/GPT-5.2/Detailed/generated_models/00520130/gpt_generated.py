import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(wp: cq.Workplane):
        s = wp.val()
        bb = s.BoundingBox()
        return bb, s
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        main_len_x = 1.05
        main_wid_y = 0.375
        height_z = 0.9
    
        side_extrude_x = 0.6     # protrusion distance outward from each side
        side_wid_y = 0.15        # protrusion rectangle width in Y
        side_hgt_z = 0.9         # protrusion rectangle height in Z (same as main)
    
        TOL = 1e-6
    
        # --- Step 1: Main rectangle extruded in +Z to 0.9 ---
        result = cq.Workplane("XY").rect(main_len_x, main_wid_y).extrude(height_z)
    
        # --- Debug: Step 1 ---
        bb, s = _bb_info(result)
        expected_vol_step1 = main_len_x * main_wid_y * height_z
        print(f"[Step 1 - Main block] BoundingBox (x,y,z)=({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) "
              f"expected=({main_len_x:.6f}, {main_wid_y:.6f}, {height_z:.6f})")
        print(f"[Step 1 - Main block] BoundingBox zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f} expected=(0.000000, {height_z:.6f})")
        print(f"[Step 1 - Main block] Volume={s.Volume():.6f} expected={expected_vol_step1:.6f}")
        print(f"[Step 1 - Main block] Faces={result.faces().size()} expected=6")
        print(f"[Step 1 - Main block] {'PASS' if (abs(bb.xlen-main_len_x)<1e-6 and abs(bb.ylen-main_wid_y)<1e-6 and abs(bb.zlen-height_z)<1e-6 and abs(bb.zmin-0.0)<1e-6) else 'MISMATCH: main block dims/placement'}")
    
        # --- Step 2: Add left-side protrusion (sketch on <X face, extrude outward) ---
        # On the left face (min X), create a rectangle in that face's local (Y,Z) plane:
        # width in Y = 0.15, height in Z = 0.9, then extrude outward by 0.6.
        result = (
            result
            .faces("<X").workplane(centerOption="CenterOfMass")
            .rect(side_wid_y, side_hgt_z)          # on YZ plane: X is extrusion direction
            .extrude(side_extrude_x)               # from left face, outward goes toward -X
        )
    
        # --- Debug: Step 2 ---
        bb, s = _bb_info(result)
        # Expected overall after only left protrusion: xlen should be main + 0.6 (only one side)
        expected_xlen_step2 = main_len_x + side_extrude_x
        expected_ylen_step2 = main_wid_y
        expected_zlen_step2 = height_z
        expected_vol_step2 = expected_vol_step1 + (side_extrude_x * side_wid_y * side_hgt_z)
        print(f"[Step 2 - Left protrusion] BoundingBox (x,y,z)=({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) "
              f"expected=({expected_xlen_step2:.6f}, {expected_ylen_step2:.6f}, {expected_zlen_step2:.6f})")
        print(f"[Step 2 - Left protrusion] Volume={s.Volume():.6f} expected={expected_vol_step2:.6f}")
        print(f"[Step 2 - Left protrusion] Faces={result.faces().size()} (info)")
        print(f"[Step 2 - Left protrusion] {'PASS' if (abs(bb.xlen-expected_xlen_step2)<1e-6 and abs(bb.ylen-expected_ylen_step2)<1e-6 and abs(bb.zlen-expected_zlen_step2)<1e-6) else 'MISMATCH: bbox after left protrusion'}")
    
        # --- Step 3: Add right-side protrusion (sketch on >X face, extrude outward) ---
        result = (
            result
            .faces(">X").workplane(centerOption="CenterOfMass")
            .rect(side_wid_y, side_hgt_z)
            .extrude(side_extrude_x)               # from right face, outward goes toward +X
        )
    
        # --- Debug: Step 3 ---
        bb, s = _bb_info(result)
        expected_xlen_step3 = main_len_x + 2 * side_extrude_x
        expected_ylen_step3 = main_wid_y
        expected_zlen_step3 = height_z
        expected_vol_step3 = expected_vol_step1 + 2 * (side_extrude_x * side_wid_y * side_hgt_z)
        print(f"[Step 3 - Right protrusion] BoundingBox (x,y,z)=({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f}) "
              f"expected=({expected_xlen_step3:.6f}, {expected_ylen_step3:.6f}, {expected_zlen_step3:.6f})")
        print(f"[Step 3 - Right protrusion] BoundingBox zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f} expected=(0.000000, {height_z:.6f})")
        print(f"[Step 3 - Right protrusion] Volume={s.Volume():.6f} expected={expected_vol_step3:.6f}")
        print(f"[Step 3 - Right protrusion] Solids={result.solids().size()} expected=1")
        print(f"[Step 3 - Right protrusion] Planar faces={result.faces('%Plane').size()} (info), Cyl faces={result.faces('%Cylinder').size()} expected=0")
        print(f"[Step 3 - Right protrusion] {'PASS' if (abs(bb.xlen-expected_xlen_step3)<1e-6 and abs(bb.ylen-expected_ylen_step3)<1e-6 and abs(bb.zlen-expected_zlen_step3)<1e-6 and abs(bb.zmin-0.0)<1e-6) else 'MISMATCH: final bbox'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_xlen = main_len_x + 2 * side_extrude_x
        expected_ylen = main_wid_y
        expected_zlen = height_z
        expected_vol = expected_vol_step3
    
        # Overall extents
        assert abs(bb.xlen - expected_xlen) < 1e-6, f"Overall X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < 1e-6, f"Overall Y width: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < 1e-6, f"Overall Z height: expected {expected_zlen}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 1e-6, f"Bottom at z=0 expected, got zmin={bb.zmin}"
        assert abs(bb.zmax - height_z) < 1e-6, f"Top at z={height_z} expected, got zmax={bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Expected 1 fused solid, got {result.solids().size()}"
    
        # Volume (should match additive volumes; no overlaps beyond shared faces)
        vol = solid.Volume()
        assert abs(vol - expected_vol) < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {result.faces('%Cylinder').size()}"
    
        # Symmetry about Y=0 (centered sketches); check center of bounding box y is 0
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.y) < 1e-9, f"Expected centered about Y=0, got CenterOfBoundBox.y={cbb.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520130/gpt_generated.stl')
