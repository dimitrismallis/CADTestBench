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
        # Base "pentagon-like" envelope
        W = 80.0   # overall width (approx, will be exact via points)
        H = 50.0   # overall height from bottom to top (exact via points)
        extrude_h = 12.0
    
        # How "close to 180" the obtuse angle is: small vertical deviation relative to horizontal span
        # Smaller kink_y -> closer to 180 degrees.
        kink_y = 0.6
    
        # X locations for the "kink" points on the two top edges
        # Left top edge is split at x = -kink_x, right top edge at x = +kink_x
        kink_x = 18.0
    
        # Define a pentagon-like outline but with 2 extra points to split the two top edges:
        #
        # Order CCW:
        #   p0 bottom-left
        #   p1 bottom-right
        #   p2 top-right corner
        #   p3 right-top kink (nearly collinear on top edge)
        #   p4 left-top kink (nearly collinear on top edge)
        #   p5 top-left corner
        #
        # This yields a "pentagon-like" silhouette with a flat-ish top composed of 4 segments:
        #   p2->p3 and p3->p4 and p4->p5
        # but specifically the "top-two edges of the pentagon" interpreted as:
        #   (top-right side) p2->p3->p4 and (top-left side) p4->p5 plus adjacent chain.
        #
        # More directly: there are exactly two intentional "kinks": at p3 and at p4, each creating
        # an obtuse angle close to 180 degrees.
        p0 = (-W/2, 0.0)
        p1 = ( W/2, 0.0)
        p2 = ( W/2 - 10.0, H)            # top-right corner slightly inset
        p3 = ( kink_x, H - kink_y)        # kink on right top edge (almost straight)
        p4 = (-kink_x, H - kink_y)        # kink on left top edge (almost straight)
        p5 = (-W/2 + 10.0, H)             # top-left corner slightly inset
    
        pts = [p0, p1, p2, p3, p4, p5]
    
        # --- Step 1: Create the 2D profile as a closed wire ---
        profile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
        )
    
        # --- Step 2: Extrude to create the 3D solid ---
        result = profile.extrude(extrude_h)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: X spans exactly from -W/2 to +W/2 because p0/p1 are at +/-W/2
        assert abs(bb.xlen - W) < TOL, f"Overall X: expected {W}, got {bb.xlen}"
        # Y should be exactly extrude_h because extrusion is along +Z; Y extent comes from profile Y only.
        # Wait: In CadQuery XY plane, the 2D profile is in X-Y and extrusion along +Z.
        # So bb.ylen should equal profile's Y extent = H - 0 = H.
        assert abs(bb.ylen - H) < TOL, f"Overall Y: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h) < TOL, f"Overall Z: expected {extrude_h}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face types: prismatic extrusion of polygon -> all planar faces, no cylinders
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Planar faces: expected all faces planar; planar={result.faces('%Plane').size()}, total={result.faces().size()}"
        )
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Expected number of faces for an extruded N-vertex polygon with no holes: N side faces + 2 caps.
        # Here the wire has 6 vertices/edges (because we split two edges into two segments each).
        expected_faces = 6 + 2
        assert result.faces().size() == expected_faces, f"Faces: expected {expected_faces}, got {result.faces().size()}"
    
        # Volume check: area(2D polygon) * height
        def polygon_area(points):
            # points: list of (x,y) in CCW or CW order, not repeated last point
            area2 = 0.0
            for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
                area2 += x1 * y2 - x2 * y1
            return abs(area2) * 0.5
    
        area = polygon_area(pts)
        expected_vol = area * extrude_h
        actual_vol = solid.Volume()
        # Should be very close (pure prism)
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-4, f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f} (rel_err={rel_err:.2e})"
    
        # Verify the two intended "almost straight" obtuse angles exist at the kink points p3 and p4.
        # Compute interior angle at a vertex from its adjacent vertices in the 2D polyline.
        def interior_angle_deg(prev_pt, pt, next_pt):
            v1 = np.array([prev_pt[0] - pt[0], prev_pt[1] - pt[1]], dtype=float)
            v2 = np.array([next_pt[0] - pt[0], next_pt[1] - pt[1]], dtype=float)
            n1 = np.linalg.norm(v1)
            n2 = np.linalg.norm(v2)
            assert n1 > 0 and n2 > 0, "Degenerate edge length encountered in angle computation"
            cosang = float(np.dot(v1, v2) / (n1 * n2))
            cosang = max(-1.0, min(1.0, cosang))
            return math.degrees(math.acos(cosang))
    
        # In our list: p3 has neighbors p2 and p4; p4 has neighbors p3 and p5.
        ang_p3 = interior_angle_deg(p2, p3, p4)
        ang_p4 = interior_angle_deg(p3, p4, p5)
    
        # Both should be obtuse and very close to 180
        assert ang_p3 > 150.0, f"Kink angle at p3: expected >150° (obtuse, near 180), got {ang_p3:.3f}°"
        assert ang_p4 > 150.0, f"Kink angle at p4: expected >150° (obtuse, near 180), got {ang_p4:.3f}°"
        assert (180.0 - ang_p3) < 10.0, f"Kink straightness at p3: expected within 10° of 180, got {ang_p3:.3f}°"
        assert (180.0 - ang_p4) < 10.0, f"Kink straightness at p4: expected within 10° of 180, got {ang_p4:.3f}°"
    
        # Symmetry sanity: shape is symmetric about X=0 in the 2D profile, thus COM.x should be ~0.
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"Center of mass X symmetry: expected ~0, got {com.x}"
        # Z COM should be at mid-height for uniform prism
        assert abs(com.z - extrude_h/2) < 1e-6, f"Center of mass Z: expected {extrude_h/2}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00039777/gpt_generated.stl')
