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
        thickness = 0.03
        base = 0.75
        height = 0.75
    
        # --- Step 1: Draw right triangle in XZ plane ---
        # Right triangle: base=0.75 along X, height=0.75 along Z
        # Vertices: (0,0), (0.75,0), (0,0.75) in XZ plane
        # Using "XZ" workplane so normal is along Y
        triangle = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = triangle.size()
        print(f"[Step 1 - Triangle wire] Stack size: {wire_count}")
        print(f"[Step 1 - Triangle wire] Expected: 1 wire on stack")
        print(f"[Step 1 - Triangle wire] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 wire'}")
    
        # --- Step 2: Extrude the triangle along Y (normal to XZ plane) ---
        prism = triangle.extrude(thickness)
    
        # --- Debug: Step 2 ---
        bb = prism.val().BoundingBox()
        vol = prism.val().Volume()
        expected_vol = 0.5 * base * height * thickness
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected bbox: x=0.75, y=0.03, z=0.75")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Extrude] Faces: {prism.faces().size()} (expected: 5 for triangular prism)")
        bbox_ok = abs(bb.xlen - 0.75) < 0.01 and abs(bb.ylen - 0.03) < 0.01 and abs(bb.zlen - 0.75) < 0.01
        print(f"[Step 2 - Extrude] BBox {'PASS' if bbox_ok else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) < 0.0001 else 'MISMATCH'}")
    
        # --- Step 3: Inspect Y range before translation ---
        bb_before = prism.val().BoundingBox()
        y_center_before = (bb_before.ymin + bb_before.ymax) / 2
        print(f"[Step 3 - Before translate] Y range: {bb_before.ymin:.4f} to {bb_before.ymax:.4f}")
        print(f"[Step 3 - Before translate] Y center: {y_center_before:.4f}")
    
        # Translate by -y_center_before to bring center to Y=0
        translate_y = -y_center_before
        print(f"[Step 3 - Before translate] Will translate Y by: {translate_y:.4f}")
    
        result = prism.translate((0, translate_y, 0))
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        y_center_after = (bb.ymin + bb.ymax) / 2
        print(f"[Step 3 - Translate] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 3 - Translate] Y range: {bb.ymin:.4f} to {bb.ymax:.4f}")
        print(f"[Step 3 - Translate] Expected Y range: -0.015 to 0.015")
        print(f"[Step 3 - Translate] Center Y: {y_center_after:.4f} (expected: 0.0)")
        print(f"[Step 3 - Translate] Volume: {vol:.6f}")
        y_centered = abs(y_center_after) < 0.001
        print(f"[Step 3 - Translate] Y-centering {'PASS' if y_centered else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = 0.5 * base * height * thickness
    
        # Bounding box dimensions
        assert abs(bb.xlen - 0.75) < TOL, f"X dimension: expected 0.75, got {bb.xlen:.6f}"
        assert abs(bb.ylen - 0.03) < TOL, f"Y dimension (thickness): expected 0.03, got {bb.ylen:.6f}"
        assert abs(bb.zlen - 0.75) < TOL, f"Z dimension: expected 0.75, got {bb.zlen:.6f}"
    
        # Y-axis centering
        y_center = (bb.ymin + bb.ymax) / 2
        assert abs(y_center) < TOL, f"Y center: expected 0.0, got {y_center:.6f}"
        assert abs(bb.ymin - (-thickness / 2)) < TOL, f"Y min: expected {-thickness/2:.4f}, got {bb.ymin:.6f}"
        assert abs(bb.ymax - (thickness / 2)) < TOL, f"Y max: expected {thickness/2:.4f}, got {bb.ymax:.6f}"
    
        # Volume check
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {vol:.6f}"
    
        # Face count: triangular prism has 5 faces (2 triangular + 3 rectangular)
        face_count = result.faces().size()
        assert face_count == 5, f"Face count: expected 5, got {face_count}"
    
        # Planar faces: all 5 faces of a triangular prism are planar
        planar_count = result.faces("%Plane").size()
        assert planar_count == 5, f"Planar face count: expected 5, got {planar_count}"
    
        # X range: should start at 0 (right angle vertex at x=0)
        assert abs(bb.xmin) < TOL, f"X min: expected 0.0, got {bb.xmin:.6f}"
        assert abs(bb.xmax - 0.75) < TOL, f"X max: expected 0.75, got {bb.xmax:.6f}"
    
        # Z range: should start at 0 (right angle vertex at z=0)
        assert abs(bb.zmin) < TOL, f"Z min: expected 0.0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - 0.75) < TOL, f"Z max: expected 0.75, got {bb.zmax:.6f}"
    
        print("\n[Final verification] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00675092/gpt_generated.stl')
