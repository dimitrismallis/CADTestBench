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
        s = 0.86802          # square side length and semicircle diameter
        r = s / 2.0          # semicircle radius
        h = 0.152284         # extrusion height
    
        # --- Step 1: Create square wire centered at origin ---
        # Square spans x,y in [-s/2, +s/2]
        wp = cq.Workplane("XY").rect(s, s)
    
        # --- Step 2: Add semicircle wire attached to top edge of square ---
        # Flat edge lies on y = +s/2, from x=-r..+r, bulging to +Y
        wp = (
            wp
            .moveTo(-r, s / 2.0)
            .threePointArc((0.0, s / 2.0 + r), (r, s / 2.0))
            .lineTo(-r, s / 2.0)
            .close()
        )
    
        # --- Step 3: Combine wires into a single face and extrude ---
        result = wp.combine().extrude(h)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box expectations:
        # X extent: s
        # Y extent: from -s/2 (bottom of square) to s/2 + r (top of semicircle) => s + r
        # Z extent: h, extrude from z=0 to z=h
        assert abs(bb.xlen - s) < TOL, f"Overall X length: expected {s}, got {bb.xlen}"
        assert abs(bb.ylen - (s + r)) < TOL, f"Overall Y length: expected {s+r}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z length: expected {h}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - h) < TOL, f"Z max: expected {h}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume = (square area + semicircle area) * height
        expected_area = s * s + 0.5 * math.pi * r * r
        expected_vol = expected_area * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face counts/types for extrusion of a profile with one arc segment:
        # Faces: top, bottom (2 planar) + side faces for 3 straight segments (3 planar)
        # + side face for arc segment (1 cylindrical) => total 6 faces, planar 5, cylindrical 1
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        assert face_count == 6, f"Total faces: expected 6, got {face_count}"
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (from semicircle arc), got {cyl_faces}"
        assert plane_faces == 5, f"Planar faces: expected 5, got {plane_faces}"
    
        # Symmetry about X=0 plane
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
    
        # Containment sanity checks
        assert solid.isInside((0, 0, h / 2.0), tolerance=1e-6), "Containment: expected point (0,0,h/2) inside solid"
        assert not solid.isInside((0, s/2.0 + r + 1e-3, h/2.0), tolerance=1e-6), (
            "Containment: expected point above top of semicircle to be outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00984488/gpt_generated.stl')
