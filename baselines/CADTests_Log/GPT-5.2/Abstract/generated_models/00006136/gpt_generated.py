import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        base = 40.0      # triangle leg along X
        height = 30.0    # triangle leg along Y
        thickness = 10.0 # extrusion distance along +Z
    
        TOL = 1e-2
    
        # --- Step 1: Create right-triangle profile on XY plane ---
        # Right triangle with vertices at: (0,0), (base,0), (0,height)
        wp = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(base, 0)
            .lineTo(0, height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        # We have a closed wire on the stack (not a solid yet). Bounding box/volume are not meaningful.
        wire = wp.val()
        bb1 = wire.BoundingBox()
        print(f"[Step 1 - Triangle wire] Wire BB: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} (expected x~{base:.2f}, y~{height:.2f}, z~0)")
        print(f"[Step 1 - Triangle wire] Stack size: {wp.size()} (expected: 1 wire)")
        print(f"[Step 1 - Triangle wire] Edges count: {wp.edges().size()} (expected: 3)")
        pass_step1 = (abs(bb1.xlen - base) < TOL and abs(bb1.ylen - height) < TOL and wp.edges().size() == 3)
        print(f"[Step 1 - Triangle wire] {'PASS' if pass_step1 else 'MISMATCH: wire bounds/edges unexpected'}")
    
        # --- Step 2: Extrude to create a triangular prism ---
        result = wp.extrude(thickness)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        tri_area = 0.5 * base * height
        expected_vol = tri_area * thickness
        actual_vol = solid.Volume()
        print(f"[Step 2 - Extrude] Solid BB: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected ~{base:.2f} x {height:.2f} x {thickness:.2f})")
        print(f"[Step 2 - Extrude] Volume: {actual_vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 5 for triangular prism)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 5)")
        pass_step2 = (
            abs(bb2.xlen - base) < TOL and
            abs(bb2.ylen - height) < TOL and
            abs(bb2.zlen - thickness) < TOL and
            abs(actual_vol - expected_vol) / expected_vol < 1e-3
        )
        print(f"[Step 2 - Extrude] {'PASS' if pass_step2 else 'MISMATCH: solid dims/volume unexpected'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Overall dimensions
        assert abs(bb.xlen - base) < TOL, f"X size: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - height) < TOL, f"Y size: expected {height}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Z size: expected {thickness}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check
        assert abs(vol - expected_vol) / expected_vol < 1e-3, f"Volume: expected {expected_vol}, got {vol}"
    
        # Face topology checks (triangular prism has 5 faces: 2 triangular + 3 rectangular)
        assert result.faces().size() == 5, f"Faces: expected 5, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 5, f"Planar faces: expected 5, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Sanity: contains a point clearly inside
        assert result.val().isInside((1, 1, thickness / 2), tolerance=1e-6), "Expected point (1,1,thickness/2) to be inside the solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00006136/gpt_generated.stl')
