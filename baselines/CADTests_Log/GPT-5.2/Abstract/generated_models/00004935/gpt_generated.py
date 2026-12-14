import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        R1 = 30.0   # base radius ("big circle")
        H1 = 10.0   # base height
        R2 = 24.0   # top radius ("slightly smaller circle")
        H2 = 6.0    # top height
    
        TOL = 1e-2
    
        # --- Step 1: Base cylinder (big circle extruded) ---
        result = cq.Workplane("XY").circle(R1).extrude(H1)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = math.pi * (R1 ** 2) * H1
        print("[Step 1 - Base cylinder] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected (~{2*R1:.2f}, ~{2*R1:.2f}, {H1:.2f})")
        print(f"[Step 1 - Base cylinder] Volume: {vol1:.2f} expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Base cylinder] Faces: {result.faces().size()} (expected: 3 for a simple cylinder)")
        print(f"[Step 1 - Base cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        pass_dim1 = (abs(bb1.xlen - 2*R1) < TOL and abs(bb1.ylen - 2*R1) < TOL and abs(bb1.zlen - H1) < TOL)
        pass_vol1 = abs(vol1 - expected_vol1) / expected_vol1 < 0.01
        print(f"[Step 1 - Base cylinder] {'PASS' if (pass_dim1 and pass_vol1) else 'MISMATCH: base cylinder geometry off'}")
    
        # --- Step 2: Top cylinder (smaller circle extruded on top) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(R2).extrude(H2)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_total_vol = math.pi * (R1 ** 2) * H1 + math.pi * (R2 ** 2) * H2
        print("[Step 2 - Add top cylinder] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected (~{2*R1:.2f}, ~{2*R1:.2f}, {H1+H2:.2f})")
        print(f"[Step 2 - Add top cylinder] Volume: {vol2:.2f} expected: {expected_total_vol:.2f}")
        print(f"[Step 2 - Add top cylinder] Faces: {result.faces().size()} (expected: 5 for stacked cylinders sharing an interface)")
        print(f"[Step 2 - Add top cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2)")
        pass_dim2 = (abs(bb2.xlen - 2*R1) < TOL and abs(bb2.ylen - 2*R1) < TOL and abs(bb2.zlen - (H1+H2)) < TOL)
        pass_vol2 = abs(vol2 - expected_total_vol) / expected_total_vol < 0.01
        print(f"[Step 2 - Add top cylinder] {'PASS' if (pass_dim2 and pass_vol2) else 'MISMATCH: stacked geometry off'}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - 2*R1) < TOL, f"Overall X length: expected {2*R1}, got {bb.xlen}"
        assert abs(bb.ylen - 2*R1) < TOL, f"Overall Y length: expected {2*R1}, got {bb.ylen}"
        assert abs(bb.zlen - (H1 + H2)) < TOL, f"Overall Z height: expected {H1+H2}, got {bb.zlen}"
    
        # Placement: should sit on Z=0 (extrude from XY plane upward)
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom Z (zmin): expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - (H1 + H2)) < TOL, f"Top Z (zmax): expected {H1+H2}, got {bb.zmax}"
    
        # Volume: sum of two cylinders (no overlap volume because second starts at top face)
        expected_total_vol = math.pi * (R1 ** 2) * H1 + math.pi * (R2 ** 2) * H2
        got_vol = final_solid.Volume()
        assert abs(got_vol - expected_total_vol) / expected_total_vol < 0.01, (
            f"Total volume: expected ~{expected_total_vol}, got {got_vol}"
        )
    
        # Topology checks
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (one per tier), got {cyl_faces}"
    
        # Sanity: at least one solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00004935/gpt_generated.stl')
