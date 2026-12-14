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
        outer_radius = 10.0
        height = 20.0
        hole_radius = 0.5  # "very small" relative to outer radius
    
        # --- Step 1: Outer cylinder (positive extrusion) ---
        result = cq.Workplane("XY").circle(outer_radius).extrude(height)
    
        # --- Step 2: Small concentric hole (negative extrusion/cut) ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - 2 * outer_radius) < TOL, f"X size: expected {2*outer_radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_radius) < TOL, f"Y size: expected {2*outer_radius}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
    
        # Placement/centering checks
        cen_bb = solid.CenterOfBoundBox()
        assert abs(cen_bb.x) < TOL, f"Center BB X: expected 0, got {cen_bb.x}"
        assert abs(cen_bb.y) < TOL, f"Center BB Y: expected 0, got {cen_bb.y}"
        assert abs(cen_bb.z - height / 2) < TOL, f"Center BB Z: expected {height/2}, got {cen_bb.z}"
    
        # Topology/feature checks
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer wall + hole wall), got {cyl_faces}"
    
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 2, f"Planar faces: expected 2 (top + bottom), got {plane_faces}"
    
        # Volume check against analytic cylinder minus hole
        expected_vol = math.pi * (outer_radius**2 - hole_radius**2) * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Material/void checks at mid-height
        zmid = height / 2
    
        # On axis should be void due to hole
        assert not solid.isInside((0, 0, zmid), tolerance=1e-6), (
            "Hole check: expected axis point to be in void (not inside solid), got isInside=True"
        )
    
        # Slightly inside hole radius should still be void
        assert not solid.isInside((hole_radius * 0.5, 0, zmid), tolerance=1e-6), (
            "Hole check: expected point inside hole radius to be void (not inside solid), got isInside=True"
        )
    
        # Slightly outside hole radius but well within outer radius should be solid material
        r_test = hole_radius + (outer_radius - hole_radius) * 0.25
        assert solid.isInside((r_test, 0, zmid), tolerance=1e-6), (
            f"Annulus check: expected point at r={r_test} to be inside solid material, got isInside=False"
        )
    
        # Outside outer radius should be void
        assert not solid.isInside((outer_radius + 1.0, 0, zmid), tolerance=1e-6), (
            "Outside check: expected point outside outer radius to be void (not inside solid), got isInside=True"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520776/gpt_generated.stl')
