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
        length = 1.5
        width = 0.40625
        height = 0.023438
        hole_diameter = 0.046875
        hole_radius = hole_diameter / 2.0  # 0.0234375
    
        side_padding = 0.048699
        width_padding = 0.039062
        left_padding = 0.242188
        right_padding = 0.242228
    
        # Box is centered at origin: X in [-0.75, 0.75], Y in [-0.203125, 0.203125]
        # Hole 1 (single, near left end): centered along width
        hole1_x = -length / 2.0 + left_padding   # -0.75 + 0.242188 = -0.507812
        hole1_y = 0.0
    
        # Holes 2 & 3 (near right end, symmetric about Y=0)
        hole23_x = length / 2.0 - right_padding  # 0.75 - 0.242228 = 0.507772
        hole23_y = width / 2.0 - side_padding    # 0.203125 - 0.048699 = 0.154426
    
        print(f"[Params] Box: {length} x {width} x {height}")
        print(f"[Params] Hole diameter: {hole_diameter}, radius: {hole_radius}")
        print(f"[Params] Hole 1 position: ({hole1_x:.6f}, {hole1_y:.6f})")
        print(f"[Params] Holes 2&3 position: ({hole23_x:.6f}, ±{hole23_y:.6f})")
    
        # --- Step 1: Create base box ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        print(f"\n[Step 1 - Base box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected: {length} x {width} x {height}")
        print(f"[Step 1 - Base box] Volume: {vol:.8f} (expected: {expected_vol:.8f})")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - length) < 0.001 and abs(bb.ylen - width) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Add three cylindrical holes ---
        # Hole 1: single hole near left end, centered along width
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(hole1_x, hole1_y)])
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2a ---
        bb = result.val().BoundingBox()
        vol_after_h1 = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 2a - Hole 1] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2a - Hole 1] Volume: {vol_after_h1:.8f}")
        hole_vol_1 = math.pi * hole_radius**2 * height
        print(f"[Step 2a - Hole 1] Expected volume: {expected_vol - hole_vol_1:.8f}")
        print(f"[Step 2a - Hole 1] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2a - Hole 1] {'PASS' if cyl_faces == 1 else 'MISMATCH: cylindrical face count wrong'}")
    
        # Holes 2 & 3: two symmetric holes near right end
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(hole23_x, hole23_y), (hole23_x, -hole23_y)])
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2b ---
        bb = result.val().BoundingBox()
        vol_after_h23 = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 2b - Holes 2&3] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2b - Holes 2&3] Volume: {vol_after_h23:.8f}")
        hole_vol_3 = 3 * math.pi * hole_radius**2 * height
        print(f"[Step 2b - Holes 2&3] Expected volume: {expected_vol - hole_vol_3:.8f}")
        print(f"[Step 2b - Holes 2&3] Cylindrical faces: {cyl_faces} (expected: 3)")
        print(f"[Step 2b - Holes 2&3] {'PASS' if cyl_faces == 3 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Step 3: Translate up by half height so base aligns with Z=0 ---
        half_height = height / 2.0
        result = result.translate((0, 0, half_height))
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 3 - Translate] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Translate] Z range: [{bb.zmin:.6f}, {bb.zmax:.6f}] (expected: [0, {height:.6f}])")
        print(f"[Step 3 - Translate] Volume: {result.val().Volume():.8f}")
        print(f"[Step 3 - Translate] {'PASS' if abs(bb.zmin) < 0.001 and abs(bb.zmax - height) < 0.001 else 'MISMATCH: Z translation wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
    
        # Z alignment: base at Z=0
        assert abs(bb.zmin) < TOL, f"Z min (base): expected 0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max (top): expected {height}, got {bb.zmax}"
    
        # Volume check: box minus 3 cylindrical holes
        expected_vol_final = length * width * height - 3 * math.pi * hole_radius**2 * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_final) / expected_vol_final < 0.05, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical faces: 3 holes
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 3, f"Cylindrical faces: expected 3, got {cyl_count}"
    
        # Planar faces: 6 (box) + 2 per hole top/bottom ring = 6 + 6 = 12
        # Actually: box has 6 faces, each hole adds 2 annular faces (top and bottom rings) = 6 + 6 = 12
        planar_count = result.faces("%Plane").size()
        print(f"\n[Final] Planar faces: {planar_count}")
        print(f"[Final] Cylindrical faces: {cyl_count}")
        print(f"[Final] Total faces: {result.faces().size()}")
        print(f"[Final] Volume: {actual_vol:.8f} (expected: {expected_vol_final:.8f})")
        print(f"[Final] BBox Z: [{bb.zmin:.6f}, {bb.zmax:.6f}]")
        print("[Final] All assertions PASSED")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00996473/gpt_generated.stl')
