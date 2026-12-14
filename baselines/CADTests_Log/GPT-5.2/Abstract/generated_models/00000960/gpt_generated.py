import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _print_state(tag: str, wp: cq.Workplane, expected_dims=None, expected_vol=None):
        shp = wp.val()
        bb = shp.BoundingBox()
        vol = shp.Volume()
        faces = wp.faces().size()
        solids = wp.solids().size()
    
        print(f"[{tag}] Solids: {solids} (expected: 1)")
        print(f"[{tag}] Faces: {faces}")
        print(f"[{tag}] BoundingBox (xlen, ylen, zlen): ({bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f})")
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok_dims = (abs(bb.xlen - ex) < 1e-3) and (abs(bb.ylen - ey) < 1e-3) and (abs(bb.zlen - ez) < 1e-3)
            print(f"[{tag}] Expected dims: ({ex:.3f}, {ey:.3f}, {ez:.3f})")
            print(f"[{tag}] {'PASS' if ok_dims else 'MISMATCH: dimensions not as expected'}")
        print(f"[{tag}] Volume: {vol:.3f}")
        if expected_vol is not None:
            ok_vol = abs(vol - expected_vol) / max(1.0, expected_vol) < 1e-3
            print(f"[{tag}] Expected volume: {expected_vol:.3f}")
            print(f"[{tag}] {'PASS' if ok_vol else 'MISMATCH: volume not as expected'}")
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L1 = 80.0   # main block length in X
        W1 = 40.0   # main block width in Y
        H1 = 20.0   # main block height in Z
    
        # Smaller rectangle dimensions
        L2 = 30.0   # extension length in X (outward from right side)
        W2 = 20.0   # extension width in Y (smaller than W1)
        H2 = 10.0   # extension height in Z (smaller than H1)
    
        # Placement: "starting halfway up" main block
        z0 = H1 / 2.0           # bottom of extension at half height
        z_center_on_face = z0 + H2 / 2.0
        y_center = 0.0          # centered in Y on the side face
    
        # --- Step 1: Main (larger) rectangle -> extruded block ---
        result = cq.Workplane("XY").rect(L1, W1).extrude(H1)
    
        # --- Debug: Step 1 ---
        expected_vol_1 = L1 * W1 * H1
        _print_state(
            "Step 1 - Main block",
            result,
            expected_dims=(L1, W1, H1),
            expected_vol=expected_vol_1
        )
    
        # --- Step 2: Smaller rectangle attached to right side, starting halfway up ---
        # Create a workplane on the right face (+X). In that plane, coordinates are (Y, Z).
        # We sketch a rectangle of size W2 (along Y) by H2 (along Z), centered at (y_center, z_center_on_face),
        # then extrude outward along +X by L2 to create the attached block.
        result = (
            result
            .faces(">X").workplane(centerOption="CenterOfMass")
            .center(y_center, z_center_on_face - H1/2.0)  # shift in (Y,Z) relative to face workplane origin at its COM (y=0,z=H1/2)
            .rect(W2, H2)
            .extrude(L2, combine=True)
        )
    
        # --- Debug: Step 2 ---
        expected_x = L1 + L2
        expected_y = W1
        expected_z = H1
        expected_vol_2 = expected_vol_1 + (L2 * W2 * H2)
        _print_state(
            "Step 2 - Added right extension",
            result,
            expected_dims=(expected_x, expected_y, expected_z),
            expected_vol=expected_vol_2
        )
        # Feature sanity checks
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Added right extension] Cylindrical faces: {cyl_faces} (expected: 0)")
        print(f"[Step 2 - Added right extension] {'PASS' if cyl_faces == 0 else 'MISMATCH: unexpected cylindrical faces'}")
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Must be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Overall dimensions: extension only increases X extent
        assert abs(bb.xlen - (L1 + L2)) < TOL, f"Overall X: expected {L1+L2}, got {bb.xlen}"
        assert abs(bb.ylen - W1) < TOL, f"Overall Y: expected {W1}, got {bb.ylen}"
        assert abs(bb.zlen - H1) < TOL, f"Overall Z: expected {H1}, got {bb.zlen}"
    
        # Bounding box location: main block is centered at origin in X/Y, extruded from Z=0..H1
        # After adding extension on +X, xmin should remain -L1/2, xmax should become +L1/2 + L2
        assert abs(bb.xmin - (-L1/2.0)) < TOL, f"xmin: expected {-L1/2.0}, got {bb.xmin}"
        assert abs(bb.xmax - (L1/2.0 + L2)) < TOL, f"xmax: expected {L1/2.0 + L2}, got {bb.xmax}"
        assert abs(bb.ymin - (-W1/2.0)) < TOL, f"ymin: expected {-W1/2.0}, got {bb.ymin}"
        assert abs(bb.ymax - (W1/2.0)) < TOL, f"ymax: expected {W1/2.0}, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - H1) < TOL, f"zmax: expected {H1}, got {bb.zmax}"
    
        # Volume check: union of two rectangular prisms with a shared face (no overlap volume)
        expected_vol = (L1 * W1 * H1) + (L2 * W2 * H2)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Ensure extension starts halfway up: probe a point inside extension near its bottom and one just below it
        # Pick a point slightly inside extension volume (x just beyond main block right face)
        probe_inside = (L1/2.0 + L2/2.0, 0.0, z0 + 0.1)
        probe_below = (L1/2.0 + L2/2.0, 0.0, z0 - 0.1)
        assert solid.isInside(probe_inside, tolerance=1e-6), f"Extension placement: expected point {probe_inside} to be inside solid"
        assert not solid.isInside(probe_below, tolerance=1e-6), f"Extension placement: expected point {probe_below} to be outside (below extension start)"
    
        # No cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00000960/gpt_generated.stl')
