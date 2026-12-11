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
        outer_r = 50.0
        wall_t = 5.0
        inner_r = outer_r - wall_t
        height = 80.0
    
        bottom_t = 5.0          # thickness of the closing disk at the bottom
        tiny_hole_r = 2.0       # "tiny hollow circle" radius (hole)
    
        # Derived placements
        z_bottom = -height / 2.0
        z_top = height / 2.0
    
        # --- Step 1: Large hollow cylinder (tube) ---
        outer = cq.Workplane("XY").cylinder(height, outer_r)
        inner = cq.Workplane("XY").cylinder(height, inner_r)
        tube = outer.cut(inner)
    
        # --- Step 2: Create a circle at the bottom to close it (add bottom cap disk) ---
        cap = (
            cq.Workplane("XY", origin=(0, 0, z_bottom))
            .circle(outer_r)
            .extrude(bottom_t, combine=False)
        )
        result = tube.union(cap)
    
        # --- Step 3: Tiny hollow circle in the middle of the circle (cut a small central hole) ---
        result = (
            result
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .hole(2 * tiny_hole_r, depth=bottom_t + 1.0)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall envelope should be outer diameter x outer diameter x height
        assert abs(bb.xlen - 2 * outer_r) < TOL, f"Overall X: expected {2*outer_r}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * outer_r) < TOL, f"Overall Y: expected {2*outer_r}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - z_bottom) < TOL, f"Z min: expected {z_bottom}, got {bb.zmin}"
        assert abs(bb.zmax - z_top) < TOL, f"Z max: expected {z_top}, got {bb.zmax}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check:
        # Tube volume already includes material in the bottom bottom_t region as an annulus.
        # The cap adds ONLY the missing inner disk (0..inner_r) * bottom_t, then we subtract tiny hole through cap thickness.
        tube_vol = math.pi * height * (outer_r**2 - inner_r**2)
        added_by_cap_vol = math.pi * bottom_t * (inner_r**2)
        tiny_hole_vol = math.pi * (tiny_hole_r**2) * bottom_t
        expected_vol = tube_vol + added_by_cap_vol - tiny_hole_vol
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.3%})"
        )
    
        # Face-type sanity checks:
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 3, f"Cylindrical faces: expected >= 3 (outer+inner+tiny hole), got {cyl_faces}"
    
        # Containment checks:
        # (a) Hollow core above the cap should be empty
        p_in_core = (0.0, 0.0, z_bottom + bottom_t + 5.0)
        assert not solid.isInside(p_in_core, tolerance=1e-6), (
            f"Containment: expected core point {p_in_core} to be outside material (hollow), but it is inside"
        )
    
        # (b) Tube wall should be solid
        p_in_wall = (outer_r - wall_t / 2.0, 0.0, 0.0)
        assert solid.isInside(p_in_wall, tolerance=1e-6), (
            f"Containment: expected wall point {p_in_wall} to be inside material, but it is outside"
        )
    
        # (c) Bottom cap away from tiny hole should be solid (choose point well inside inner radius)
        p_in_cap = (inner_r * 0.5, 0.0, z_bottom + bottom_t * 0.5)
        assert solid.isInside(p_in_cap, tolerance=1e-6), (
            f"Containment: expected cap point {p_in_cap} to be inside material, but it is outside"
        )
    
        # (d) Tiny hole should be empty
        p_in_tiny_hole = (0.0, 0.0, z_bottom + bottom_t * 0.5)
        assert not solid.isInside(p_in_tiny_hole, tolerance=1e-6), (
            f"Containment: expected tiny-hole point {p_in_tiny_hole} to be outside material (hole), but it is inside"
        )
    
        # Bottom face should exist at z = z_bottom
        bottom_faces = result.faces("<Z").size()
        assert bottom_faces == 1, f"Bottom faces at <Z: expected 1, got {bottom_faces}"
        bottom_face = result.faces("<Z").val()
        bottom_center = bottom_face.CenterOfBoundBox()
        assert abs(bottom_center.z - z_bottom) < TOL, (
            f"Bottom face Z: expected ~{z_bottom}, got {bottom_center.z}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00522355/gpt_generated.stl')
