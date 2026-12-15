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
        # --- Parameters (units as given in prompt) ---
        height = 0.75
        diameter = 0.419231
        r = diameter / 2.0
    
        c1 = (-0.09259, -0.022198)
        c2 = (0.082574, 0.01872)
    
        # --- Step 1: Sketch of two overlapping circles (same radius) ---
        profile = cq.Workplane("XY").pushPoints([c1, c2]).circle(r)
    
        # --- Step 2: Extrude the sketch to the specified height ---
        result = profile.extrude(height, combine=True)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Z extents
        assert abs(bb.zlen - height) < TOL, f"Overall Z length: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Material existence at each intended cylinder center:
        # Start below the solid and cast along +Z, expecting bottom+top intersections.
        def faces_hit_from_below(x, y):
            start = (x, y, bb.zmin - 1.0)
            axis = (0, 0, 1)
            return solid.facesIntersectedByLine(start, axis, tol=1e-6)
    
        hits1 = faces_hit_from_below(c1[0], c1[1])
        hits2 = faces_hit_from_below(c2[0], c2[1])
        assert len(hits1) == 2, f"Cylinder 1 center column: expected 2 intersected faces, got {len(hits1)}"
        assert len(hits2) == 2, f"Cylinder 2 center column: expected 2 intersected faces, got {len(hits2)}"
    
        # Points just outside each cylinder radius in a direction away from the other circle should have no intersections.
        dx = c1[0] - c2[0]
        dy = c1[1] - c2[1]
        d = math.hypot(dx, dy)
        if d < 1e-12:
            ux, uy = 1.0, 0.0
        else:
            ux, uy = dx / d, dy / d  # from c2 to c1
    
        eps = 1e-4
        p1_out = (c1[0] + (r + eps) * ux, c1[1] + (r + eps) * uy)
        p2_out = (c2[0] - (r + eps) * ux, c2[1] - (r + eps) * uy)
    
        out_hits1 = faces_hit_from_below(p1_out[0], p1_out[1])
        out_hits2 = faces_hit_from_below(p2_out[0], p2_out[1])
        assert len(out_hits1) == 0, f"Outside check near cylinder 1: expected 0 intersected faces, got {len(out_hits1)}"
        assert len(out_hits2) == 0, f"Outside check near cylinder 2: expected 0 intersected faces, got {len(out_hits2)}"
    
        # Cylindrical faces: union of two cylinders yields 1 or 2 cylindrical faces depending on overlap
        cyl_face_count = result.faces("%Cylinder").size()
        assert 1 <= cyl_face_count <= 2, f"Cylindrical faces: expected 1..2, got {cyl_face_count}"
    
        # Planar faces should exist (top/bottom, possibly split)
        plane_face_count = result.faces("%Plane").size()
        assert plane_face_count >= 2, f"Planar faces: expected >=2, got {plane_face_count}"
    
        # Volume check against analytic union volume of two equal circles extruded
        dx12 = c2[0] - c1[0]
        dy12 = c2[1] - c1[1]
        d12 = math.hypot(dx12, dy12)
    
        area_circle = math.pi * r * r
        if d12 >= 2 * r:
            overlap_area = 0.0
        else:
            overlap_area = (
                2 * r * r * math.acos(d12 / (2 * r))
                - 0.5 * d12 * math.sqrt(max(0.0, 4 * r * r - d12 * d12))
            )
    
        expected_vol = (2 * area_circle - overlap_area) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 2e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Center of mass sanity: z at mid-height
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.z - height / 2.0) < TOL, f"COM.z: expected {height/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00671938/gpt_generated.stl')
