import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        side = 60.0
        height = 6.0
    
        wall = 1.5  # inward shell thickness (closed shell, keep top)
    
        bottom_boss_d = 14.0
        bottom_boss_h = 5.0
    
        top_boss_d = 12.0
        top_boss_h = 4.5
    
        corner_offset = 18.0
    
        # --- Step 1: Create square and slightly extrude it ---
        # Note: In this environment, extrude appears centered about the sketch plane.
        result = cq.Workplane("XY").rect(side, side).extrude(height)
    
        # --- Step 2: Hollow out the inside WITHOUT removing the top (closed shell) ---
        result = result.shell(-wall)
    
        # --- Step 3: Bottom-centered boss, extruded slightly less than the square ---
        result = (
            result
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .circle(bottom_boss_d / 2.0)
            .extrude(bottom_boss_h, combine=True)
        )
    
        # --- Step 4: Four symmetric top bosses near corners, slightly less extruded than the square ---
        pts = [
            ( corner_offset,  corner_offset),
            (-corner_offset,  corner_offset),
            (-corner_offset, -corner_offset),
            ( corner_offset, -corner_offset),
        ]
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(pts)
            .circle(top_boss_d / 2.0)
            .extrude(top_boss_h, combine=True)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall X/Y should remain the square side.
        assert abs(bb.xlen - side) < TOL, f"X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Y length: expected {side}, got {bb.ylen}"
    
        # Z extents: base is centered about Z=0 => zmin=-height/2, zmax=+height/2 initially.
        # Top bosses extend upward by top_boss_h from the top face.
        expected_zmin = -height / 2.0
        expected_zmax = height / 2.0 + top_boss_h
        expected_zlen = expected_zmax - expected_zmin
        assert abs(bb.zmin - expected_zmin) < TOL, f"Z min: expected {expected_zmin}, got {bb.zmin}"
        assert abs(bb.zmax - expected_zmax) < TOL, f"Z max: expected {expected_zmax}, got {bb.zmax}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Z length: expected {expected_zlen}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Boss cylindrical faces: 1 bottom + 4 top = 5 (bosses added after shell)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 5, f"Cylindrical faces: expected 5 (5 bosses), got {cyl_faces}"
    
        # Planar faces should be more than 2 due to inner shell faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces > 2, f"Planar faces: expected >2 due to shell, got {plane_faces}"
    
        # Symmetry in X/Y
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 0.05, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < 0.05, f"Center of mass Y: expected ~0, got {com.y}"
    
        # Volume check (approx)
        outer_vol = side * side * height
        inner_side = side - 2.0 * wall
        inner_h = height - 2.0 * wall
        assert inner_side > 0 and inner_h > 0, "Shell thickness too large for given base dimensions"
        inner_vol = inner_side * inner_side * inner_h
        base_shell_vol = outer_vol - inner_vol
    
        bottom_boss_vol = math.pi * (bottom_boss_d / 2.0) ** 2 * bottom_boss_h
        top_boss_vol_total = 4.0 * math.pi * (top_boss_d / 2.0) ** 2 * top_boss_h
        expected_vol = base_shell_vol + bottom_boss_vol + top_boss_vol_total
    
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.03, (
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
        )
    
        # Hollow sanity checks:
        # (0,0,0) should be in the void (not in solid) due to closed shell cavity.
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), (
            "Expected (0,0,0) to be hollow (not inside solid)"
        )
        # A point inside bottom boss material: halfway up from bottom face within boss radius.
        z_bottom = -height / 2.0
        assert solid.isInside((0, 0, z_bottom + bottom_boss_h * 0.5), tolerance=1e-6), (
            "Expected point within bottom boss to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00852000/gpt_generated.stl')
