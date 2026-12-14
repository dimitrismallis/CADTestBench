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
        # --- Parameters (meters -> mm) ---
        m_to_mm = 1000.0
    
        stem_len_x_m = 0.036      # "length" of the rectangle sketch (in X)
        width_y_m    = 0.0135     # width of both rectangles (in Y)
        stem_height_m = 0.9       # extrusion height for stem (in Z)
    
        flange_len_x_m = 0.24     # horizontal rectangle length (X)
        attach_below_top_m = 0.15 # flange is 0.15m below the top of the stem
        flange_extrude_m = 0.036  # extrude same amount as the first rectangle's 0.036m dimension
    
        stem_len_x = stem_len_x_m * m_to_mm
        width_y = width_y_m * m_to_mm
        stem_height = stem_height_m * m_to_mm
    
        flange_len_x = flange_len_x_m * m_to_mm
        attach_below_top = attach_below_top_m * m_to_mm
        flange_extrude = flange_extrude_m * m_to_mm
    
        # Derived placement: flange bottom plane Z
        flange_z0 = stem_height - attach_below_top  # 900 - 150 = 750mm
    
        # --- Step 1: Stem (vertical prism) ---
        # Sketch: rectangle 36 x 13.5 on XY, extrude 900 in +Z (centered=False -> starts at z=0)
        result = (
            cq.Workplane("XY")
            .rect(stem_len_x, width_y)
            .extrude(stem_height)  # default extrude is +Z
        )
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_x1, exp_y1, exp_z1 = stem_len_x, width_y, stem_height
        vol1 = s1.Volume()
        exp_vol1 = exp_x1 * exp_y1 * exp_z1
        print(f"[Step 1 - Stem] BB (mm): x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f} | expected {exp_x1:.3f}, {exp_y1:.3f}, {exp_z1:.3f}")
        print(f"[Step 1 - Stem] BB mins/maxs: x[{bb1.xmin:.3f},{bb1.xmax:.3f}] y[{bb1.ymin:.3f},{bb1.ymax:.3f}] z[{bb1.zmin:.3f},{bb1.zmax:.3f}] (expect zmin~0)")
        print(f"[Step 1 - Stem] Volume: {vol1:.3f} | expected {exp_vol1:.3f}")
        print(f"[Step 1 - Stem] Faces: {result.faces().size()} (expected 6 for a box-like prism)")
        ok1 = (abs(bb1.xlen-exp_x1) < 1e-3 and abs(bb1.ylen-exp_y1) < 1e-3 and abs(bb1.zlen-exp_z1) < 1e-3 and abs(bb1.zmin-0.0) < 1e-6)
        print(f"[Step 1 - Stem] {'PASS' if ok1 else 'MISMATCH: stem dimensions/placement wrong'}")
    
        # --- Step 2: Flange (horizontal prism) attached near top ---
        # Workplane at z=flange_z0 (bottom of flange), sketch rect 240 x 13.5, extrude +Z by 36
        flange = (
            cq.Workplane("XY", origin=(0, 0, flange_z0))
            .rect(flange_len_x, width_y)
            .extrude(flange_extrude)
        )
    
        # Debug flange alone (helpful when union fails)
        f_s = flange.val()
        f_bb = f_s.BoundingBox()
        exp_fx, exp_fy, exp_fz = flange_len_x, width_y, flange_extrude
        exp_fzmin, exp_fzmax = flange_z0, flange_z0 + flange_extrude
        print(f"[Step 2 - Flange (pre-union)] BB (mm): x={f_bb.xlen:.3f}, y={f_bb.ylen:.3f}, z={f_bb.zlen:.3f} | expected {exp_fx:.3f}, {exp_fy:.3f}, {exp_fz:.3f}")
        print(f"[Step 2 - Flange (pre-union)] z-range: [{f_bb.zmin:.3f},{f_bb.zmax:.3f}] | expected ~[{exp_fzmin:.3f},{exp_fzmax:.3f}]")
        print(f"[Step 2 - Flange (pre-union)] Faces: {flange.faces().size()} (expected 6)")
        ok2 = (abs(f_bb.xlen-exp_fx) < 1e-3 and abs(f_bb.ylen-exp_fy) < 1e-3 and abs(f_bb.zlen-exp_fz) < 1e-3
               and abs(f_bb.zmin-exp_fzmin) < 1e-6 and abs(f_bb.zmax-exp_fzmax) < 1e-6)
        print(f"[Step 2 - Flange (pre-union)] {'PASS' if ok2 else 'MISMATCH: flange dimensions/placement wrong'}")
    
        # Union flange to stem
        result = result.union(flange)
    
        # --- Debug: Step 2 (post-union) ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
    
        # Expected overall BB:
        # X driven by flange length, Y stays width_y, Z goes from 0 to max(stem_height, flange_z0+flange_extrude) = 900 vs 786 -> 900
        # BUT: flange is placed starting at z=750 and ends at 786, stem ends at 900 => overall zmax remains 900
        exp_x2 = max(stem_len_x, flange_len_x)
        exp_y2 = width_y
        exp_z2 = stem_height  # still 900
        print(f"[Step 2 - Union] BB (mm): x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f} | expected {exp_x2:.3f}, {exp_y2:.3f}, {exp_z2:.3f}")
        print(f"[Step 2 - Union] BB mins/maxs: x[{bb2.xmin:.3f},{bb2.xmax:.3f}] y[{bb2.ymin:.3f},{bb2.ymax:.3f}] z[{bb2.zmin:.3f},{bb2.zmax:.3f}]")
        print(f"[Step 2 - Union] Volume: {s2.Volume():.3f}")
        print(f"[Step 2 - Union] Faces: {result.faces().size()} (note: union may change face count due to merges)")
        ok2u = (abs(bb2.xlen-exp_x2) < 1e-3 and abs(bb2.ylen-exp_y2) < 1e-3 and abs(bb2.zlen-exp_z2) < 1e-3
                and abs(bb2.zmin-0.0) < 1e-6 and abs(bb2.zmax-stem_height) < 1e-6)
        print(f"[Step 2 - Union] {'PASS' if ok2u else 'MISMATCH: overall dimensions after union wrong'}")
    
        # --- Final object verification ---
        TOL = 1e-3  # mm tolerance for lengths
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box checks
        assert abs(bb.xlen - flange_len_x) < TOL, f"Overall X length: expected {flange_len_x} mm, got {bb.xlen} mm"
        assert abs(bb.ylen - width_y) < TOL, f"Overall Y width: expected {width_y} mm, got {bb.ylen} mm"
        assert abs(bb.zlen - stem_height) < TOL, f"Overall Z height: expected {stem_height} mm, got {bb.zlen} mm"
        assert abs(bb.zmin - 0.0) < 1e-6, f"Overall zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - stem_height) < 1e-6, f"Overall zmax: expected {stem_height}, got {bb.zmax}"
    
        # Volume: union = stem + flange - overlap
        stem_vol = stem_len_x * width_y * stem_height
        flange_vol = flange_len_x * width_y * flange_extrude
        # Overlap region: intersection in X is stem_len_x, in Y is width_y, in Z is overlap between [0,900] and [750,786] => 36
        overlap_z = max(0.0, min(stem_height, flange_z0 + flange_extrude) - max(0.0, flange_z0))
        overlap_vol = stem_len_x * width_y * overlap_z
        expected_total_vol = stem_vol + flange_vol - overlap_vol
    
        actual_vol = solid.Volume()
        # allow small relative error due to kernel tolerances
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 0.01, f"Volume: expected ~{expected_total_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Sanity: should be a single solid after union
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Feature placement sanity using line intersection: at x=0,y=0 vertical line should pass through solid in stem region.
        # At point (0,0,100) along +Z should intersect at least two faces (enter/exit)
        faces_hit = solid.facesIntersectedByLine((0, 0, 100), (0, 0, 1))
        assert len(faces_hit) >= 2, f"Expected vertical line through stem to intersect >=2 faces, got {len(faces_hit)}"
    
        # Flange existence: at z=flange_z0+1 and y=0, a point at x=flange_len_x/2 - 1 should be inside due to flange.
        test_pt = (flange_len_x/2 - 1.0, 0.0, flange_z0 + 1.0)
        assert solid.isInside(test_pt, tolerance=1e-6), f"Expected point {test_pt} to be inside flange region, but it is not"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00998300/gpt_generated.stl')
