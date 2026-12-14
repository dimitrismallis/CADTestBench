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
        W = 60.0          # overall width (X)
        H = 30.0          # overall height (Y)
        T = 3.0           # thickness (Z)
        top_r = 6.0       # radius for rounding top corners only
        hole_d = 6.0      # circular cutout diameter
        hole_offset = 6.0 # distance down from the top edge to hole center
    
        # --- Step 1: 2D tag outline (rectangle with only the two top corners filleted) ---
        sk = (
            cq.Sketch()
            .rect(W, H)
            .vertices(">Y")      # top-left & top-right
            .fillet(top_r)
        )
    
        # --- Step 2: Extrude to thickness ---
        tag = cq.Workplane("XY").placeSketch(sk).extrude(T)
    
        # --- Step 3: Centered circular cutout slightly below the top edge (through-hole) ---
        hole_center_y = H / 2.0 - hole_offset
        result = (
            tag
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(0, hole_center_y)
            .hole(hole_d)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - W) < TOL, f"Overall X length: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y length: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z length: expected {T}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Expect cylindrical faces from: 2 rounded corners + 1 through-hole wall => at least 3
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 3, f"Cylindrical faces: expected >= 3 (2 corner rounds + hole), got {cyl_faces}"
    
        # Top & bottom faces: exactly two faces parallel to XY plane (|Z)
        z_parallel_faces = result.faces("|Z").size()
        assert z_parallel_faces == 2, f"Faces parallel to XY (|Z): expected 2 (top & bottom), got {z_parallel_faces}"
    
        # Hole existence & approximate position using point containment at mid-thickness
        hole_r = hole_d / 2.0
        mid_z = (bb.zmin + bb.zmax) / 2.0
        assert not solid.isInside((0.0, hole_center_y, mid_z), tolerance=1e-6), (
            "Hole check: expected hole center at mid-thickness to be void (not inside solid)"
        )
        assert solid.isInside((hole_r + 1.0, hole_center_y, mid_z), tolerance=1e-6), (
            "Hole check: expected point just outside hole radius to be inside solid"
        )
    
        # Each of the top and bottom faces should have a circular edge (hole rim)
        top_circles = result.faces(">Z").edges("%Circle").size()
        bot_circles = result.faces("<Z").edges("%Circle").size()
        assert top_circles >= 1, f"Top face circular edges: expected >=1 (hole rim), got {top_circles}"
        assert bot_circles >= 1, f"Bottom face circular edges: expected >=1 (hole rim), got {bot_circles}"
    
        # Volume check: extruded 2D area minus hole cylinder volume
        area2d = (W * H) - 2.0 * (top_r ** 2) + (math.pi / 2.0) * (top_r ** 2)
        expected_plate_vol = area2d * T
        expected_hole_vol = math.pi * (hole_r ** 2) * T
        expected_vol = expected_plate_vol - expected_hole_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Symmetry check: COM should be on X=0 plane
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670266/gpt_generated.stl')
