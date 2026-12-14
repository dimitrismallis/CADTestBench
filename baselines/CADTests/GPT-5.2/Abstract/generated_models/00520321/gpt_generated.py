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
        # --- Parameters (lego-like proportions) ---
        W = 20.0                 # width in Y
        L = 2.0 * W              # length in X (twice width)
        H = 12.0                 # base height in Z
    
        # Cylinders: interpret "1/4th the size of the rectangular prism" as
        # diameter = W/4 and height = H/4 (short pegs)
        cyl_d = W / 4.0
        cyl_r = cyl_d / 2.0
        cyl_h = H / 4.0
    
        # Symmetric placement about Y=0, centered in X=0, attach to bottom face.
        y_off = W / 4.0  # ensures two cylinders fit and are symmetric
    
        # --- Step 1: Base rectangular prism (centered at origin) ---
        base = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Step 2: Two short symmetric cylinders on the bottom, parallel to each other ---
        # Create cylinders as a separate workplane at bottom face (z = -H/2) and extrude downward
        cylinders = (
            cq.Workplane("XY", origin=(0, 0, -H / 2.0))
            .pushPoints([(0, -y_off), (0, y_off)])
            .circle(cyl_r)
            .extrude(-cyl_h)  # downwards from bottom face
        )
    
        # --- Step 3: Union base and cylinders ---
        result = base.union(cylinders)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: X,Y unchanged; Z increases downward by cyl_h
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + cyl_h)) < TOL, f"Overall Z height: expected {H + cyl_h}, got {bb.zlen}"
        assert abs(bb.zmax - (H / 2.0)) < TOL, f"Top Z: expected {H/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-(H / 2.0 + cyl_h))) < TOL, f"Bottom Z: expected {- (H/2.0 + cyl_h)}, got {bb.zmin}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: 2 (outer walls of each cylinder)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two pegs), got {cyl_faces}"
    
        # Planar faces: base has 6; each cylinder adds 1 bottom planar face, and does not add a top planar face
        # (top disk is merged into the bottom face of the base).
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 8, f"Planar faces: expected 8 (6 base + 2 cylinder bottoms), got {planar_faces}"
    
        # Volume check (union, no overlap except at interface plane -> zero volume overlap):
        expected_vol = (L * W * H) + 2.0 * (math.pi * cyl_r**2 * cyl_h)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Symmetry: center of mass should lie on X=0 and Y=0 due to symmetric placement and centered base
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
    
        # Containment sanity: a point inside each cylinder should be inside the solid
        assert solid.isInside((0, y_off, -H/2.0 - cyl_h/2.0), tolerance=1e-6), "Point inside +Y cylinder expected inside solid, but was outside"
        assert solid.isInside((0, -y_off, -H/2.0 - cyl_h/2.0), tolerance=1e-6), "Point inside -Y cylinder expected inside solid, but was outside"
    
        # And a point below the base but between cylinders (outside) should be outside
        assert not solid.isInside((0, 0, -H/2.0 - cyl_h/2.0), tolerance=1e-6), "Point between cylinders expected outside solid, but was inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520321/gpt_generated.stl')
