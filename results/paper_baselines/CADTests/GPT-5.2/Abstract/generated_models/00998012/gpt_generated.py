import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_L = 80.0
        base_W = 50.0
        base_H = 12.0
    
        l_outer_x = 30.0
        l_outer_y = 30.0
        leg_thk = 10.0
        l_height = 18.0
    
        inner_x = l_outer_x - leg_thk
        inner_y = l_outer_y - leg_thk
        assert inner_x > 0 and inner_y > 0
    
        # --- Step 1: Base rectangle sketch and extrusion ---
        base = cq.Workplane("XY").rect(base_L, base_W).extrude(base_H)
    
        # --- Step 2: Create the L-shaped block as a separate solid on top (aligned to +X,+Y corner) ---
        corner_plane = cq.Workplane("XY", origin=(0, 0, base_H)).center(base_L / 2.0, base_W / 2.0)
    
        l_block = (
            corner_plane
            .moveTo(-l_outer_x / 2.0, -l_outer_y / 2.0).rect(l_outer_x, l_outer_y)
            .moveTo(-leg_thk - inner_x / 2.0, -leg_thk - inner_y / 2.0).rect(inner_x, inner_y)
            .extrude(l_height)
        )
    
        # --- Step 3: Fuse into a single solid and normalize stack ---
        result = base.union(l_block).combineSolids()
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - base_L) < TOL, f"X size: expected {base_L}, got {bb.xlen}"
        assert abs(bb.ylen - base_W) < TOL, f"Y size: expected {base_W}, got {bb.ylen}"
        expected_z = base_H + l_height
        assert abs(bb.zlen - expected_z) < TOL, f"Z size: expected {expected_z}, got {bb.zlen}"
    
        # Extents
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"Z max: expected {expected_z}, got {bb.zmax}"
        assert abs(bb.xmin + base_L / 2.0) < TOL, f"X min: expected {-base_L/2.0}, got {bb.xmin}"
        assert abs(bb.xmax - base_L / 2.0) < TOL, f"X max: expected {base_L/2.0}, got {bb.xmax}"
        assert abs(bb.ymin + base_W / 2.0) < TOL, f"Y min: expected {-base_W/2.0}, got {bb.ymin}"
        assert abs(bb.ymax - base_W / 2.0) < TOL, f"Y max: expected {base_W/2.0}, got {bb.ymax}"
    
        # Volume
        base_vol = base_L * base_W * base_H
        l_area = (l_outer_x * l_outer_y) - (inner_x * inner_y)
        expected_vol = base_vol + l_area * l_height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Ensure we ended with one fused solid on the stack
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Planar-only faces
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all planar, got {result.faces('%Plane').size()} of {result.faces().size()}"
        )
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # L feature point tests on raised region
        p_inside_leg = (base_L/2.0 - leg_thk/2.0, base_W/2.0 - 1.0, base_H + l_height/2.0)
        assert solid.isInside(p_inside_leg, tolerance=1e-6), (
            f"Inside test: expected point {p_inside_leg} inside solid"
        )
    
        p_in_cutout = (base_L/2.0 - (leg_thk + inner_x/2.0), base_W/2.0 - (leg_thk + inner_y/2.0), base_H + l_height/2.0)
        assert not solid.isInside(p_in_cutout, tolerance=1e-6), (
            f"Cutout test: expected point {p_in_cutout} outside solid"
        )
    
        # COM shift
        com = cq.Shape.centerOfMass(solid)
        assert com.x > 0 and com.y > 0, (
            f"Center of mass: expected +X,+Y shift, got ({com.x:.3f},{com.y:.3f},{com.z:.3f})"
        )
        assert 0 < com.z < (base_H + l_height), (
            f"Center of mass Z: expected within (0,{base_H + l_height}), got {com.z:.3f}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998012/gpt_generated.stl')
