import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        n = 8
        flat_to_flat = 40.0  # across flats
        height = 10.0        # extrusion height
    
        # Derived dimensions
        a = flat_to_flat / 2.0  # apothem (inradius)
        R = a / math.cos(math.pi / n)  # circumradius
        polygon_diameter = 2.0 * R     # for cq.Workplane.polygon()
    
        # --- Step 1: Create regular octagon wire on XY ---
        wp = cq.Workplane("XY").polygon(n, polygon_diameter)
    
        # --- Debug: Step 1 ---
        # polygon() creates a closed wire (not a 2D path needing .close()).
        w = wp.val()
        bb1 = w.BoundingBox()
        print(f"[Step 1 - Octagon wire] BB: x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f} (expected z≈0)")
        print(f"[Step 1 - Octagon wire] Stack size: {wp.size()} (expected: 1)")
        print(f"[Step 1 - Octagon wire] Edge count: {wp.edges().size()} (expected: 8)")
        print(f"[Step 1 - Octagon wire] PASS/MISMATCH: {'PASS' if wp.edges().size()==8 and bb1.zlen < 1e-6 else 'MISMATCH'}")
    
        # --- Step 2: Extrude to solid ---
        result = wp.extrude(height)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        vol2 = solid.Volume()
    
        # Area from apothem (across flats): A = n * a^2 * tan(pi/n)
        expected_area = n * (a ** 2) * math.tan(math.pi / n)
        expected_vol = expected_area * height
    
        print(f"[Step 2 - Extrude] BB: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f} (expected z={height:.3f})")
        print(f"[Step 2 - Extrude] Volume: {vol2:.3f} (expected ~{expected_vol:.3f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 10)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 10)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print(
            f"[Step 2 - Extrude] PASS/MISMATCH: "
            f"{'PASS' if abs(bb2.zlen-height)<1e-3 and result.faces().size()==10 else 'MISMATCH'}"
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        VOL_REL_TOL = 0.02  # 2%
    
        bb = result.val().BoundingBox()
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
        # XY bounding box should be about 2R in both X and Y for a symmetric regular polygon
        assert abs(bb.xlen - 2 * R) < 5 * TOL, f"X size: expected ~{2*R}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * R) < 5 * TOL, f"Y size: expected ~{2*R}, got {bb.ylen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 10, f"Face count: expected 10, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 10, f"Planar faces: expected 10, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        v = result.val().Volume()
        assert abs(v - expected_vol) / expected_vol < VOL_REL_TOL, f"Volume: expected ~{expected_vol}, got {v}"
    
        c = result.val().Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL, f"Center XY: expected near (0,0), got ({c.x},{c.y})"
        assert abs(c.z - height / 2.0) < TOL, f"Center Z: expected {height/2}, got {c.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670441/gpt_generated.stl')
