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
        # --- Parameters (mm) ---
        rect_w = 40.0           # overall width (also semicircle diameter)
        rect_h = 30.0           # rectangle height above the semicircle diameter line (y=0)
        semi_r = rect_w / 2.0   # semicircle radius
        thickness = 6.0         # extrusion thickness
    
        # Hole diameter = 1/4 of semicircle diameter
        hole_d = (2.0 * semi_r) / 4.0
    
        # --- Step 1: Sketch a filled outline: rectangle with bottom semicircle attached ---
        profile = (
            cq.Workplane("XY")
            .moveTo(-rect_w / 2.0, 0.0)
            .lineTo(-rect_w / 2.0, rect_h)
            .lineTo(rect_w / 2.0, rect_h)
            .lineTo(rect_w / 2.0, 0.0)
            # semicircle bulging downward, center at (0,0)
            .radiusArc((-rect_w / 2.0, 0.0), semi_r)
            .close()
        )
    
        # --- Step 2: Extrude the sketch ---
        result = profile.extrude(thickness)
    
        # --- Step 3: Circular cutout at semicircle center (0,0), through full height ---
        result = result.faces(">Z").workplane(centerOption="ProjectedOrigin").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - rect_w) < TOL, f"Overall X length: expected {rect_w}, got {bb.xlen}"
        assert abs(bb.ylen - (rect_h + semi_r)) < TOL, f"Overall Y length: expected {rect_h + semi_r}, got {bb.ylen}"
        assert abs(bb.zlen - thickness) < TOL, f"Overall Z length: expected {thickness}, got {bb.zlen}"
    
        # Ensure semicircle is on the bottom
        assert abs(bb.ymax - rect_h) < TOL, f"Top Y (ymax): expected {rect_h}, got {bb.ymax}"
        assert abs(bb.ymin - (-semi_r)) < TOL, f"Bottom Y (ymin): expected {-semi_r}, got {bb.ymin}"
    
        # Exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole check 1: center point should be outside solid due to through-hole
        assert not solid.isInside((0, 0, thickness * 0.5), tolerance=1e-6), \
            "Hole check: expected center point to be outside due to through-hole"
    
        # Hole check 2: top face should have a circular edge with diameter ~= hole_d
        top_circles = result.faces(">Z").edges("%Circle")
        n_top_circles = top_circles.size()
        assert n_top_circles >= 1, f"Top face circular edges: expected >=1 (hole rim), got {n_top_circles}"
    
        # At least one of those circle edges should match the hole diameter (within tolerance)
        circle_edges = top_circles.vals()
        found_match = False
        for e in circle_edges:
            ebb = e.BoundingBox()
            # For a circle in XY plane, bbox xlen and ylen should both be approx diameter
            if abs(ebb.xlen - hole_d) < 5 * TOL and abs(ebb.ylen - hole_d) < 5 * TOL:
                # also check it's centered near (0,0) in XY
                c = e.CenterOfBoundBox()
                if abs(c.x) < 5 * TOL and abs(c.y) < 5 * TOL:
                    found_match = True
                    break
        assert found_match, f"Hole rim edge: expected a top circular edge ~Ø{hole_d} centered near (0,0); none matched"
    
        # Cylindrical faces may be split; just ensure at least one exists
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >=1 for through-hole wall, got {cyl_faces}"
    
        # Volume check
        area_rect = rect_w * rect_h
        area_semi = 0.5 * math.pi * (semi_r ** 2)
        area_hole = math.pi * ((hole_d / 2.0) ** 2)
        expected_vol = (area_rect + area_semi - area_hole) * thickness
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Symmetry about YZ plane -> COM x approx 0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
    
        # Containment sanity: points away from hole should be inside
        assert solid.isInside((0, rect_h * 0.5, thickness * 0.5), tolerance=1e-6), \
            "Containment: expected point in upper rectangle region to be inside"
        assert solid.isInside((0, -semi_r * 0.5, thickness * 0.5), tolerance=1e-6), \
            "Containment: expected point in semicircle region to be inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00031303/gpt_generated.stl')
