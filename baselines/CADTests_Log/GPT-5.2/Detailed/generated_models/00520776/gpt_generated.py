import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        h = 0.381001
        od = 1.5
        orad = od / 2.0
    
        hole_d = 0.060198
        hole_r = hole_d / 2.0
    
        TOL = 1e-4  # geometric tolerance for dimension checks
    
        # --- Step 1: Outer circle + positive extrusion to form cylinder ---
        result = cq.Workplane("XY").circle(orad).extrude(h)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        expected_vol1 = math.pi * (orad ** 2) * h
        print("[Step 1 - Outer cylinder] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"Expected: ({od:.6f}, {od:.6f}, {h:.6f})")
        print(f"[Step 1 - Outer cylinder] Volume: {vol1:.9f} Expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Outer cylinder] Faces total: {result.faces().size()} Expected: 3 (top, bottom, outer cylinder)")
        print(f"[Step 1 - Outer cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} Expected: 1")
        dim_pass_1 = (abs(bb1.xlen - od) < 1e-3 and abs(bb1.ylen - od) < 1e-3 and abs(bb1.zlen - h) < 1e-3)
        vol_pass_1 = abs(vol1 - expected_vol1) / expected_vol1 < 1e-3
        face_pass_1 = (result.faces('%Cylinder').size() == 1)
        print(f"[Step 1 - Outer cylinder] {'PASS' if (dim_pass_1 and vol_pass_1 and face_pass_1) else 'MISMATCH: check dimensions/volume/faces'}")
    
        # --- Step 2: Center hole circle + negative extrusion (cut) through all ---
        # Use top face workplane; draw small circle at center; cut through all
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(hole_r).cutThruAll()
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_hole_vol = math.pi * (hole_r ** 2) * h
        expected_vol2 = expected_vol1 - expected_hole_vol
        print("[Step 2 - Through hole] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"Expected unchanged: ({od:.6f}, {od:.6f}, {h:.6f})")
        print(f"[Step 2 - Through hole] Volume: {vol2:.9f} Expected: {expected_vol2:.9f}")
        print(f"[Step 2 - Through hole] Faces total: {result.faces().size()} (should increase vs Step 1)")
        print(f"[Step 2 - Through hole] Cylindrical faces: {result.faces('%Cylinder').size()} Expected: 2 (outer wall + inner hole wall)")
        print(f"[Step 2 - Through hole] Circular edges: {result.edges('%Circle').size()} (should include top/bottom outer + hole circles)")
        dim_pass_2 = (abs(bb2.xlen - od) < 1e-3 and abs(bb2.ylen - od) < 1e-3 and abs(bb2.zlen - h) < 1e-3)
        vol_pass_2 = abs(vol2 - expected_vol2) / max(expected_vol2, 1e-9) < 2e-3
        cyl_pass_2 = (result.faces('%Cylinder').size() == 2)
        print(f"[Step 2 - Through hole] {'PASS' if (dim_pass_2 and vol_pass_2 and cyl_pass_2) else 'MISMATCH: check dims/volume/cyl faces'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        expected_vol = expected_vol2
    
        # Overall dimensions
        assert abs(bb.xlen - od) < TOL, f"Overall X size: expected {od}, got {bb.xlen}"
        assert abs(bb.ylen - od) < TOL, f"Overall Y size: expected {od}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z size: expected {h}, got {bb.zlen}"
    
        # Centering / placement: cylinder should start at z=0 and end at z=h (extrude from XY plane)
        assert abs(bb.zmin - 0.0) < 5e-4, f"Z min: expected ~0, got {bb.zmin}"
        assert abs(bb.zmax - h) < 5e-4, f"Z max: expected {h}, got {bb.zmax}"
    
        # Volume check (accounts for through hole)
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < 5e-3, f"Volume: expected {expected_vol}, got {vol} (rel err {rel_err})"
    
        # Topology checks
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 2, (
            f"Cylindrical faces: expected 2 (outer + hole), got {result.faces('%Cylinder').size()}"
        )
    
        # Hole existence check: point on axis should be void (inside hole), but point in wall should be solid
        assert solid.isInside((0, 0, h / 2.0), tolerance=1e-6) is False, (
            "Hole check: expected axis point at mid-height to be empty (not inside solid), but it is inside"
        )
        assert solid.isInside((orad * 0.75, 0, h / 2.0), tolerance=1e-6) is True, (
            "Wall check: expected point in outer wall region to be inside solid, but it is not"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520776/gpt_generated.stl')
