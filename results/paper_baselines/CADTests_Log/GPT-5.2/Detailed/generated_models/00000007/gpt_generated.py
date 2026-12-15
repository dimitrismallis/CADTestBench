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
        # Parameters
        r = 0.75
        h = 0.20923
        TOL = 1e-4
    
        # --- Step 1: Create 2D circle sketch on XY plane ---
        wp = cq.Workplane("XY").circle(r)
    
        # --- Debug: Step 1 ---
        # Pending wires are not a solid yet; we can still inspect wire/edge counts.
        print("[Step 1 - Circle sketch] Stack size:", wp.size())
        print("[Step 1 - Circle sketch] Edges count:", wp.edges().size(), "(expected: 1 circle edge)")
        print("[Step 1 - Circle sketch] Faces count:", wp.faces().size(), "(expected: 0 faces before extrude)")
        print("[Step 1 - Circle sketch] PASS/MISMATCH:",
              "PASS" if (wp.edges().size() == 1 and wp.faces().size() == 0) else "MISMATCH: unexpected pre-extrude topology")
    
        # --- Step 2: Extrude circle to height h (create cylinder) ---
        result = wp.extrude(h)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_x = 2 * r
        expected_y = 2 * r
        expected_z = h
        expected_vol = math.pi * (r ** 2) * h
    
        print(f"[Step 2 - Extrude cylinder] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude cylinder] Expected BB: x={expected_x:.6f}, y={expected_y:.6f}, z={expected_z:.6f}")
        print(f"[Step 2 - Extrude cylinder] Volume: {solid.Volume():.9f}, expected: {expected_vol:.9f}")
        print(f"[Step 2 - Extrude cylinder] Faces total: {result.faces().size()} (expected: 3)")
        print(f"[Step 2 - Extrude cylinder] Planar faces: {result.faces('%Plane').size()} (expected: 2)")
        print(f"[Step 2 - Extrude cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        step2_pass = (
            abs(bb.xlen - expected_x) < 1e-6 and
            abs(bb.ylen - expected_y) < 1e-6 and
            abs(bb.zlen - expected_z) < 1e-6 and
            abs(solid.Volume() - expected_vol) / expected_vol < 1e-6 and
            result.faces("%Plane").size() == 2 and
            result.faces("%Cylinder").size() == 1
        )
        print("[Step 2 - Extrude cylinder] PASS/MISMATCH:", "PASS" if step2_pass else "MISMATCH: cylinder does not match expectations")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - (2 * r)) < TOL, f"X size: expected {2*r}, got {bb.xlen}"
        assert abs(bb.ylen - (2 * r)) < TOL, f"Y size: expected {2*r}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Z height: expected {h}, got {bb.zlen}"
    
        expected_vol = math.pi * (r ** 2) * h
        assert abs(solid.Volume() - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol}, got {solid.Volume()}"
        )
    
        # Topology checks (stable for a simple cylinder)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 3, f"Faces: expected 3 (2 planar + 1 cylindrical), got {result.faces().size()}"
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Centering sanity: cylinder made from circle on XY and extruded +Z should span z=[0,h]
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - h) < TOL, f"Z max: expected {h}, got {bb.zmax}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00000007/gpt_generated.stl')
