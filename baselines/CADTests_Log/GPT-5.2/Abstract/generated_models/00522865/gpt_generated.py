import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        L = 80.0   # base length (X)
        W = 50.0   # base width  (Y)
        T = 8.0    # base thickness (Z) "slightly extrude"
    
        # Center pocket: half size of base footprint
        pocket_L = L * 0.5
        pocket_W = W * 0.5
        pocket_depth = T * 0.5  # hollow depth
    
        # Second pad: 3/4 footprint, 1/4 extrusion of original
        pad_L = L * 0.75
        pad_W = W * 0.75
        pad_T = T * 0.25
    
        # Tiny rectangles (tabs) on top of second pad
        tab_L = 6.0
        tab_W = 3.0
        tab_T = 1.0  # "very tiny" + slight extrude
    
        # Placement: "either side of the second shape's first line of symmetry"
        # interpret first line of symmetry as Y-axis (x=0), so place left/right.
        tab_x_offset = pad_L * 0.25  # symmetric about x=0
        # "slightly below its second line of symmetry" interpret second as X-axis (y=0) => slightly negative y
        tab_y_offset = -pad_W * 0.10
    
        TOL = 1e-3
    
        # --- Step 1: Base rectangle extruded ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_vol1 = L * W * T
        print(f"[Step 1 - Base] BB (x,y,z)=({bb1.xlen:.3f},{bb1.ylen:.3f},{bb1.zlen:.3f}) expected=({L:.3f},{W:.3f},{T:.3f})")
        print(f"[Step 1 - Base] Volume={s1.Volume():.3f} expected={exp_vol1:.3f}")
        print(f"[Step 1 - Base] Faces={result.faces().size()} expected=6")
        ok1 = (abs(bb1.xlen - L) < 0.01 and abs(bb1.ylen - W) < 0.01 and abs(bb1.zlen - T) < 0.01)
        print(f"[Step 1 - Base] {'PASS' if ok1 else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Center rectangular pocket (half size), cut from top half depth ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(pocket_L, pocket_W)
            .cutBlind(-pocket_depth)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        exp_vol2 = exp_vol1 - (pocket_L * pocket_W * pocket_depth)
        print(f"[Step 2 - Pocket] BB (x,y,z)=({bb2.xlen:.3f},{bb2.ylen:.3f},{bb2.zlen:.3f}) expected unchanged=({L:.3f},{W:.3f},{T:.3f})")
        print(f"[Step 2 - Pocket] Volume={s2.Volume():.3f} expected={exp_vol2:.3f} (base - pocket)")
        print(f"[Step 2 - Pocket] Faces={result.faces().size()} (should be > 6 after pocket)")
        ok2 = (abs(bb2.xlen - L) < 0.01 and abs(bb2.ylen - W) < 0.01 and abs(bb2.zlen - T) < 0.01)
        print(f"[Step 2 - Pocket] {'PASS' if ok2 else 'MISMATCH: bbox changed unexpectedly'}")
    
        # --- Step 3: Second pad on top, centered, minimal extrusion (1/4 T), footprint 3/4 ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(pad_L, pad_W)
            .extrude(pad_T)
        )
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        # Top pad is added, so bbox z increases
        exp_z3 = T + pad_T
        exp_vol3 = exp_vol2 + (pad_L * pad_W * pad_T)
        print(f"[Step 3 - Pad] BB (x,y,z)=({bb3.xlen:.3f},{bb3.ylen:.3f},{bb3.zlen:.3f}) expected z={exp_z3:.3f}")
        print(f"[Step 3 - Pad] Volume={s3.Volume():.3f} expected={exp_vol3:.3f} (prev + pad)")
        print(f"[Step 3 - Pad] Faces={result.faces().size()} (should increase)")
        ok3 = (abs(bb3.xlen - L) < 0.01 and abs(bb3.ylen - W) < 0.01 and abs(bb3.zlen - exp_z3) < 0.01)
        print(f"[Step 3 - Pad] {'PASS' if ok3 else 'MISMATCH: overall bbox'}")
    
        # --- Step 4: Two tiny raised rectangles on top of pad, symmetric about x=0 and slightly -Y ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(tab_x_offset, tab_y_offset), (-tab_x_offset, tab_y_offset)])
            .rect(tab_L, tab_W)
            .extrude(tab_T)
        )
    
        # --- Debug: Step 4 ---
        s4 = result.val()
        bb4 = s4.BoundingBox()
        exp_z4 = T + pad_T + tab_T
        exp_vol4 = exp_vol3 + 2 * (tab_L * tab_W * tab_T)
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 4 - Tabs] BB (x,y,z)=({bb4.xlen:.3f},{bb4.ylen:.3f},{bb4.zlen:.3f}) expected z={exp_z4:.3f}")
        print(f"[Step 4 - Tabs] Volume={s4.Volume():.3f} expected={exp_vol4:.3f} (prev + 2 tabs)")
        print(f"[Step 4 - Tabs] Cylindrical faces={cyl_faces} expected=0")
        print(f"[Step 4 - Tabs] Faces={result.faces().size()}")
        ok4 = (abs(bb4.zlen - exp_z4) < 0.01 and cyl_faces == 0)
        print(f"[Step 4 - Tabs] {'PASS' if ok4 else 'MISMATCH: tabs bbox or unexpected cylinders'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < 0.01, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 0.01, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (T + pad_T + tab_T)) < 0.01, f"Overall Z length: expected {T + pad_T + tab_T}, got {bb.zlen}"
    
        # Must be a single solid
        assert final.solids().size() == 1, f"Solids: expected 1, got {final.solids().size()}"
    
        # Volume check (base - pocket + pad + 2 tabs)
        expected_vol = (L * W * T) - (pocket_L * pocket_W * pocket_depth) + (pad_L * pad_W * pad_T) + 2 * (tab_L * tab_W * tab_T)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # No cylindrical faces expected (only rectangular features)
        assert final.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {final.faces('%Cylinder').size()}"
    
        # Symmetry/placement sanity: center of mass should be on x=0 due to left/right symmetry of tabs and all centered features
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.05, f"Center of mass X: expected near 0, got {com.x}"
    
        # Pocket existence check: line through center should intersect more than 2 faces along -Z (due to pocket step)
        # (At x=0,y=0, along Z there should be top surfaces + pocket bottom + base bottom)
        faces_hit = solid.facesIntersectedByLine((0, 0, bb.zmax - 0.001), (0, 0, -1))
        assert len(faces_hit) >= 3, f"Pocket check: expected >=3 intersected faces along centerline, got {len(faces_hit)}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00522865/gpt_generated.stl')
