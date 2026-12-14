import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units (interpreted as mm by CadQuery, but we keep them as "units" per prompt)
        L0 = 0.75
        inset = 0.25
        step_h = 0.5
        extrude_t = 0.25
    
        L1 = L0 - inset         # 0.50
        L2 = L0 - 2 * inset     # 0.25
    
        # Translation requested
        tx, ty, tz = 0.375, -0.25, -0.020659
    
        # -------------------------------------------------------------------------
        # Step 1: Create closed 2D profile (outer boundary of connected rectangles)
        # Profile is a "3-step stair" in XY:
        #   y=0..0.5 : x=0..0.75
        #   y=0.5..1.0 : x=0..0.50
        #   y=1.0..1.5 : x=0..0.25
        #
        # Outer boundary points (clockwise):
        # (0,0) -> (0.75,0) -> (0.75,0.5) -> (0.50,0.5) -> (0.50,1.0)
        # -> (0.25,1.0) -> (0.25,1.5) -> (0,1.5) -> close
        # -------------------------------------------------------------------------
        pts = [
            (0.0, 0.0),
            (L0, 0.0),
            (L0, step_h),
            (L1, step_h),
            (L1, 2 * step_h),
            (L2, 2 * step_h),
            (L2, 3 * step_h),
            (0.0, 3 * step_h),
        ]
    
        profile = cq.Workplane("XY").polyline(pts).close()
    
        # --- Debug: Step 1 ---
        # At this stage we only have a wire; face count may be 0 until we make a face.
        # We'll inspect "pending wires" indirectly by attempting to make a face next step.
        print("[Step 1 - 2D wire] Stack size:", profile.size())
        print("[Step 1 - 2D wire] Faces currently selected:", profile.faces().size(), "(expected: 0 before making a face)")
        print("[Step 1 - 2D wire] Edges count:", profile.edges().size(), "(expected: 8)")
        print("[Step 1 - 2D wire] PASS/MISMATCH:",
              "PASS" if profile.edges().size() == 8 else "MISMATCH: unexpected edge count (wire may not be as intended)")
    
        # -------------------------------------------------------------------------
        # Step 2: Create face from wire and extrude to 3D
        # -------------------------------------------------------------------------
        solid = profile.extrude(extrude_t)
    
        # --- Debug: Step 2 ---
        bb2 = solid.val().BoundingBox()
        vol2 = solid.val().Volume()
        # Expected area of 2D profile = 0.75*0.5 + 0.50*0.5 + 0.25*0.5 = 0.75
        expected_area = (L0 + L1 + L2) * step_h
        expected_vol2 = expected_area * extrude_t
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected BB: x={L0:.6f}, y={3*step_h:.6f}, z={extrude_t:.6f}")
        print(f"[Step 2 - Extrude] Volume: {vol2:.9f}, expected: {expected_vol2:.9f}")
        print(f"[Step 2 - Extrude] Faces: {solid.faces().size()} (expected: 10 for this stepped prism: 2 planar caps + 8 side faces)")
        print("[Step 2 - Extrude] PASS/MISMATCH:",
              "PASS" if (abs(bb2.xlen - L0) < 1e-6 and abs(bb2.ylen - 3*step_h) < 1e-6 and abs(bb2.zlen - extrude_t) < 1e-6)
              else "MISMATCH: extrude bounding box not as expected")
    
        # -------------------------------------------------------------------------
        # Step 3: Translate to requested location
        # -------------------------------------------------------------------------
        result = solid.translate((tx, ty, tz))
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        print(f"[Step 3 - Translate] BoundingBox mins: ({bb3.xmin:.6f}, {bb3.ymin:.6f}, {bb3.zmin:.6f})")
        print(f"[Step 3 - Translate] BoundingBox maxs: ({bb3.xmax:.6f}, {bb3.ymax:.6f}, {bb3.zmax:.6f})")
    
        # Before translation, bounding box is:
        # x: [0, 0.75], y: [0, 1.5], z: [0, 0.25]
        # After translation:
        exp_xmin, exp_xmax = tx + 0.0, tx + L0
        exp_ymin, exp_ymax = ty + 0.0, ty + 3 * step_h
        exp_zmin, exp_zmax = tz + 0.0, tz + extrude_t
        print(f"[Step 3 - Translate] Expected mins: ({exp_xmin:.6f}, {exp_ymin:.6f}, {exp_zmin:.6f})")
        print(f"[Step 3 - Translate] Expected maxs: ({exp_xmax:.6f}, {exp_ymax:.6f}, {exp_zmax:.6f})")
        print("[Step 3 - Translate] PASS/MISMATCH:",
              "PASS" if (abs(bb3.xmin-exp_xmin) < 1e-6 and abs(bb3.xmax-exp_xmax) < 1e-6 and
                         abs(bb3.ymin-exp_ymin) < 1e-6 and abs(bb3.ymax-exp_ymax) < 1e-6 and
                         abs(bb3.zmin-exp_zmin) < 1e-6 and abs(bb3.zmax-exp_zmax) < 1e-6)
              else "MISMATCH: translation did not place bounding box as expected")
    
        # -------------------------------------------------------------------------
        # --- Final object verification ---
        # -------------------------------------------------------------------------
        TOL = 1e-6
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L0) < TOL, f"X length: expected {L0}, got {bb.xlen}"
        assert abs(bb.ylen - 3 * step_h) < TOL, f"Y length: expected {3*step_h}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_t) < TOL, f"Z length: expected {extrude_t}, got {bb.zlen}"
    
        # Position after translation (check mins/maxs)
        assert abs(bb.xmin - exp_xmin) < TOL and abs(bb.xmax - exp_xmax) < TOL, (
            f"X placement: expected xmin/xmax {exp_xmin}/{exp_xmax}, got {bb.xmin}/{bb.xmax}"
        )
        assert abs(bb.ymin - exp_ymin) < TOL and abs(bb.ymax - exp_ymax) < TOL, (
            f"Y placement: expected ymin/ymax {exp_ymin}/{exp_ymax}, got {bb.ymin}/{bb.ymax}"
        )
        assert abs(bb.zmin - exp_zmin) < TOL and abs(bb.zmax - exp_zmax) < TOL, (
            f"Z placement: expected zmin/zmax {exp_zmin}/{exp_zmax}, got {bb.zmin}/{bb.zmax}"
        )
    
        # Volume check (based on union-of-rectangles profile area)
        expected_vol = expected_area * extrude_t
        actual_vol = final.Volume()
        assert abs(actual_vol - expected_vol) < 1e-7, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Face type sanity: should be all planar for an extruded polygon
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Face types: expected all planar faces, got planes={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # Deterministic face count for this profile extrusion:
        # Extruding an 8-edge polygon gives: 8 side faces + 2 caps = 10 faces.
        assert result.faces().size() == 10, f"Face count: expected 10, got {result.faces().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00682075/gpt_generated.stl')
