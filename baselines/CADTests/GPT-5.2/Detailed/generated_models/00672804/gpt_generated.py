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
        side = 1.5
        height = 0.1125
        hole_d = 0.15
        hole_r = hole_d / 2.0
    
        # --- Step 1: Base square plate 1.5 x 1.5, extruded to 0.1125 ---
        result = cq.Workplane("XY").box(side, side, height, centered=(True, True, True))
    
        # --- Step 2: Central very small through-hole, diameter 0.15 (thru all) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - side) < TOL, f"Overall X: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Centering/symmetry
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face topology: 6 planar + 1 cylindrical (through-hole wall)
        plane_faces = result.faces("%Plane").size()
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        assert plane_faces == 6, f"Planar faces: expected 6, got {plane_faces}"
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
        assert total_faces == 7, f"Total faces: expected 7, got {total_faces}"
    
        # Hole rim edges: two circles (top and bottom)
        circ_edges = result.edges("%Circle").size()
        assert circ_edges == 2, f"Circular edges: expected 2, got {circ_edges}"
    
        # Volume check
        expected_vol = (side * side * height) - (math.pi * hole_r * hole_r * height)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Through-hole verification via point containment (robust):
        # - On the axis, points well inside the plate thickness should be outside the solid (void).
        # - At radius just outside the hole, points at same Z should be inside the solid (material).
        z_top = bb.zmax - 0.02 * height
        z_bot = bb.zmin + 0.02 * height
        r_in = hole_r * 0.5
        r_out = hole_r * 1.5
    
        for z in (0.0, z_top, z_bot):
            assert not solid.isInside((0.0, 0.0, z), tolerance=1e-7), (
                f"Hole void at axis: expected outside at z={z}, got inside"
            )
            assert not solid.isInside((r_in, 0.0, z), tolerance=1e-7), (
                f"Hole void at r_in: expected outside at z={z}, got inside"
            )
            assert solid.isInside((r_out, 0.0, z), tolerance=1e-7), (
                f"Material at r_out: expected inside at z={z}, got outside"
            )
    
        # Material exists near corner at mid-height
        assert solid.isInside((side/2 - 0.05, side/2 - 0.05, 0.0), tolerance=1e-7), (
            "Body material: expected near-corner point to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00672804/gpt_generated.stl')
