import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Base box 0.75 x 0.75 x 0.25, corner at origin ---
        result = cq.Workplane("XY").box(0.75, 0.75, 0.25, centered=False)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = 0.75 * 0.75 * 0.25
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Base box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base box] xmin={bb.xmin:.4f}, xmax={bb.xmax:.4f}, "
              f"ymin={bb.ymin:.4f}, ymax={bb.ymax:.4f}, zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen-0.75)<0.001 and abs(bb.ylen-0.75)<0.001 and abs(bb.zlen-0.25)<0.001 else 'MISMATCH'}")
    
        # --- Step 2: Build cut tool overlapping the base interior ---
        # Base box: x=[0, 0.75], y=[0, 0.75], z=[0, 0.25]
        # Small square: 0.15 x 0.15, top-right corner at (0.75, 0.75)
        # => occupies x=[0.60, 0.75], y=[0.60, 0.75]
        # => center: (0.675, 0.675)
        #
        # The cut tool must OVERLAP with the base interior.
        # Place the cut tool so it spans z=[-0.25, 0.25] (centered at z=0, height=0.5)
        # This ensures it overlaps with the base (z=[0, 0.25]).
        # The "negative extrude by 0.5" from the top face means cutting downward 0.5 units.
    
        small_size = 0.75 / 5.0  # = 0.15
        small_cx_world = 0.75 - small_size / 2.0  # = 0.675
        small_cy_world = 0.75 - small_size / 2.0  # = 0.675
    
        # Cut tool: centered at (0.675, 0.675, 0.0), height=0.5
        # => z=[-0.25, 0.25], which fully overlaps the base z=[0, 0.25]
        cut_tool = cq.Workplane(
            cq.Plane(
                origin=(small_cx_world, small_cy_world, 0.0),
                xDir=(1, 0, 0),
                normal=(0, 0, 1)
            )
        ).rect(small_size, small_size).extrude(0.5, both=True)
        # both=True extrudes in both directions: z=[-0.25, 0.25]
    
        # --- Debug: Step 2a - cut tool ---
        bb_ct = cut_tool.val().BoundingBox()
        print(f"\n[Step 2a - Cut tool] BoundingBox: x={bb_ct.xlen:.4f}, y={bb_ct.ylen:.4f}, z={bb_ct.zlen:.4f}")
        print(f"[Step 2a - Cut tool] xmin={bb_ct.xmin:.4f}, xmax={bb_ct.xmax:.4f}")
        print(f"[Step 2a - Cut tool] ymin={bb_ct.ymin:.4f}, ymax={bb_ct.ymax:.4f}")
        print(f"[Step 2a - Cut tool] zmin={bb_ct.zmin:.4f}, zmax={bb_ct.zmax:.4f}")
        print(f"[Step 2a - Cut tool] Expected: x=[0.60,0.75], y=[0.60,0.75], z=[-0.25,0.25]")
        ct_pass = (abs(bb_ct.xmin - 0.60) < 0.001 and abs(bb_ct.xmax - 0.75) < 0.001 and
                   abs(bb_ct.ymin - 0.60) < 0.001 and abs(bb_ct.ymax - 0.75) < 0.001 and
                   abs(bb_ct.zmin - (-0.25)) < 0.001 and abs(bb_ct.zmax - 0.25) < 0.001)
        print(f"[Step 2a - Cut tool] {'PASS' if ct_pass else 'MISMATCH: cut tool position wrong'}")
    
        # Apply the cut
        result = result.cut(cut_tool)
    
        # --- Debug: Step 2b - after cut ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        # Cut removes overlap: x=[0.60,0.75], y=[0.60,0.75], z=[0,0.25]
        cut_vol = small_size * small_size * 0.25
        expected_vol2 = expected_vol - cut_vol
        print(f"\n[Step 2b - After cut] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2b - After cut] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 2b - After cut] Faces: {result.faces().size()}")
        print(f"[Step 2b - After cut] xmin={bb2.xmin:.4f}, xmax={bb2.xmax:.4f}")
        print(f"[Step 2b - After cut] ymin={bb2.ymin:.4f}, ymax={bb2.ymax:.4f}")
        print(f"[Step 2b - After cut] zmin={bb2.zmin:.4f}, zmax={bb2.zmax:.4f}")
        vol_pass = abs(vol2 - expected_vol2) < 0.0001
        print(f"[Step 2b - After cut] Volume check: {'PASS' if vol_pass else f'MISMATCH: got {vol2:.6f}, expected {expected_vol2:.6f}'}")
    
        shape = result.val()
        inside_cut = shape.isInside((0.675, 0.675, 0.125))
        print(f"[Step 2b - After cut] Point at cut center (0.675,0.675,0.125) inside solid: {inside_cut} (expected: False)")
        print(f"[Step 2b - After cut] Cut check: {'PASS' if not inside_cut else 'MISMATCH: cut region still solid'}")
    
        inside_base = shape.isInside((0.3, 0.3, 0.125))
        print(f"[Step 2b - After cut] Point at base center (0.3,0.3,0.125) inside solid: {inside_base} (expected: True)")
        print(f"[Step 2b - After cut] Base check: {'PASS' if inside_base else 'MISMATCH: base region not solid'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
        shape_f = result.val()
    
        # Bounding box: overall still 0.75 x 0.75 x 0.25
        assert abs(bb_f.xlen - 0.75) < TOL, f"X extent: expected 0.75, got {bb_f.xlen}"
        assert abs(bb_f.ylen - 0.75) < TOL, f"Y extent: expected 0.75, got {bb_f.ylen}"
        assert abs(bb_f.zlen - 0.25) < TOL, f"Z extent: expected 0.25, got {bb_f.zlen}"
    
        # Box starts at origin
        assert abs(bb_f.xmin - 0.0) < TOL, f"xmin: expected 0.0, got {bb_f.xmin}"
        assert abs(bb_f.ymin - 0.0) < TOL, f"ymin: expected 0.0, got {bb_f.ymin}"
        assert abs(bb_f.zmin - 0.0) < TOL, f"zmin: expected 0.0, got {bb_f.zmin}"
        assert abs(bb_f.xmax - 0.75) < TOL, f"xmax: expected 0.75, got {bb_f.xmax}"
        assert abs(bb_f.ymax - 0.75) < TOL, f"ymax: expected 0.75, got {bb_f.ymax}"
        assert abs(bb_f.zmax - 0.25) < TOL, f"zmax: expected 0.25, got {bb_f.zmax}"
    
        # Volume: base minus corner cutout (within base height 0.25)
        expected_vol_f = 0.75 * 0.75 * 0.25 - 0.15 * 0.15 * 0.25
        assert abs(vol_f - expected_vol_f) < TOL, \
            f"Volume: expected {expected_vol_f:.6f}, got {vol_f:.6f}"
    
        # Cut region should be empty
        assert not shape_f.isInside((0.675, 0.675, 0.125)), \
            "Cut region center (0.675,0.675,0.125) should be outside solid"
        assert not shape_f.isInside((0.70, 0.70, 0.10)), \
            "Point (0.70,0.70,0.10) in cut region should be outside solid"
        assert not shape_f.isInside((0.74, 0.74, 0.05)), \
            "Point near top-right corner (within cut) should be outside solid"
    
        # Base region should be solid
        assert shape_f.isInside((0.3, 0.3, 0.125)), \
            "Base center (0.3,0.3,0.125) should be inside solid"
        assert shape_f.isInside((0.1, 0.1, 0.05)), \
            "Corner of base (0.1,0.1,0.05) should be inside solid"
        assert shape_f.isInside((0.4, 0.4, 0.20)), \
            "Point (0.4,0.4,0.20) near top of base should be inside solid"
    
        # Face count: more than 6 after cut
        face_count = result.faces().size()
        assert face_count > 6, f"Expected more than 6 faces after cut, got {face_count}"
    
        print(f"\n[Final verification] ALL ASSERTIONS PASSED")
        print(f"[Final] BBox: {bb_f.xlen:.4f} x {bb_f.ylen:.4f} x {bb_f.zlen:.4f}")
        print(f"[Final] Volume: {vol_f:.6f} (expected: {expected_vol_f:.6f})")
        print(f"[Final] Faces: {face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520976/gpt_generated.stl')
