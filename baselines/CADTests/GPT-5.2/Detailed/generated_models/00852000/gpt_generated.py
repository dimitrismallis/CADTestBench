import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        base_xy = 0.830095
        base_h = 0.1703531
    
        pocket_xy = 0.676879
        pocket_depth = 0.105467  # cut depth from the top face downward
    
        bottom_boss_d = 0.327945
        bottom_boss_h = 0.105467
    
        top_boss_d = 0.25606
        top_boss_h = 0.094448
        top_boss_r = top_boss_d / 2.0
    
        # Place near corners but fully on top face
        max_offset = base_xy / 2.0 - top_boss_r
        corner_offset = min(0.28, max_offset - 1e-6)
    
        top_pts = [
            ( corner_offset,  corner_offset),
            (-corner_offset,  corner_offset),
            (-corner_offset, -corner_offset),
            ( corner_offset, -corner_offset),
        ]
    
        # --- Step 1: Base square prism (bottom on Z=0, centered in X/Y) ---
        result = cq.Workplane("XY").box(base_xy, base_xy, base_h, centered=(True, True, False))
    
        # --- Step 2: Hollow pocket (square cut from top, blind depth, leaving bottom intact) ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(pocket_xy, pocket_xy)
            .cutBlind(pocket_depth)
        )
    
        # --- Step 3: Bottom-centered cylindrical boss, extruded from bottom face along its normal (-Z) ---
        # Note: bottom face normal points -Z, so positive extrude creates a protrusion downward.
        result = (
            result
            .faces("<Z")
            .workplane(centerOption="CenterOfMass")
            .circle(bottom_boss_d / 2.0)
            .extrude(bottom_boss_h)
        )
    
        # --- Step 4: Four top cylindrical bosses on explicit plane at Z=base_h, union to main solid ---
        top_bosses = (
            cq.Workplane("XY", origin=(0, 0, base_h))
            .pushPoints(top_pts)
            .circle(top_boss_r)
            .extrude(top_boss_h)
        )
        result = result.union(top_bosses)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents:
        # - X/Y should remain base size (bosses kept within perimeter)
        # - Z includes: downward bottom boss + base height + upward top bosses
        expected_x = base_xy
        expected_y = base_xy
        expected_z = bottom_boss_h + base_h + top_boss_h
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
        assert abs(bb.zmin - (-bottom_boss_h)) < TOL, f"Bottom Z (zmin): expected {-bottom_boss_h}, got {bb.zmin}"
        assert abs(bb.zmax - (base_h + top_boss_h)) < TOL, f"Top Z (zmax): expected {base_h + top_boss_h}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: 1 bottom boss + 4 top bosses = 5
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 5, f"Cylindrical faces: expected 5 (1 bottom + 4 top), got {cyl_faces}"
    
        # Volume check (analytic)
        base_vol = base_xy * base_xy * base_h
        pocket_vol = pocket_xy * pocket_xy * pocket_depth
        bottom_boss_vol = math.pi * (bottom_boss_d / 2.0) ** 2 * bottom_boss_h
        top_boss_vol_total = 4.0 * math.pi * (top_boss_r ** 2) * top_boss_h
        expected_vol = base_vol - pocket_vol + bottom_boss_vol + top_boss_vol_total
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, (
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f} "
            f"(rel err {rel_err:.4%})"
        )
    
        # Pocket existence checks:
        z_void = base_h - pocket_depth / 2.0
        assert not solid.isInside((0, 0, z_void), tolerance=1e-6), (
            f"Pocket void: expected (0,0,{z_void}) outside, got inside"
        )
        z_material = base_h - pocket_depth - 0.01
        assert solid.isInside((0, 0, z_material), tolerance=1e-6), (
            f"Below pocket: expected (0,0,{z_material}) inside, got outside"
        )
    
        # Bottom boss presence: choose point below z=0 at center
        assert solid.isInside((0, 0, -bottom_boss_h / 2.0), tolerance=1e-6), (
            "Bottom boss: expected point at mid boss height below base to be inside, got outside"
        )
    
        # Top boss presence (mid-height of bosses)
        z_top_boss_mid = base_h + top_boss_h / 2.0
        for (x, y) in top_pts:
            assert solid.isInside((x, y, z_top_boss_mid), tolerance=1e-6), (
                f"Top boss: expected ({x},{y},{z_top_boss_mid}) inside, got outside"
            )
    
        # Centering in X/Y (bounding box center should be at origin)
        cx = (bb.xmin + bb.xmax) / 2.0
        cy = (bb.ymin + bb.ymax) / 2.0
        assert abs(cx) < TOL, f"X centering: expected 0, got {cx}"
        assert abs(cy) < TOL, f"Y centering: expected 0, got {cy}"
    
        # Ensure bosses are within boundary
        assert corner_offset <= max_offset + 1e-9, (
            f"Corner offset constraint: expected <= {max_offset}, got {corner_offset}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00852000/gpt_generated.stl')
