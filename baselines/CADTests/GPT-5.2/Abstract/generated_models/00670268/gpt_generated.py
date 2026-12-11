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
        # --- Parameters (chosen concrete sizes, relationships enforced) ---
        D1 = 80.0   # main cylinder diameter
        H1 = 160.0  # main cylinder height (long)
    
        D2 = D1 / 4.0
        H2 = H1 / 8.0
    
        D3 = D2 / 2.0
        H3 = 2.0 * H2
    
        # "slightly below the center" -> offset in -Y, not too large
        y_off = -D1 * 0.15  # -12 mm with D1=80
    
        r1, r2, r3 = D1/2.0, D2/2.0, D3/2.0
    
        # --- Step 1: main cylinder, centered on origin along Z ---
        result = cq.Workplane("XY").cylinder(H1, r1)
    
        # --- Step 2: second cylinder on top base, offset in -Y ---
        # Place its base on the top face of the main cylinder (z = +H1/2), protruding in +Z
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, y_off)
            .cylinder(H2, r2, centered=(True, True, False))
        )
    
        # --- Step 3: third cylinder concentric with second, protruding further in +Z ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")  # this is now the top of the second cylinder (and/or third after creation)
            .cylinder(H3, r3, centered=(True, True, False))
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents:
        # X and Y extents are dominated by the main cylinder (since the boss is within radius)
        assert abs(bb.xlen - D1) < TOL, f"X length: expected {D1}, got {bb.xlen}"
        assert abs(bb.ylen - D1) < TOL, f"Y length: expected {D1}, got {bb.ylen}"
    
        expected_zlen = H1 + H2 + H3
        assert abs(bb.zlen - expected_zlen) < TOL, f"Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Z min/max should be -H1/2 and +H1/2 + H2 + H3 (since bosses protrude from the top)
        assert abs(bb.zmin - (-H1/2.0)) < TOL, f"Z min: expected {-H1/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - (H1/2.0 + H2 + H3)) < TOL, f"Z max: expected {H1/2.0 + H2 + H3}, got {bb.zmax}"
    
        # The boss center must be within the main cylinder cross-section so it doesn't increase X/Y bbox
        assert abs(y_off) + r2 <= r1 + 1e-6, (
            f"Boss placement: expected |y_off|+r2 <= r1 to stay within main cylinder; "
            f"got |{y_off}|+{r2} > {r1}"
        )
    
        # Volume should be sum of 3 cylinders (no overlaps except shared faces/edges; union doesn't double-count)
        v1 = math.pi * (r1**2) * H1
        v2 = math.pi * (r2**2) * H2
        v3 = math.pi * (r3**2) * H3
        expected_vol = v1 + v2 + v3
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: main outer + boss2 outer + boss3 outer = 3
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (outer skins), got {cyl_faces}"
    
        # Planar faces: bottom of main (1) + annular top around boss2 on main (1)
        # + annular top around boss3 on boss2 (1) + top of boss3 (1) = 4
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 4, f"Planar faces: expected 4, got {planar_faces}"
    
        # Containment checks at representative points
        # Inside main cylinder near its bottom
        assert solid.isInside((0, 0, -H1/2 + 1.0), tolerance=1e-6), "Containment: point inside main near bottom expected inside, got outside"
        # Inside second cylinder (boss) above main top
        assert solid.isInside((0, y_off, H1/2 + H2/2), tolerance=1e-6), "Containment: point inside second cylinder expected inside, got outside"
        # Inside third cylinder above second
        assert solid.isInside((0, y_off, H1/2 + H2 + H3/2), tolerance=1e-6), "Containment: point inside third cylinder expected inside, got outside"
        # Outside point well beyond main radius
        assert not solid.isInside((r1 + 5.0, 0, 0), tolerance=1e-6), "Containment: point outside main radius expected outside, got inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670268/gpt_generated.stl')
