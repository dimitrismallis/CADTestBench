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
        # --- Parameters (units as provided) ---
        h = 0.75
        outer_d = 0.533654
        wall = 0.017308
        outer_r = outer_d / 2.0
        inner_r = outer_r - wall
    
        hole_d = 0.090144
        hole_r = hole_d / 2.0
        hole_depth = 0.034616
    
        # Bottom "closing circle" thickness: use wall thickness as a cap thickness
        cap_thk = wall
    
        # --- Step 1: Hollow cylinder (tube) extruded along +Z from Z=0 to Z=h ---
        tube = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(h, combine=True)
        )
    
        # --- Step 2: Bottom cap disk to close the cylinder at Z=0 ---
        capped = tube.union(
            cq.Workplane("XY")
            .circle(outer_r)
            .extrude(cap_thk, combine=True)
        )
    
        # --- Step 3: Tiny blind hole centered in the bottom cap ---
        result = (
            capped
            .faces("<Z").workplane(centerOption="CenterOfMass")
            .hole(hole_d, depth=hole_depth)
        )
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents: OD in X/Y, height h in Z
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X length: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y length: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom Z: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - h) < TOL, f"Top Z: expected {h}, got {bb.zmax}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z length: expected {h}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: outer OD, inner tube ID, blind-hole wall
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 3, f"Cylindrical faces: expected 3 (outer, inner, small hole), got {cyl_faces}"
    
        # Planar faces expected:
        # - top annular face (z=h)
        # - bottom outer face (z=0), with a circular boundary for the blind hole
        # - blind-hole bottom face (z=hole_depth)
        plane_faces = result.faces("%PLANE").size()
        assert plane_faces == 3, f"Planar faces: expected 3, got {plane_faces}"
    
        # Volume check (analytic), accounting for overlap between tube and cap:
        # Tube already contains material in annulus (outer-inner) for full height h.
        # Adding a full disk cap (radius=outer_r) of thickness cap_thk only contributes
        # the missing center core volume (radius=inner_r) over that thickness.
        tube_vol = math.pi * (outer_r**2 - inner_r**2) * h
        added_core_vol = math.pi * (inner_r**2) * cap_thk
        hole_vol = math.pi * (hole_r**2) * hole_depth
        expected_vol = tube_vol + added_core_vol - hole_vol
    
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.005, (
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f} (rel err {rel_err:.4%})"
        )
    
        # Containment sanity checks
        mid_z = h / 2.0
        r_in_wall = (outer_r + inner_r) / 2.0
        assert solid.isInside((r_in_wall, 0, mid_z), tolerance=1e-6), (
            "Containment: expected point in wall to be inside solid, but it is outside"
        )
        # Main bore above cap: should be void
        assert not solid.isInside((0, 0, cap_thk + 0.05), tolerance=1e-6), (
            "Containment: expected point in main bore to be outside solid, but it is inside"
        )
        # Blind hole volume: should be void
        assert not solid.isInside((0, 0, hole_depth * 0.5), tolerance=1e-6), (
            "Containment: expected point in blind hole void to be outside solid, but it is inside"
        )
        # Cap material away from hole: should be solid
        assert solid.isInside((outer_r * 0.5, 0, cap_thk * 0.5), tolerance=1e-6), (
            "Containment: expected point in bottom cap material to be inside solid, but it is outside"
        )
    
        # Center of bounding box should be at (0,0,h/2)
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL, (
            f"CenterOfBoundBox XY: expected (0,0), got ({cbb.x},{cbb.y})"
        )
        assert abs(cbb.z - h / 2.0) < TOL, f"CenterOfBoundBox Z: expected {h/2.0}, got {cbb.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00522355/gpt_generated.stl')
