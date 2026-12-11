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
        # --- Parameters (units as given) ---
        h1 = 0.75
        d1 = 0.470339
    
        h2 = 0.082627
        d2 = 0.152542
    
        h3 = 0.190678
        d3 = 0.075981
    
        padding = 0.247881
    
        r1, r2, r3 = d1 / 2.0, d2 / 2.0, d3 / 2.0
    
        # Radial offset based on padding from the outer edge.
        # The provided padding is larger than the available annulus (r1 - r2),
        # which would mathematically demand an offset in +Y. Enforce "below center"
        # by clamping to a small negative offset in that inconsistent case.
        computed = (r1 - padding - r2)  # desired offset magnitude before sign
        if computed > 0:
            offset_y = -computed
        else:
            offset_y = -0.05 * r1  # "slightly below center" fallback
    
        # --- Step 1: Large cylinder (axis +Z), centered about origin ---
        result = cq.Workplane("XY").cylinder(h1, r1)
    
        # --- Step 2: Secondary cylinder protruding from the top base (>Z) without overlap ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, offset_y)
            .circle(r2)
            .extrude(h2, combine=True)
        )
    
        # --- Step 3: Third cylinder concentric with second, protruding outward from top of second ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(r3)
            .extrude(h3, combine=True)
        )
    
        # --- Step 4: Rotate assembly -90 degrees around Y-axis ---
        result = result.rotate((0, 0, 0), (0, 1, 0), -90)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_xlen = h1 + h2 + h3
        expected_ylen = d1
        expected_zlen = d1
    
        assert abs(bb.xlen - expected_xlen) < 5 * TOL, f"BB X length: expected {expected_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - expected_ylen) < 5 * TOL, f"BB Y length: expected {expected_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < 5 * TOL, f"BB Z length: expected {expected_zlen}, got {bb.zlen}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 3, f"Cylindrical faces: expected 3, got {cyl_face_count}"
    
        v_expected = (
            math.pi * (r1 ** 2) * h1
            + math.pi * (r2 ** 2) * h2
            + math.pi * (r3 ** 2) * h3
        )
        v_actual = solid.Volume()
        assert abs(v_actual - v_expected) / v_expected < 1e-3, f"Volume: expected {v_expected}, got {v_actual}"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.z) < 5e-3, f"COM Z: expected near 0 after rotation, got {com.z}"
        assert com.y < -1e-6, f"COM Y: expected negative (feature below center), got {com.y}"
    
        faces_main = solid.facesIntersectedByLine((0, 0, 0), (1, 0, 0))
        assert len(faces_main) == 2, f"Main-axis line intersection faces: expected 2, got {len(faces_main)}"
    
        z_center_cyl2 = h1 / 2.0 + h2 / 2.0
        probe_point_cyl2 = (-z_center_cyl2, offset_y, 0.0)
        faces_cyl2 = solid.facesIntersectedByLine(probe_point_cyl2, (1, 0, 0))
        assert len(faces_cyl2) == 2, f"Cyl2-axis line intersection faces: expected 2, got {len(faces_cyl2)}"
    
        z_center_cyl3 = h1 / 2.0 + h2 + h3 / 2.0
        probe_point_cyl3 = (-z_center_cyl3, offset_y, 0.0)
        faces_cyl3 = solid.facesIntersectedByLine(probe_point_cyl3, (1, 0, 0))
        assert len(faces_cyl3) == 2, f"Cyl3-axis line intersection faces: expected 2, got {len(faces_cyl3)}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670268/gpt_generated.stl')
