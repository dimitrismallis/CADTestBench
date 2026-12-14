import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units assumed to be mm-equivalent "units" as provided by prompt.
        OD = 0.702675
        wall = 0.049281
        width = 0.75  # cylinder axis length (extrude distance)
    
        OR = OD / 2.0
        IR = OR - wall
        assert IR > 0, "Inner radius must be positive; check OD and wall thickness."
    
        TOL = 1e-4
    
        # --- Step 1: Hollow cylinder (tube) via extrude of annulus ---
        tube = (
            cq.Workplane("XY")
            .circle(OR)
            .circle(IR)
            .extrude(width)  # along +Z from Z=0 to Z=width
        )
    
        # --- Debug: Step 1 ---
        tube_solid = tube.val()
        bb1 = tube_solid.BoundingBox()
        expected_vol_tube = math.pi * (OR**2 - IR**2) * width
        print("[Step 1 - Tube] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"expected approx ({OD:.6f}, {OD:.6f}, {width:.6f})")
        print(f"[Step 1 - Tube] Volume: {tube_solid.Volume():.9f} expected {expected_vol_tube:.9f}")
        print(f"[Step 1 - Tube] Faces total: {tube.faces().size()} (expected 4 for a simple tube)")
        print(f"[Step 1 - Tube] Cylindrical faces: {tube.faces('%Cylinder').size()} (expected 2: OD+ID)")
        pass_dims_1 = (abs(bb1.xlen - OD) < 5e-4 and abs(bb1.ylen - OD) < 5e-4 and abs(bb1.zlen - width) < 5e-4)
        pass_vol_1 = abs(tube_solid.Volume() - expected_vol_tube) / expected_vol_tube < 1e-3
        print(f"[Step 1 - Tube] {'PASS' if (pass_dims_1 and pass_vol_1) else 'MISMATCH: tube dims/volume off'}")
    
        # --- Step 2: Cut out a sector using an intersecting box ---
        # Box dimensions: diameter in "height and depth" (interpreted as X and Y spans),
        # and same width as the cylinder (Z span).
        # Place box so it removes a "segment" of the tube: shift it in +X so that it
        # intersects and removes an outer portion, leaving an open pipe-like shape.
        box_xy = OD
        box_z = width
    
        # Shift: place box center at x = +OR*0.6 so that it cuts through the tube wall and cavity,
        # removing a chunk but not deleting the entire tube.
        cut_shift_x = OR * 0.6
    
        cutter = (
            cq.Workplane("XY")
            .box(box_xy, box_xy, box_z, centered=(True, True, False))  # Z from 0..width
            .translate((cut_shift_x, 0, 0))
        )
    
        # Perform cut
        open_pipe = tube.cut(cutter)
    
        # --- Debug: Step 2 ---
        op_solid = open_pipe.val()
        bb2 = op_solid.BoundingBox()
        vol2 = op_solid.Volume()
        print("[Step 2 - Cutout] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"note: x/y likely <={OD:.6f}, z should remain {width:.6f}")
        print(f"[Step 2 - Cutout] Volume: {vol2:.9f} (should be < full tube {expected_vol_tube:.9f})")
        print(f"[Step 2 - Cutout] Faces total: {open_pipe.faces().size()} (should be > tube due to new cut faces)")
        print(f"[Step 2 - Cutout] Cylindrical faces: {open_pipe.faces('%Cylinder').size()} (should be >= 2, typically still 2)")
        print(f"[Step 2 - Cutout] Planar faces: {open_pipe.faces('%Plane').size()} (should increase vs tube)")
        pass_z_2 = abs(bb2.zlen - width) < 5e-4
        pass_vol_2 = vol2 < expected_vol_tube * 0.99
        print(f"[Step 2 - Cutout] {'PASS' if (pass_z_2 and pass_vol_2) else 'MISMATCH: cut may not have happened or width changed'}")
    
        # --- Final object verification ---
        result = open_pipe
        solid = result.val()
        bb = solid.BoundingBox()
        final_vol = solid.Volume()
    
        # Dimensional checks: Z length should remain exactly width.
        assert abs(bb.zlen - width) < 5e-4, f"Z length: expected {width}, got {bb.zlen}"
    
        # Outer diameter should not grow; x/y spans should be <= OD (allow tiny kernel tolerance).
        assert bb.xlen <= OD + 1e-3, f"X span: expected <= {OD}, got {bb.xlen}"
        assert bb.ylen <= OD + 1e-3, f"Y span: expected <= {OD}, got {bb.ylen}"
    
        # Must still be a single solid body.
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Ensure the cut actually removed material.
        assert final_vol < expected_vol_tube * 0.99, (
            f"Volume not sufficiently reduced by cut. Full tube vol {expected_vol_tube}, got {final_vol}"
        )
    
        # Ensure it still resembles a pipe: should have cylindrical faces (OD and ID remnants).
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected at least 2 (OD/ID), got {cyl_faces}"
    
        # Should have planar faces beyond the original tube's 2 planar end faces.
        # Original tube has 2 planar annular end faces; after cut, additional planar faces should exist.
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 4, f"Planar faces: expected >= 4 after cut, got {plane_faces}"
    
        # Simple sanity: center-of-mass should be shifted slightly in -X or +X depending on cut;
        # we just ensure it is not exactly centered at x=0 (within a small tolerance).
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) > 1e-5, f"Center of mass X: expected nonzero due to missing segment, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00995686/gpt_generated.stl')
