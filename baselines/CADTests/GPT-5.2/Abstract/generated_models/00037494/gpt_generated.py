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
        outer_side = 40.0        # outer square side (X and Z)
        inner_side = 30.0        # inner square side (X and Z), centered
        length_y = 80.0          # pipe length along Y
    
        assert inner_side < outer_side
    
        # --- Step 1: Outer square sketch in X-Z plane, extrude along +Y ---
        result = cq.Workplane("XZ").rect(outer_side, outer_side).extrude(length_y)
    
        # Make placement explicit: shift so bbox ymin == 0 (so Y spans [0, length_y])
        bb0 = result.val().BoundingBox()
        result = result.translate((0, -bb0.ymin, 0))
    
        # --- Step 2: Inner square sketch in X-Z plane, centered, cut-extrude along -Y through full length ---
        result = (
            result
            .faces(">Y").workplane(centerOption="CenterOfMass")
            .rect(inner_side, inner_side)
            .cutBlind(-length_y)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_side) < TOL, f"Overall X: expected {outer_side}, got {bb.xlen}"
        assert abs(bb.zlen - outer_side) < TOL, f"Overall Z: expected {outer_side}, got {bb.zlen}"
        assert abs(bb.ylen - length_y) < TOL, f"Overall Y: expected {length_y}, got {bb.ylen}"
    
        # Positioning: centered in X,Z; Y from 0..length_y
        assert abs((bb.xmin + bb.xmax) * 0.5) < TOL, f"X center: expected ~0, got {(bb.xmin + bb.xmax) * 0.5}"
        assert abs((bb.zmin + bb.zmax) * 0.5) < TOL, f"Z center: expected ~0, got {(bb.zmin + bb.zmax) * 0.5}"
        assert abs(bb.ymin - 0.0) < TOL, f"Y min: expected 0, got {bb.ymin}"
        assert abs(bb.ymax - length_y) < TOL, f"Y max: expected {length_y}, got {bb.ymax}"
    
        # Volume check: outer prism minus inner prism
        outer_vol = outer_side * outer_side * length_y
        inner_vol = inner_side * inner_side * length_y
        expected_vol = outer_vol - inner_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Exactly 1 solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Planar faces: 4 outer sides + 4 inner sides + 2 end faces (with holes) = 10
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 10, f"Planar faces: expected 10, got {planar_faces}"
    
        # No cylindrical faces in a square pipe
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Hollow containment check at mid-length
        mid_y = length_y / 2.0
        assert not solid.isInside((0.0, mid_y, 0.0), tolerance=1e-6), (
            "Bore point containment: expected outside solid (hollow), got inside"
        )
        assert solid.isInside((outer_side * 0.49, mid_y, 0.0), tolerance=1e-6), (
            "Wall point containment: expected inside solid, got outside"
        )
    
        # Through-hole / openness check: each end face should be a planar face with TWO wires (outer loop + inner loop)
        end_faces_wp = result.faces(">Y or <Y")
        end_faces = end_faces_wp.vals()
        assert len(end_faces) == 2, f"End faces: expected 2 faces (>Y and <Y), got {len(end_faces)}"
        for i, f in enumerate(end_faces):
            n_wires = len(f.Wires())
            assert n_wires == 2, f"End face {i} wires: expected 2 (outer+inner), got {n_wires}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00037494/gpt_generated.stl')
