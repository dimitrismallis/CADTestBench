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
        cyl_radius = 10.0
        cyl_height = 30.0
    
        flange_radius = 18.0  # larger than cylinder
        flange_height = 6.0
    
        # place the larger circle near the top (offset workplane slightly below the top)
        flange_from_top_offset = 2.0  # start the flange 2mm below the cylinder top
    
        # --- Step 1: Create base cylinder by extruding a circle on XY ---
        result = cq.Workplane("XY").circle(cyl_radius).extrude(cyl_height)
    
        # --- Step 2: Create a larger circle near the top and extrude it (union) ---
        result = (
            result
            .faces(">Z")
            .workplane(offset=-flange_from_top_offset)  # "near the top"
            .circle(flange_radius)
            .extrude(flange_height, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Expected overall dimensions:
        # X and Y driven by larger radius
        expected_x = 2 * flange_radius
        expected_y = 2 * flange_radius
        # Z: cylinder up to cyl_height, flange starts at (cyl_height - offset) and adds flange_height
        expected_z = cyl_height + flange_height - flange_from_top_offset
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Check bottom at Z=0 and top at expected_z (extrudes from XY plane upward)
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"zmax: expected {expected_z}, got {bb.zmax}"
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume expectation: union of two cylinders with overlap height = flange_from_top_offset
        # Base cylinder volume
        v_base = math.pi * cyl_radius**2 * cyl_height
        # Flange cylinder volume
        v_flange = math.pi * flange_radius**2 * flange_height
        # Overlap volume between flange and base for the overlap height (the region where both occupy space)
        # Overlap radius is the smaller radius (base cylinder)
        v_overlap = math.pi * min(cyl_radius, flange_radius)**2 * flange_from_top_offset
        expected_vol = v_base + v_flange - v_overlap
    
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Feature-specific: should have at least 2 cylindrical faces (outer curved surfaces)
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >= 2, got {cyl_faces}"
    
        # Symmetry check: centered on origin in X/Y
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL, f"Center XY: expected ~ (0,0), got ({c.x},{c.y})"
    
        # Containment sanity: point near central axis in base region should be inside
        assert solid.isInside((0, 0, cyl_height/2), tolerance=1e-6), "Containment: expected point inside base cylinder"
    
        # Point outside flange radius should be outside
        assert not solid.isInside((flange_radius + 1.0, 0, cyl_height), tolerance=1e-6), (
            "Containment: expected point outside at radius > flange_radius"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00982481/gpt_generated.stl')
