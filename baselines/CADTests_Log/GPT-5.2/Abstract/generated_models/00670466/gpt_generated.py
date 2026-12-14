import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        base = 60.0        # mm (wide base)
        height = 4.0       # mm (small height -> base angles close to 90 degrees)
        thickness = 12.0   # mm extrusion in +Z
    
        # Derived: base angle at each end of base (in degrees), for debug/validation
        # For isosceles triangle with base b and height h:
        # base angle = arctan( (2h) / b ) in radians
        base_angle_deg = math.degrees(math.atan((2.0 * height) / base))
    
        # --- Step 1: Create isosceles triangle sketch (wire) on XY ---
        # Place base on Y=0 from (-base/2,0) to (+base/2,0) and apex at (0,height)
        tri = (
            cq.Workplane("XY")
            .moveTo(-base / 2.0, 0)
            .lineTo(base / 2.0, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        # Note: this is a planar wire (no volume yet)
        tri_bb = tri.val().BoundingBox()
        print("[Step 1 - Triangle wire] Parameters:")
        print(f"  base={base:.2f}, height={height:.2f} -> base angle ≈ {base_angle_deg:.2f}° (close to 90° means this should be small)")
        print(f"[Step 1 - Triangle wire] BoundingBox (wire): xlen={tri_bb.xlen:.2f}, ylen={tri_bb.ylen:.2f}, zlen={tri_bb.zlen:.2f} (expected zlen~0)")
        print(f"[Step 1 - Triangle wire] Edges: {tri.edges().size()} (expected: 3)")
        print(f"[Step 1 - Triangle wire] Faces (should be 0 before extrude): {tri.faces().size()} (expected: 0)")
        print(f"[Step 1 - Triangle wire] PASS edges?"
              f" {'PASS' if tri.edges().size()==3 else 'MISMATCH: not 3 edges'}")
    
        # --- Step 2: Extrude the triangle to create the solid ---
        result = tri.extrude(thickness)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_area = 0.5 * base * height
        expected_vol = expected_area * thickness
        print("[Step 2 - Extrude] BoundingBox (solid): "
              f"xlen={bb.xlen:.2f} (exp~{base:.2f}), "
              f"ylen={bb.ylen:.2f} (exp~{height:.2f}), "
              f"zlen={bb.zlen:.2f} (exp~{thickness:.2f})")
        print(f"[Step 2 - Extrude] Volume: {vol:.2f} (expected ~{expected_vol:.2f})")
        print(f"[Step 2 - Extrude] Faces total: {result.faces().size()} (expected: 5 for triangular prism)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 5)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        dim_pass = (abs(bb.xlen - base) < 1e-2 and abs(bb.ylen - height) < 1e-2 and abs(bb.zlen - thickness) < 1e-2)
        vol_pass = abs(vol - expected_vol) / expected_vol < 0.01
        faces_pass = (result.faces().size() == 5 and result.faces('%Plane').size() == 5)
        print(f"[Step 2 - Extrude] PASS overall?"
              f" {'PASS' if (dim_pass and vol_pass and faces_pass) else 'MISMATCH: dims/vol/faces off'}")
    
        # --- Final object verification ---
        TOL = 1e-2
        VOL_REL_TOL = 0.01
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - base) < TOL, f"X length: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Y length: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z length: expected {thickness}, got {bb.zlen}"
    
        # Volume check (triangular prism)
        expected_area = 0.5 * base * height
        expected_vol = expected_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < VOL_REL_TOL, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # Topology checks for a simple triangular prism: 5 planar faces, 0 cylindrical faces, 1 solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 5, f"Total faces: expected 5, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 5, f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Centering/symmetry sanity: isosceles about X=0 (apex at x=0)
        # For a symmetric prism, COM x should be ~0.
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X: expected ~0 for symmetry, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670466/gpt_generated.stl')
