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
        leg_x = 60.0      # triangle leg along +X
        leg_y = 40.0      # triangle leg along +Y
        thickness = 3.0   # marginal extrusion in +Z
    
        # --- Step 1-3: Sketch right triangle on XY and extrude slightly ---
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(leg_x, 0)      # along +X
            .lineTo(0, leg_y)      # to point on +Y (forms hypotenuse edge)
            .close()               # back to (0,0); right angle at origin
            .extrude(thickness)    # thin prism in +Z
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xmin - 0.0) < TOL and abs(bb.xmax - leg_x) < TOL, (
            f"X extents: expected [0, {leg_x}], got [{bb.xmin:.3f}, {bb.xmax:.3f}]"
        )
        assert abs(bb.ymin - 0.0) < TOL and abs(bb.ymax - leg_y) < TOL, (
            f"Y extents: expected [0, {leg_y}], got [{bb.ymin:.3f}, {bb.ymax:.3f}]"
        )
        assert abs(bb.zlen - thickness) < TOL and abs(bb.zmin - 0.0) < TOL, (
            f"Z extents: expected zlen={thickness} with zmin=0, got zlen={bb.zlen:.3f}, zmin={bb.zmin:.3f}"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face count: triangular prism should have 5 planar faces (2 triangles + 3 rectangles)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 5, f"Planar faces: expected 5, got {plane_faces}"
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Volume check: area(right triangle)*thickness
        expected_area = 0.5 * leg_x * leg_y
        expected_vol = expected_area * thickness
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Key inside/outside tests to confirm triangle footprint
        # Inside point well within triangle at mid-height
        assert solid.isInside((10, 10, thickness / 2), tolerance=1e-6), (
            "Containment: expected point (10,10,thickness/2) inside solid, but it is outside"
        )
        # Outside points:
        assert not solid.isInside((leg_x + 1, 1, thickness / 2), tolerance=1e-6), (
            "Containment: expected point beyond +X to be outside, but it is inside"
        )
        assert not solid.isInside((1, leg_y + 1, thickness / 2), tolerance=1e-6), (
            "Containment: expected point beyond +Y to be outside, but it is inside"
        )
        # A point above the hypotenuse should be outside (use y > (-leg_y/leg_x)x + leg_y)
        x_test = 10.0
        y_hyp = (-leg_y / leg_x) * x_test + leg_y
        assert not solid.isInside((x_test, y_hyp + 2.0, thickness / 2), tolerance=1e-6), (
            "Containment: expected point above hypotenuse to be outside, but it is inside"
        )
    
        # Center of mass sanity check (for a uniform right triangular prism)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - (leg_x / 3.0)) < 0.2, f"COM.x: expected ~{leg_x/3:.3f}, got {com.x:.3f}"
        assert abs(com.y - (leg_y / 3.0)) < 0.2, f"COM.y: expected ~{leg_y/3:.3f}, got {com.y:.3f}"
        assert abs(com.z - (thickness / 2.0)) < 0.2, f"COM.z: expected ~{thickness/2:.3f}, got {com.z:.3f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00675092/gpt_generated.stl')
