import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Base square extrusion 1.5 x 1.5 x 0.1125 ---
        result = cq.Workplane("XY").rect(1.5, 1.5).extrude(0.1125)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_step1 = 1.5 * 1.5 * 0.1125
        face_count = result.faces().size()
        print(f"[Step 1 - Base extrusion] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base extrusion] Expected dims: 1.5 x 1.5 x 0.1125")
        print(f"[Step 1 - Base extrusion] Volume: {vol:.6f}, Expected: {expected_vol_step1:.6f}")
        print(f"[Step 1 - Base extrusion] Face count: {face_count} (expected 6 for a box)")
        print(f"[Step 1 - Base extrusion] X dim: {'PASS' if abs(bb.xlen - 1.5) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base extrusion] Y dim: {'PASS' if abs(bb.ylen - 1.5) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base extrusion] Z dim: {'PASS' if abs(bb.zlen - 0.1125) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base extrusion] Volume: {'PASS' if abs(vol - expected_vol_step1) < 0.0001 else 'MISMATCH'}")
        print(f"[Step 1 - Base extrusion] Faces: {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Step 2: Center hole with diameter 0.15 (radius 0.075) ---
        result = result.faces(">Z").workplane().hole(0.15)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * (0.075 ** 2) * 0.1125
        expected_vol_step2 = expected_vol_step1 - hole_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        circ_edges = result.edges("%Circle").size()
        print(f"\n[Step 2 - Center hole] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Center hole] Volume: {vol2:.6f}, Expected: {expected_vol_step2:.6f}")
        print(f"[Step 2 - Center hole] Face count: {face_count2} (expected 7: 6 box faces + 1 cylinder)")
        print(f"[Step 2 - Center hole] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 2 - Center hole] Circular edges: {circ_edges} (expected 2: top and bottom circles)")
        print(f"[Step 2 - Center hole] X dim: {'PASS' if abs(bb2.xlen - 1.5) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Center hole] Y dim: {'PASS' if abs(bb2.ylen - 1.5) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Center hole] Z dim: {'PASS' if abs(bb2.zlen - 0.1125) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Center hole] Volume: {'PASS' if abs(vol2 - expected_vol_step2) < 0.0001 else 'MISMATCH'}")
        print(f"[Step 2 - Center hole] Cylindrical faces: {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
        print(f"[Step 2 - Center hole] Circular edges: {'PASS' if circ_edges == 2 else 'MISMATCH'}")
    
        # Check hole is centered (center of mass should be at origin in XY)
        center = result.val().Center()
        print(f"[Step 2 - Center hole] Center of mass: ({center.x:.6f}, {center.y:.6f}, {center.z:.6f})")
        print(f"[Step 2 - Center hole] Center X~0: {'PASS' if abs(center.x) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Center hole] Center Y~0: {'PASS' if abs(center.y) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Center hole] Center Z~0.05625: {'PASS' if abs(center.z - 0.05625) < 0.001 else 'MISMATCH'}")
    
        # Check hole passes through: a point at center (0,0,0.05) should be outside the solid
        solid = result.val()
        inside_center = solid.isInside((0, 0, 0.05625))
        print(f"[Step 2 - Center hole] Point at hole center is inside solid: {inside_center} (expected False)")
        print(f"[Step 2 - Center hole] Hole through-check: {'PASS' if not inside_center else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_final = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - 1.5) < TOL, f"X dimension: expected 1.5, got {bb_final.xlen:.6f}"
        assert abs(bb_final.ylen - 1.5) < TOL, f"Y dimension: expected 1.5, got {bb_final.ylen:.6f}"
        assert abs(bb_final.zlen - 0.1125) < TOL, f"Z dimension: expected 0.1125, got {bb_final.zlen:.6f}"
    
        # Volume check
        base_vol = 1.5 * 1.5 * 0.1125
        hole_vol_final = math.pi * (0.075 ** 2) * 0.1125
        expected_final_vol = base_vol - hole_vol_final
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) < 0.0001, \
            f"Volume: expected {expected_final_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: 6 box faces + 1 cylindrical face = 7
        assert result.faces().size() == 7, \
            f"Face count: expected 7, got {result.faces().size()}"
    
        # Cylindrical face count: exactly 1 (the hole wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Circular edge count: 2 (top and bottom of hole)
        assert result.edges("%Circle").size() == 2, \
            f"Circular edges: expected 2, got {result.edges('%Circle').size()}"
    
        # Hole is centered: center of mass X and Y should be ~0
        com = result.val().Center()
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x:.6f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y:.6f}"
        assert abs(com.z - 0.05625) < TOL, f"Center of mass Z: expected ~0.05625, got {com.z:.6f}"
    
        # Hole passes through: center of solid should be outside (hole is there)
        solid_final = result.val()
        assert not solid_final.isInside((0, 0, 0.05625)), \
            "Expected point at hole center (0,0,0.05625) to be outside solid, but it was inside"
    
        # Bounding box min/max symmetry (centered on origin in XY)
        assert abs(bb_final.xmin + 0.75) < TOL, f"xmin: expected -0.75, got {bb_final.xmin:.6f}"
        assert abs(bb_final.xmax - 0.75) < TOL, f"xmax: expected +0.75, got {bb_final.xmax:.6f}"
        assert abs(bb_final.ymin + 0.75) < TOL, f"ymin: expected -0.75, got {bb_final.ymin:.6f}"
        assert abs(bb_final.ymax - 0.75) < TOL, f"ymax: expected +0.75, got {bb_final.ymax:.6f}"
        assert abs(bb_final.zmin) < TOL, f"zmin: expected 0.0, got {bb_final.zmin:.6f}"
        assert abs(bb_final.zmax - 0.1125) < TOL, f"zmax: expected 0.1125, got {bb_final.zmax:.6f}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00672804/gpt_generated.stl')
