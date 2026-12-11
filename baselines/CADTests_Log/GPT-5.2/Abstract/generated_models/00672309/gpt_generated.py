import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        R_outer = 20.0
        H = 10.0
        R_hole = R_outer / 2.0  # ~half outer radius
    
        # Channel parameters: rectangular slot that crosses the outer wall, cut through height
        ch_width_y = 6.0      # slot width in Y
        ch_depth_in = 3.0     # how far the channel goes into the cylinder radially
        ch_out = 6.0          # extension outside the cylinder to ensure intersection
        ch_center_y = 8.0     # shift in Y so we DON'T remove the max-x point at y=0
    
        # Derived placement: rectangle in XY with x spanning [R_outer - ch_depth_in, R_outer + ch_out]
        x0 = R_outer - ch_depth_in
        rect_len_x = ch_depth_in + ch_out
        y0 = ch_center_y - ch_width_y / 2.0
    
        TOL = 1e-2
    
        # --- Step 1: Base cylinder (circle -> extrude) ---
        result = cq.Workplane("XY").circle(R_outer).extrude(H)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        exp_vol1 = math.pi * (R_outer**2) * H
        print("[Step 1 - Base cylinder] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f}) expected "
              f"({2*R_outer:.3f}, {2*R_outer:.3f}, {H:.3f})")
        print(f"[Step 1 - Base cylinder] Volume: {vol1:.3f} expected {exp_vol1:.3f}")
        print(f"[Step 1 - Base cylinder] Faces: {result.faces().size()} expected ~3")
        print(f"[Step 1 - Base cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} expected 1")
        ok1 = (abs(bb1.xlen - 2*R_outer) < TOL and abs(bb1.ylen - 2*R_outer) < TOL and abs(bb1.zlen - H) < TOL)
        print(f"[Step 1 - Base cylinder] {'PASS' if ok1 else 'MISMATCH: dimensions incorrect'}")
    
        # --- Step 2: Concentric through-hole (smaller circle -> cut through all) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(R_hole)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        exp_vol2 = exp_vol1 - (math.pi * (R_hole**2) * H)
        cyl_faces2 = result.faces("%Cylinder").size()
        print("[Step 2 - Center hole] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f}) expected unchanged "
              f"({2*R_outer:.3f}, {2*R_outer:.3f}, {H:.3f})")
        print(f"[Step 2 - Center hole] Volume: {vol2:.3f} expected {exp_vol2:.3f}")
        print(f"[Step 2 - Center hole] Cylindrical faces: {cyl_faces2} expected 2 (outer+inner)")
        ok2 = (abs(bb2.xlen - 2*R_outer) < TOL and abs(bb2.ylen - 2*R_outer) < TOL and abs(bb2.zlen - H) < TOL)
        ok2b = abs(vol2 - exp_vol2) / exp_vol2 < 0.01
        print(f"[Step 2 - Center hole] {'PASS' if (ok2 and ok2b and cyl_faces2 >= 2) else 'MISMATCH: hole cut seems wrong'}")
    
        # --- Step 3: Channel cut (rectangle crossing outer edge -> cut through all) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .moveTo(x0, y0)
            .rect(rect_len_x, ch_width_y, centered=False)
            .cutThruAll()
        )
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        vol3 = solid3.Volume()
    
        # Expected volume reduction: approx overlap area inside cylinder * H.
        # Overlap area is slightly less than ch_depth_in*ch_width_y because the cylinder boundary is curved at y≈8.
        # Use an approximate expectation and allow tolerance.
        exp_vol3_approx = exp_vol2 - (ch_depth_in * ch_width_y * H)
    
        print("[Step 3 - Channel cut] BoundingBox (xlen,ylen,zlen): "
              f"({bb3.xlen:.3f}, {bb3.ylen:.3f}, {bb3.zlen:.3f}) expected approx unchanged "
              f"({2*R_outer:.3f}, {2*R_outer:.3f}, {H:.3f})")
        print(f"[Step 3 - Channel cut] Volume: {vol3:.3f} expected ~{exp_vol3_approx:.3f} (approx)")
        print(f"[Step 3 - Channel cut] Faces: {result.faces().size()} (should increase vs prior due to channel)")
        print(f"[Step 3 - Channel cut] Cylindrical faces: {result.faces('%Cylinder').size()} (should remain 2)")
        ok3 = (abs(bb3.xlen - 2*R_outer) < 0.05 and abs(bb3.ylen - 2*R_outer) < 0.05 and abs(bb3.zlen - H) < TOL)
        ok3b = abs(vol3 - exp_vol3_approx) / exp_vol3_approx < 0.10
        print(f"[Step 3 - Channel cut] {'PASS' if (ok3 and ok3b) else 'MISMATCH: channel cut volume/dims off'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        # Overall dimensions should still match the original OD/height
        assert abs(bb.xlen - 2 * R_outer) < 0.05, f"Overall X size: expected {2*R_outer}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * R_outer) < 0.05, f"Overall Y size: expected {2*R_outer}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z size: expected {H}, got {bb.zlen}"
    
        # Centering / extents
        assert abs((bb.xmin + bb.xmax) / 2.0) < 0.05, f"X center: expected ~0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < 0.05, f"Y center: expected ~0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - H) < TOL, f"Z extents: expected (0,{H}), got ({bb.zmin},{bb.zmax})"
    
        # Cylindrical faces: outer + inner hole
        cyl_faces = final.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >=2 (outer+inner), got {cyl_faces}"
    
        # Point checks:
        assert not solid.isInside((0, 0, H/2.0), tolerance=1e-6), "Center point should be in through-hole (outside solid)"
        assert solid.isInside((-(R_outer - 1.0), 0, H/2.0), tolerance=1e-6), "Point should be inside solid (away from channel)"
    
        # A point in the channel region should be outside solid
        assert not solid.isInside((R_outer - ch_depth_in/2.0, ch_center_y, H/2.0), tolerance=1e-6), \
            "Point should be in channel cut (outside solid)"
    
        # And the original max-x point at y=0 should still exist (should be inside/on boundary region)
        # Use a slightly inset point to avoid boundary tolerance issues.
        assert solid.isInside((R_outer - 0.1, 0.0, H/2.0), tolerance=1e-6), \
            "Point near (+R_outer,0) should remain solid (channel is offset in Y)"
    
        # Volume sanity: should be less than after center-hole, but not ridiculously small
        assert vol < (exp_vol2 - 1e-3), f"Volume should decrease after channel cut; got {vol} vs before {exp_vol2}"
        assert vol > 0.5 * exp_vol2, f"Volume seems too small after channel cut; got {vol}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00672309/gpt_generated.stl')
