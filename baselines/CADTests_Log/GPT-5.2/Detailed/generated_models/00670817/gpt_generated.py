import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        outer_d = 1.5
        outer_r = outer_d / 2.0
        height = 0.113636
    
        hole_d = 0.738636
        hole_r = hole_d / 2.0
    
        TOL = 1e-4  # geometric tolerance for bbox checks
    
        # --- Step 1: Base cylinder (Ø1.5) extruded to height 0.113636 ---
        result = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        expected_vol1 = math.pi * outer_r**2 * height
        print("[Step 1 - Base cylinder] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"expected ({outer_d:.6f}, {outer_d:.6f}, {height:.6f})")
        print(f"[Step 1 - Base cylinder] zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f} (expected zmin~0, zmax~{height:.6f})")
        print(f"[Step 1 - Base cylinder] Volume: {solid1.Volume():.9f} expected {expected_vol1:.9f}")
        print(f"[Step 1 - Base cylinder] Faces: {result.faces().size()} (expected 3 for a cylinder: top, bottom, side)")
        cyl_faces1 = result.faces("%Cylinder").size()
        print(f"[Step 1 - Base cylinder] Cylindrical faces: {cyl_faces1} (expected 1)")
        pass1 = (
            abs(bb1.xlen - outer_d) < 1e-3 and
            abs(bb1.ylen - outer_d) < 1e-3 and
            abs(bb1.zlen - height) < 1e-3 and
            cyl_faces1 == 1
        )
        print(f"[Step 1 - Base cylinder] {'PASS' if pass1 else 'MISMATCH: base cylinder dims/faces off'}")
    
        # --- Step 2: Center through-hole (Ø0.738636) through entire height ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        expected_vol2 = math.pi * (outer_r**2 - hole_r**2) * height
        print("[Step 2 - Through hole] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"expected ({outer_d:.6f}, {outer_d:.6f}, {height:.6f})")
        print(f"[Step 2 - Through hole] Volume: {solid2.Volume():.9f} expected {expected_vol2:.9f}")
        print(f"[Step 2 - Through hole] Faces: {result.faces().size()} (expected 4: top annulus, bottom annulus, outer cyl, inner cyl)")
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Through hole] Cylindrical faces: {cyl_faces2} (expected 2: outer + hole wall)")
        # Soft-check hole via volume reduction
        pass2 = (
            abs(bb2.xlen - outer_d) < 1e-3 and
            abs(bb2.ylen - outer_d) < 1e-3 and
            abs(bb2.zlen - height) < 1e-3 and
            cyl_faces2 == 2 and
            abs(solid2.Volume() - expected_vol2) / expected_vol2 < 0.01
        )
        print(f"[Step 2 - Through hole] {'PASS' if pass2 else 'MISMATCH: hole cut seems incorrect'}")
    
        # --- Final object verification ---
        final = result.val()
        bb = final.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_d) < 1e-3, f"Overall X length: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < 1e-3, f"Overall Y length: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < 1e-3, f"Overall Z length: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 1e-3, f"Z min: expected ~0, got {bb.zmin}"
        assert abs(bb.zmax - height) < 1e-3, f"Z max: expected ~{height}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face types: should have 2 cylindrical faces (outer wall + inner hole wall)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # Planar faces: top and bottom annular faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (top+bottom), got {plane_faces}"
    
        # Volume check (washer volume)
        expected_vol = math.pi * (outer_r**2 - hole_r**2) * height
        actual_vol = final.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # Center of mass should be on axis and midway in Z
        com = cq.Shape.centerOfMass(final)
        assert abs(com.x) < 1e-6 and abs(com.y) < 1e-6, f"Center of mass XY: expected (0,0), got ({com.x},{com.y})"
        assert abs(com.z - height/2.0) < 1e-3, f"Center of mass Z: expected {height/2.0}, got {com.z}"
    
        # Quick "hole exists" check: point at centerline should NOT be inside (it's void)
        assert not final.isInside((0, 0, height/2.0), tolerance=1e-6), "Expected center point to be inside the hole (void), but it's inside solid"
    
        # And a point within ring material should be inside
        mid_r = (hole_r + outer_r) / 2.0
        assert final.isInside((mid_r, 0, height/2.0), tolerance=1e-6), "Expected a point in ring material to be inside solid, but it is not"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670817/gpt_generated.stl')
