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
        outer_d = 40.0          # mm
        inner_d = 20.0          # mm
        length_x = 60.0         # mm total length along X
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # --- Step 1: Create a ring (annulus) sketch on the YZ plane ---
        ring_profile = (
            cq.Workplane("YZ")
            .circle(outer_r)
            .circle(inner_r)
        )
    
        # --- Step 2: Extrude the ring along the x-axis to form a tube (centered) ---
        result = ring_profile.extrude(length_x / 2.0, both=True)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box should match: X length = total extrusion, Y/Z lengths = outer diameter
        assert abs(bb.xlen - length_x) < TOL, f"Overall X length: expected {length_x}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y length: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - outer_d) < TOL, f"Overall Z length: expected {outer_d}, got {bb.zlen}"
    
        # Symmetric extents about origin in X
        assert abs(bb.xmin + length_x / 2.0) < TOL, f"X min: expected {-length_x/2.0}, got {bb.xmin}"
        assert abs(bb.xmax - length_x / 2.0) < TOL, f"X max: expected { length_x/2.0}, got {bb.xmax}"
    
        # Center should be at origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected ~(0,0,0), got ({c.x:.4f},{c.y:.4f},{c.z:.4f})"
        )
    
        # Volume check: (outer cylinder - inner cylinder)
        expected_vol = math.pi * (outer_r**2 - inner_r**2) * length_x
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.005, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4%})"
        )
    
        # Topology sanity (allow face splitting by the kernel)
        cyl_faces = result.faces("%CYLINDER").size()
        plane_faces = result.faces("%PLANE").size()
        assert cyl_faces >= 2, f"Cylindrical faces: expected >=2, got {cyl_faces}"
        assert plane_faces == 2, f"Planar faces: expected 2 (end faces), got {plane_faces}"
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Verify the end faces have exactly two circular edges with expected diameters
        # (one outer circle, one inner circle) on each end.
        end1 = result.faces(">X")
        end2 = result.faces("<X")
        assert end1.size() == 1, f">X end face count: expected 1, got {end1.size()}"
        assert end2.size() == 1, f"<X end face count: expected 1, got {end2.size()}"
    
        end1_circles = end1.edges("%CIRCLE").vals()
        end2_circles = end2.edges("%CIRCLE").vals()
        assert len(end1_circles) == 2, f">X end circular edges: expected 2, got {len(end1_circles)}"
        assert len(end2_circles) == 2, f"<X end circular edges: expected 2, got {len(end2_circles)}"
    
        def circle_diams(edges):
            diams = []
            for e in edges:
                bb_e = e.BoundingBox()
                # For a circle lying in the YZ plane, xlen ~ 0, and ylen==zlen==diameter
                d = 0.5 * (bb_e.ylen + bb_e.zlen)
                diams.append(d)
            return sorted(diams)
    
        d1 = circle_diams(end1_circles)
        d2 = circle_diams(end2_circles)
        expected_sorted = sorted([inner_d, outer_d])
    
        assert abs(d1[0] - expected_sorted[0]) < TOL and abs(d1[1] - expected_sorted[1]) < TOL, (
            f">X end diameters: expected {expected_sorted}, got {d1}"
        )
        assert abs(d2[0] - expected_sorted[0]) < TOL and abs(d2[1] - expected_sorted[1]) < TOL, (
            f"<X end diameters: expected {expected_sorted}, got {d2}"
        )
    
        # Hollow/material point checks
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), (
            "Hollow check: expected origin to be in the hole (not inside solid)"
        )
        r_mid = (inner_r + outer_r) / 2.0
        assert solid.isInside((0, r_mid, 0), tolerance=1e-6), (
            f"Material check: expected point (0,{r_mid},0) to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00680715/gpt_generated.stl')
