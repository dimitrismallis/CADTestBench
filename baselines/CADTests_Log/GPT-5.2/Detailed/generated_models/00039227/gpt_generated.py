import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        cyl_d = 1.27949
        cyl_r = cyl_d / 2.0
        cyl_h = 1.0  # not specified; choose a clean default height of 1 unit
    
        rect_len = 0.787604  # along X
        rect_wid = 0.506095  # along Y
    
        TOL = 1e-4
    
        # --- Step 1: Create cylinder (diameter 1.27949, height 1.0) ---
        result = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * cyl_r**2 * cyl_h
        print("[Step 1 - Cylinder] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"Expected: ({cyl_d:.6f}, {cyl_d:.6f}, {cyl_h:.6f})")
        print(f"[Step 1 - Cylinder] Volume: {s1.Volume():.9f} Expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Cylinder] Faces: {result.faces().size()} Expected: 3 (top, bottom, side)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} Expected: 1")
        print("[Step 1 - Cylinder] " + ("PASS" if (
            abs(bb1.xlen - cyl_d) < 1e-3 and abs(bb1.ylen - cyl_d) < 1e-3 and abs(bb1.zlen - cyl_h) < 1e-3
            and abs(s1.Volume() - expected_vol1) / expected_vol1 < 1e-6
        ) else "MISMATCH: cylinder dims/volume unexpected"))
    
        # --- Step 2: Cut centered rectangular through-slot (empty rectangle) ---
        # Rectangle is centered on axis; cut through all to make it empty.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(rect_len, rect_wid)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = expected_vol1 - (rect_len * rect_wid * cyl_h)
        print("[Step 2 - Rect cut] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"Expected unchanged: ({cyl_d:.6f}, {cyl_d:.6f}, {cyl_h:.6f})")
        print(f"[Step 2 - Rect cut] Volume: {s2.Volume():.9f} Expected: {expected_vol2:.9f} (cyl - rect prism)")
        print(f"[Step 2 - Rect cut] Total faces: {result.faces().size()} (should be > 3 after cut)")
        print(f"[Step 2 - Rect cut] Planar faces: {result.faces('%Plane').size()} (should be >= 2)")
        print(f"[Step 2 - Rect cut] Cylindrical faces: {result.faces('%Cylinder').size()} Expected: 1 (outer wall)")
        print("[Step 2 - Rect cut] " + ("PASS" if (
            abs(bb2.xlen - cyl_d) < 1e-3 and abs(bb2.ylen - cyl_d) < 1e-3 and abs(bb2.zlen - cyl_h) < 1e-3
            and abs(s2.Volume() - expected_vol2) / expected_vol2 < 5e-3
            and result.faces('%Cylinder').size() == 1
            and result.faces().size() > 3
        ) else "MISMATCH: cut did not behave as expected"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - cyl_d) < 1e-3, f"X size: expected {cyl_d}, got {bb.xlen}"
        assert abs(bb.ylen - cyl_d) < 1e-3, f"Y size: expected {cyl_d}, got {bb.ylen}"
        assert abs(bb.zlen - cyl_h) < 1e-3, f"Z size: expected {cyl_h}, got {bb.zlen}"
    
        # Volume check (cylinder minus rectangular prism through-cut)
        vol = solid.Volume()
        expected_vol = expected_vol2
        assert abs(vol - expected_vol) / expected_vol < 5e-3, (
            f"Volume: expected ~{expected_vol}, got {vol}"
        )
    
        # Face-type sanity checks
        assert result.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1 (outer surface), got {result.faces('%Cylinder').size()}"
        )
        assert result.faces().size() > 3, (
            f"Total faces: expected > 3 after rectangular through-cut, got {result.faces().size()}"
        )
        assert result.faces("%Plane").size() >= 6, (
            f"Planar faces: expected at least 6 (top/bottom + slot walls), got {result.faces('%Plane').size()}"
        )
    
        # Center-of-mass should remain near origin due to symmetry of centered cut
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected near (0,0,0), got ({com.x}, {com.y}, {com.z})"
        )
    
        # Check that a point inside the slot is NOT inside the solid (confirms cut)
        # Choose a point well within the rectangle, mid-height.
        test_pt_in_slot = (0.0, 0.0, 0.0)
        assert not solid.isInside(test_pt_in_slot, tolerance=1e-6), (
            "Slot containment: expected center point (0,0,0) to be empty due to through-cut, but it is inside solid."
        )
    
        # Check that a point on cylinder wall away from slot is inside solid
        test_pt_in_solid = (0.0, cyl_r * 0.9, 0.0)
        assert solid.isInside(test_pt_in_solid, tolerance=1e-6), (
            f"Solid containment: expected point {test_pt_in_solid} to be inside solid, but it is not."
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00039227/gpt_generated.stl')
