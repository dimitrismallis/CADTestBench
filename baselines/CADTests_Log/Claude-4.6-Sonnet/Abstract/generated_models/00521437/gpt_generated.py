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
        base_width  = 150.0   # X dimension
        base_height = 10.0    # Y dimension (width/height ratio = 15:1)
        base_depth  = 5.0     # Z extrusion depth
    
        hole_width  = 60.0    # X dimension of each hole
        hole_height = 4.0     # Y dimension of each hole
        hole_depth  = base_depth  # through-holes
    
        # Hole centers: symmetric about Y-axis
        # Gap between holes = 15mm, margin from outer edges = 7.5mm
        hole_cx_right =  37.5   # center of right hole
        hole_cx_left  = -37.5   # center of left hole
        hole_cy       =  0.0    # centered in Y
    
        # --- Step 1: Base extruded rectangle ---
        result = cq.Workplane("XY").rect(base_width, base_height).extrude(base_depth)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = base_width * base_height * base_depth
        print(f"[Step 1 - Base rect] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base rect] Expected:    x={base_width:.2f}, y={base_height:.2f}, z={base_depth:.2f}")
        print(f"[Step 1 - Base rect] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base rect] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base rect] Width/Height ratio: {base_width/base_height:.1f} (expected ~10-15)")
        print(f"[Step 1 - Base rect] {'PASS' if abs(bb.xlen - base_width) < 0.01 and abs(bb.ylen - base_height) < 0.01 and abs(bb.zlen - base_depth) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut BOTH rectangular holes in one operation using pushPoints ---
        # pushPoints places the sketch origin at each point (absolute coords on the workplane)
        # The top face workplane is centered at (0,0) on the XY plane at z=base_depth
        result = (
            result
            .faces(">Z").workplane()
            .pushPoints([(hole_cx_right, hole_cy), (hole_cx_left, hole_cy)])
            .rect(hole_width, hole_height)
            .cutBlind(-hole_depth)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_final = base_width * base_height * base_depth - 2 * hole_width * hole_height * hole_depth
        print(f"\n[Step 2 - Both holes] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Both holes] Volume: {vol:.2f} (expected: {expected_vol_final:.2f})")
        print(f"[Step 2 - Both holes] Faces: {result.faces().size()} (expected: 14 after 2 rect holes)")
        print(f"[Step 2 - Both holes] {'PASS' if abs(vol - expected_vol_final) < 0.1 else 'MISMATCH: volume wrong'}")
    
        # --- Debug: Geometry checks ---
        solid = result.val()
    
        # Points inside the holes (should NOT be inside solid)
        right_hole_pt = cq.Vector(hole_cx_right, hole_cy, base_depth / 2)
        left_hole_pt  = cq.Vector(hole_cx_left,  hole_cy, base_depth / 2)
        # Points in solid material (should be inside solid)
        solid_pt_right_edge = cq.Vector(base_width/2 - 3, 0, base_depth / 2)
        solid_pt_center     = cq.Vector(0, 0, base_depth / 2)
    
        print(f"\n[Debug - Point checks]")
        print(f"  Right hole center inside solid: {solid.isInside(right_hole_pt)} (expected: False)")
        print(f"  Left  hole center inside solid: {solid.isInside(left_hole_pt)}  (expected: False)")
        print(f"  Right edge material inside solid: {solid.isInside(solid_pt_right_edge)} (expected: True)")
        print(f"  Center bridge inside solid: {solid.isInside(solid_pt_center)} (expected: True)")
    
        # Check symmetry: center of mass should be at x=0, y=0
        com = cq.Shape.centerOfMass(solid)
        print(f"\n[Debug - Center of mass] x={com.x:.4f}, y={com.y:.4f}, z={com.z:.4f}")
        print(f"  Expected: x≈0, y≈0, z≈{base_depth/2:.2f}")
        print(f"  Symmetry: {'PASS' if abs(com.x) < 0.01 and abs(com.y) < 0.01 else 'MISMATCH: not symmetric'}")
    
        # Check margins
        gap_between_holes = (hole_cx_right - hole_width/2) - (hole_cx_left + hole_width/2)
        margin_outer_x    = base_width/2 - (hole_cx_right + hole_width/2)
        margin_y          = (base_height - hole_height) / 2
        print(f"\n[Debug - Margins]")
        print(f"  Gap between holes (X): {gap_between_holes:.2f}mm (expected: 15.0mm)")
        print(f"  Outer X margin:        {margin_outer_x:.2f}mm (expected: 7.5mm)")
        print(f"  Y margin (each side):  {margin_y:.2f}mm (expected: 3.0mm)")
        print(f"  Margins OK: {'PASS' if gap_between_holes > 0 and margin_outer_x > 0 and margin_y > 0 else 'MISMATCH: holes touch edge or each other'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box should match base rectangle
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - base_width)  < TOL, f"X extent: expected {base_width}, got {bb.xlen}"
        assert abs(bb.ylen - base_height) < TOL, f"Y extent: expected {base_height}, got {bb.ylen}"
        assert abs(bb.zlen - base_depth)  < TOL, f"Z extent: expected {base_depth}, got {bb.zlen}"
    
        # Volume: base minus two holes
        expected_vol = base_width * base_height * base_depth - 2 * hole_width * hole_height * hole_depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < 0.1, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Width/height ratio of base rectangle
        assert base_width / base_height >= 10, \
            f"Width/height ratio: expected >= 10, got {base_width/base_height}"
    
        # Holes are through-holes (points inside holes are NOT inside solid)
        solid = result.val()
        assert not solid.isInside(right_hole_pt), \
            "Right hole center should NOT be inside solid"
        assert not solid.isInside(left_hole_pt), \
            "Left hole center should NOT be inside solid"
    
        # Material exists at outer edges and center bridge
        assert solid.isInside(solid_pt_right_edge), \
            "Right edge material should be inside solid"
        assert solid.isInside(solid_pt_center), \
            "Center bridge should be inside solid"
    
        # Symmetry: center of mass at x≈0, y≈0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.01, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < 0.01, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.z - base_depth/2) < 0.01, f"Center of mass Z: expected {base_depth/2}, got {com.z}"
    
        # Holes don't touch each other or edges
        assert gap_between_holes > 0, \
            f"Gap between holes must be > 0, got {gap_between_holes}"
        assert margin_outer_x > 0, \
            f"Outer X margin must be > 0, got {margin_outer_x}"
        assert margin_y > 0, \
            f"Y margin must be > 0, got {margin_y}"
    
        # Each hole is slightly less than half the base rectangle size
        half_base_area = (base_width / 2) * base_height
        hole_area = hole_width * hole_height
        assert hole_area < half_base_area, \
            f"Hole area {hole_area} must be < half base area {half_base_area}"
    
        # Face count: 6 (base) + 4 per hole (bottom + 4 walls, top face split) = 14
        face_count = result.faces().size()
        print(f"\n[Final] Face count: {face_count}")
        assert face_count == 14, f"Face count: expected 14, got {face_count}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00521437/gpt_generated.stl')
