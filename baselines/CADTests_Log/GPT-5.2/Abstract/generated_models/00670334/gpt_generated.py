import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 80.0   # rectangle length in X
        W = 50.0   # rectangle width in Y
        T = 10.0   # extrusion thickness in Z
        hole_d = 20.0  # hole diameter
    
        TOL = 1e-2
    
        # --- Step 1: Sketch a rectangle on XY plane (pending wire) ---
        wp = cq.Workplane("XY").rect(L, W)
    
        # --- Debug: Step 1 ---
        print("[Step 1 - Rectangle sketch] Workplane stack size:", wp.size())
        print("[Step 1 - Rectangle sketch] Wires:", wp.wires().size(), "(expected: >=1)")
        print("[Step 1 - Rectangle sketch] Faces (should be 0 before extrude):", wp.faces().size(), "(expected: 0)")
        print("[Step 1 - Rectangle sketch] PASS" if wp.wires().size() >= 1 and wp.faces().size() == 0 else "[Step 1 - Rectangle sketch] MISMATCH")
    
        # --- Step 2: Extrude to create the rectangular solid ---
        result = wp.extrude(T)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        expected_vol2 = L * W * T
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} (expected: {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Extrude] Volume: {solid2.Volume():.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
        pass2 = (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - T) < TOL)
        print("[Step 2 - Extrude] PASS" if pass2 else "[Step 2 - Extrude] MISMATCH: dimensions wrong")
    
        # --- Step 3: Add a circular through-hole at center of top face ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        hole_r = hole_d / 2.0
        hole_vol = math.pi * hole_r**2 * T
        expected_vol3 = expected_vol2 - hole_vol
        print(f"[Step 3 - Center hole] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f} (expected unchanged: {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 3 - Center hole] Volume: {solid3.Volume():.2f} (expected: {expected_vol3:.2f})")
        print(f"[Step 3 - Center hole] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 3 - Center hole] Circular edges: {result.edges('%Circle').size()} (expected: 2 for a simple through-hole)")
        pass3 = (
            abs(bb3.xlen - L) < TOL and abs(bb3.ylen - W) < TOL and abs(bb3.zlen - T) < TOL
            and result.faces("%Cylinder").size() == 1
            and result.edges("%Circle").size() == 2
        )
        print("[Step 3 - Center hole] PASS" if pass3 else "[Step 3 - Center hole] MISMATCH")
    
        # --- Final object verification ---
        final = result
        solidf = final.val()
        bbf = solidf.BoundingBox()
    
        # Dimensional checks
        assert abs(bbf.xlen - L) < TOL, f"Overall X length: expected {L}, got {bbf.xlen}"
        assert abs(bbf.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bbf.ylen}"
        assert abs(bbf.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bbf.zlen}"
    
        # Face/edge type checks
        # A through-hole adds one cylindrical face; the number of planar faces stays 6 (top/bottom faces remain planar, just with an inner wire).
        assert final.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1 (single through-hole), got {final.faces('%Cylinder').size()}"
        )
        assert final.faces("%Plane").size() == 6, (
            f"Planar faces: expected 6 (box faces; top/bottom remain planar after hole), got {final.faces('%Plane').size()}"
        )
        assert final.edges("%Circle").size() == 2, (
            f"Circular edges: expected 2 (top+bottom hole rims), got {final.edges('%Circle').size()}"
        )
    
        # Volume check (within tolerance; CAD kernels may differ slightly)
        expected_final_vol = expected_vol2 - hole_vol
        actual_vol = solidf.Volume()
        rel_err = abs(actual_vol - expected_final_vol) / expected_final_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_final_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Symmetry / centering check: center of mass should remain at origin in XY, and at mid-thickness in Z
        com = cq.Shape.centerOfMass(solidf)
        assert abs(com.x) < TOL and abs(com.y) < TOL, f"Center of mass XY: expected near (0,0), got ({com.x}, {com.y})"
        assert abs(com.z - (T / 2.0)) < TOL, f"Center of mass Z: expected {T/2.0}, got {com.z}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670334/gpt_generated.stl')
