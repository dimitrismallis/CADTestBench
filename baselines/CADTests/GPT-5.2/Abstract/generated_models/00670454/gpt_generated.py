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
        page_w = 120.0   # X length
        page_h = 80.0    # Y length
        thk    = 2.0     # Z thickness (small amount)
    
        hole_d = 6.0
        hole_r = hole_d / 2.0
    
        # hole locations (on top face workplane coordinates: X to the right, Y up)
        left_margin = 12.0
        hole_x = -page_w/2 + left_margin
        hole_y_off = page_h/2 - 15.0  # offset down from top and up from bottom
    
        # --- Step 1: Sketch rectangle and extrude to create page ---
        result = cq.Workplane("XY").rect(page_w, page_h).extrude(thk)
    
        # --- Step 2: Add two hole-punch holes near left edge, top and bottom ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(hole_x,  hole_y_off), (hole_x, -hole_y_off)])
            .hole(hole_d)  # through hole through full thickness by default
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - page_w) < TOL, f"Overall X length: expected {page_w}, got {bb.xlen}"
        assert abs(bb.ylen - page_h) < TOL, f"Overall Y length: expected {page_h}, got {bb.ylen}"
        assert abs(bb.zlen - thk) < TOL, f"Overall thickness Z: expected {thk}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole evidence: two cylindrical faces (one per through-hole)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two through-holes), got {cyl_faces}"
    
        # Top and bottom planar faces should still be single faces each (holes create inner wires but face count remains 1 each side)
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Material / void checks using isInside
        z_mid = 0.0  # centered solid: mid-plane at z=0
        # Points at hole centers should be outside (void)
        assert not solid.isInside((hole_x,  hole_y_off, z_mid), tolerance=1e-6), \
            "Void check: expected point at top hole center to be outside solid, but it is inside"
        assert not solid.isInside((hole_x, -hole_y_off, z_mid), tolerance=1e-6), \
            "Void check: expected point at bottom hole center to be outside solid, but it is inside"
    
        # Nearby points slightly to the right of each hole should be inside (material)
        probe_dx = hole_r + 2.0
        assert solid.isInside((hole_x + probe_dx,  hole_y_off, z_mid), tolerance=1e-6), \
            "Material check: expected point near top hole to be inside solid, but it is outside"
        assert solid.isInside((hole_x + probe_dx, -hole_y_off, z_mid), tolerance=1e-6), \
            "Material check: expected point near bottom hole to be inside solid, but it is outside"
    
        # Volume check (within a small relative tolerance)
        expected_vol = page_w * page_h * thk - 2.0 * (math.pi * (hole_r ** 2) * thk)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}, rel_err={rel_err:.4f}"
    
        # Symmetry: holes are symmetric about XZ plane (Y -> -Y), so center of mass should lie on Y=0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-6, f"Center of mass Y: expected 0 due to symmetry, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670454/gpt_generated.stl')
