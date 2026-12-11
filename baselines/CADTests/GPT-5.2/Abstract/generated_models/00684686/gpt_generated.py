import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 80.0
        W = 40.0
        T = 4.0
    
        hole_L = L / 2.0
        hole_W = W / 2.0
    
        bottom_margin = 5.0
        hole_center_y = (-W / 2.0) + bottom_margin + (hole_W / 2.0)  # desired global Y (negative)
    
        # --- Step 1: Base plate ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Step 2: Create the inner rectangle sketch on the top face near bottom edge ---
        # The face-derived workplane can have its in-plane Y axis flipped; rotate 180° about X
        # to align the local 2D Y with global +Y, making `.center(..., hole_center_y)` reliable.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .transformed(rotate=cq.Vector(180, 0, 0))
            .center(0.0, hole_center_y)
            .rect(hole_L, hole_W)
            # --- Step 3: Cut through to create rectangular hole ---
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y length: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Overall Z min: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - T) < TOL, f"Overall Z max: expected {T}, got {bb.zmax}"
    
        # One solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume
        expected_vol = (L * W * T) - (hole_L * hole_W * T)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Faces: 10 planar (6 outer + 4 inner walls)
        assert result.faces("%Plane").size() == 10, (
            f"Planar face count: expected 10, got {result.faces('%Plane').size()}"
        )
    
        # Containment tests at mid-thickness
        z_mid = T / 2.0
        y_outer_bottom = -W / 2.0
        y_hole_bottom = hole_center_y - hole_W / 2.0
    
        p_solid = (0.0, y_outer_bottom + bottom_margin / 2.0, z_mid)
        assert solid.isInside(p_solid, tolerance=1e-6), (
            f"Containment: expected point {p_solid} inside solid (below hole), but it was outside"
        )
    
        p_hole = (0.0, hole_center_y, z_mid)
        assert not solid.isInside(p_hole, tolerance=1e-6), (
            f"Containment: expected point {p_hole} outside solid (in hole), but it was inside"
        )
    
        assert abs((y_hole_bottom - y_outer_bottom) - bottom_margin) < TOL, (
            f"Bottom margin: expected {bottom_margin}, got {(y_hole_bottom - y_outer_bottom)}"
        )
    
        # Center of mass: X centered, Z at T/2, Y should be negative because hole is toward -Y
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.z - (T / 2.0)) < TOL, f"Center of mass Z: expected {T/2.0}, got {com.z}"
        assert com.y < 0, f"Center of mass Y: expected negative (hole toward -Y), got {com.y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00684686/gpt_generated.stl')
