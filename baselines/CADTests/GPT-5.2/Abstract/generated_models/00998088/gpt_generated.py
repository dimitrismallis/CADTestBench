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
        L = 120.0   # plate length (X)
        W = 40.0    # plate width (Y)
        T = 4.0     # plate thickness (Z)
    
        sq = 14.0   # square cutout size
        r = 2.0     # corner radius for square cutout
        inset = 1.0 # inset from outer edges to leave a rim
    
        # Cutout centers near two corners along the +Y long edge
        y_edge = +W / 2 - inset - sq / 2
        x_left = -L / 2 + inset + sq / 2
        x_right = +L / 2 - inset - sq / 2
    
        # --- Step 1: Sketch long rectangle and extrude to form plate ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Step 2: Create a 2D rounded-square sketch and cut it at two corner locations ---
        rounded_square = cq.Sketch().rect(sq, sq).vertices().fillet(r)
    
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(x_left, y_edge), (x_right, y_edge)])
            .placeSketch(rounded_square)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Volume check: plate minus 2 rounded-square prisms
        plate_vol = L * W * T
        rounded_square_area = sq * sq - 4.0 * (r * r) + math.pi * (r * r)  # square minus corners + quarter-circles
        cutout_vol = 2.0 * rounded_square_area * T
        expected_vol = plate_vol - cutout_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Top and bottom faces exist
        assert result.faces(">Z").size() == 1, f"Top faces at >Z: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces at <Z: expected 1, got {result.faces('<Z').size()}"
    
        # Cylindrical faces from rounded corners of the cutouts: 2 cutouts * 4 corners = 8
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 8, f"Cylindrical faces (rounded cutout corners): expected 8, got {cyl_faces}"
    
        # Outer vertical planar faces (4) + inner vertical planar faces (2 cutouts * 4 sides = 8) = 12
        vertical_planar_faces = result.faces("%PLANE").faces("#Z").size()
        assert vertical_planar_faces == 12, f"Vertical planar faces: expected 12, got {vertical_planar_faces}"
    
        # Confirm voids exist at the cutout centers (should be outside solid)
        z_mid = 0.0  # box/extrude are centered in Z by default => mid-plane at z=0
        for (xc, yc) in [(x_left, y_edge), (x_right, y_edge)]:
            assert not solid.isInside((xc, yc, z_mid), tolerance=1e-6), (
                f"Cutout void check at ({xc:.2f},{yc:.2f},{z_mid:.2f}): expected outside solid, but point is inside"
            )
    
        # Confirm material remains near opposite long edge
        assert solid.isInside((x_left, -W/2 + inset + 1.0, z_mid), tolerance=1e-6), (
            "Opposite edge material check: expected point inside solid, but it is outside"
        )
    
        # Symmetry: cutouts symmetric in X, so COM x should be ~0
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-3, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
        # Cutouts only on +Y side => COM y should be negative
        assert com.y < 0, f"Center of mass Y: expected < 0 due to +Y cutouts, got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00998088/gpt_generated.stl')
