import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given in prompt)
        base = 0.150756
        tri_h = 1.5
        extr_h = 0.188445
    
        TOL = 1e-4  # tolerance for final checks in these units
    
        # Points: isosceles, base on X axis, apex on +Y
        p1 = (-base / 2.0, 0.0)
        p2 = ( base / 2.0, 0.0)
        p3 = (0.0, tri_h)
    
        # --- Step 1: Create closed triangular profile (pending wire) on XY ---
        # Using polyline + close; keep as 2D profile ready for extrude.
        tri_profile = (
            cq.Workplane("XY")
            .polyline([p1, p2, p3])
            .close()
        )
    
        # --- Debug: Step 1 ---
        # Note: at this stage it's a wire on the stack (not a face/solid), so Volume is not meaningful.
        wire1 = tri_profile.val()
        bb1 = wire1.BoundingBox()
        expected_area = 0.5 * base * tri_h
        print("[Step 1 - Triangle wire] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"Expected approx: ({base:.6f}, {tri_h:.6f}, 0.000000)")
        print(f"[Step 1 - Triangle wire] Edges selected: {tri_profile.edges().size()} (expected: 3)")
        print(f"[Step 1 - Triangle wire] Wires selected: {tri_profile.wires().size()} (expected: 1)")
        print("[Step 1 - Triangle wire] "
              f"{'PASS' if (abs(bb1.xlen - base) < 1e-6 and abs(bb1.ylen - tri_h) < 1e-6 and tri_profile.edges().size()==3) else 'MISMATCH: profile not as intended'}")
    
        # --- Step 2: Extrude to 3D triangular prism ---
        result = tri_profile.extrude(extr_h)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        expected_vol = expected_area * extr_h
        print("[Step 2 - Extrude] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"Expected approx: ({base:.6f}, {tri_h:.6f}, {extr_h:.6f})")
        print(f"[Step 2 - Extrude] Volume: {solid2.Volume():.9f} Expected: {expected_vol:.9f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 5 for triangular prism)")
        print(f"[Step 2 - Extrude] Edges: {result.edges().size()} (expected: 9 for triangular prism)")
        print(f"[Step 2 - Extrude] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
        print("[Step 2 - Extrude] "
              f"{'PASS' if (abs(bb2.xlen - base) < 1e-6 and abs(bb2.ylen - tri_h) < 1e-6 and abs(bb2.zlen - extr_h) < 1e-6) else 'MISMATCH: overall dimensions wrong'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - base) < TOL, f"X length: expected {base}, got {bb.xlen}"
        assert abs(bb.ylen - tri_h) < TOL, f"Y length: expected {tri_h}, got {bb.ylen}"
        assert abs(bb.zlen - extr_h) < TOL, f"Z length: expected {extr_h}, got {bb.zlen}"
    
        # Basic topology for a clean triangular prism
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
        assert final.faces().size() == 5, f"Faces: expected 5, got {final.faces().size()}"
        assert final.edges().size() == 9, f"Edges: expected 9, got {final.edges().size()}"
        assert final.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
    
        # Volume (analytic prism volume)
        vol = solid.Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.01, f"Volume: expected ~{expected_vol}, got {vol}"
    
        # Symmetry about X (profile was centered on X)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670466/gpt_generated.stl')
