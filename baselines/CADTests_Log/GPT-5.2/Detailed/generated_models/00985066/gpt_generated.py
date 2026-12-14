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
        # Units: prompt uses meters; CadQuery uses mm. Convert.
        m_to_mm = 1000.0
    
        # --- Parameters (mm) ---
        col_len_x = 0.05 * m_to_mm       # 50
        col_wid_y = 0.35 * m_to_mm       # 350
        beam_len_x = 1.175 * m_to_mm     # 1175
        beam_wid_y = 0.35 * m_to_mm      # 350
    
        col_h_z = 0.725 * m_to_mm        # 725
        beam_h_z = 0.025 * m_to_mm       # 25
    
        # Clarification/interpretation:
        # - "upright columns have a slightly larger width than the horizontal section"
        #   but widths given are both 0.35 m. We'll model exactly per provided widths.
        #   Columns are "larger" in X-thickness than the beam? Not specified; we keep
        #   the beam and columns both 350mm wide in Y; columns are 50mm long in X.
    
        # --- Step 1: Create horizontal section (beam), located at the bottom (z from 0 to beam_h_z) ---
        beam = cq.Workplane("XY").box(
            beam_len_x, beam_wid_y, beam_h_z,
            centered=(True, True, False)  # z starts at 0
        )
    
        # --- Debug: Step 1 ---
        bb = beam.val().BoundingBox()
        print(f"[Step 1 - Beam] BoundingBox (mm): x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Beam] Expected (mm): x={beam_len_x:.2f}, y={beam_wid_y:.2f}, z={beam_h_z:.2f}")
        expected_vol = beam_len_x * beam_wid_y * beam_h_z
        print(f"[Step 1 - Beam] Volume: {beam.val().Volume():.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Beam] Faces: {beam.faces().size()} (expected: 6)")
        print(f"[Step 1 - Beam] {'PASS' if (abs(bb.xlen-beam_len_x)<1e-3 and abs(bb.ylen-beam_wid_y)<1e-3 and abs(bb.zlen-beam_h_z)<1e-3) else 'MISMATCH: beam dimensions'}")
    
        # --- Step 2: Create two upright columns as separate solids, then union them with beam ---
        # Place columns at the ends of the beam in X. Outer faces flush with beam outer faces.
        # Beam spans x=[-beam_len_x/2, +beam_len_x/2].
        # Column centered at x = +/- (beam_len_x/2 - col_len_x/2)
        x_off = (beam_len_x / 2.0) - (col_len_x / 2.0)
    
        left_col = cq.Workplane("XY").box(
            col_len_x, col_wid_y, col_h_z,
            centered=(True, True, False)
        ).translate((-x_off, 0, 0))
    
        right_col = cq.Workplane("XY").box(
            col_len_x, col_wid_y, col_h_z,
            centered=(True, True, False)
        ).translate((x_off, 0, 0))
    
        # Union into one part
        result = beam.union(left_col).union(right_col)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        # Expected extents:
        # X: beam_len_x (columns flush with ends)
        # Y: 350
        # Z: col_h_z (since columns taller)
        expected_vol = (
            beam_len_x * beam_wid_y * beam_h_z
            + 2.0 * (col_len_x * col_wid_y * col_h_z)
            - 2.0 * (col_len_x * col_wid_y * beam_h_z)  # overlap of each column with beam thickness
        )
        print(f"[Step 2 - Union beam+columns] BoundingBox (mm): x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Union beam+columns] Expected (mm): x={beam_len_x:.2f}, y={beam_wid_y:.2f}, z={col_h_z:.2f}")
        print(f"[Step 2 - Union beam+columns] Volume: {result.val().Volume():.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Union beam+columns] Faces: {result.faces().size()} (info; depends on merges)")
        print(f"[Step 2 - Union beam+columns] Planar faces: {result.faces('%Plane').size()} (expected: all faces planar)")
        print(f"[Step 2 - Union beam+columns] {'PASS' if (abs(bb.xlen-beam_len_x)<1e-3 and abs(bb.ylen-beam_wid_y)<1e-3 and abs(bb.zlen-col_h_z)<1e-3) else 'MISMATCH: overall dimensions'}")
    
        # --- Step 3: (Optional) Ensure it's a single solid (not a compound of disconnected solids) ---
        # The unions should make a single solid because columns overlap beam in Z (0..25).
        # --- Debug: Step 3 ---
        solids_n = result.solids().size()
        print(f"[Step 3 - Solid check] Solids count: {solids_n} (expected: 1)")
        print(f"[Step 3 - Solid check] {'PASS' if solids_n==1 else 'MISMATCH: expected a single solid'}")
    
        # --- Final object verification ---
        TOL = 1e-3  # mm
        obj = result.val()
        bb = obj.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - beam_len_x) < TOL, f"Overall X length: expected {beam_len_x} mm, got {bb.xlen} mm"
        assert abs(bb.ylen - beam_wid_y) < TOL, f"Overall Y width: expected {beam_wid_y} mm, got {bb.ylen} mm"
        assert abs(bb.zlen - col_h_z) < TOL, f"Overall Z height: expected {col_h_z} mm, got {bb.zlen} mm"
    
        # Placement in Z: should start at z=0
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0 mm, got {bb.zmin} mm"
        assert abs(bb.zmax - col_h_z) < TOL, f"Z max: expected {col_h_z} mm, got {bb.zmax} mm"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check (union of 3 boxes with overlap)
        actual_vol = obj.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.2f} mm^3, got {actual_vol:.2f} mm^3 (rel err {rel_err:.4f})"
    
        # Face types: should be all planar (no cylinders etc.)
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Face types: expected all planar, planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        # Symmetry about YZ plane: center of mass x should be ~0
        com = cq.Shape.centerOfMass(obj)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00985066/gpt_generated.stl')
