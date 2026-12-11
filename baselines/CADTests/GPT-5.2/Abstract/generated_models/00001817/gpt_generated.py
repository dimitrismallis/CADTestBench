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
        table_len = 120.0   # X
        table_wid = 80.0    # Y
        top_thk   = 8.0     # tabletop thickness (Z)
    
        leg_size  = 10.0    # square leg side
        leg_len   = 70.0    # leg length downward from tabletop bottom
    
        # Legs located so their outer faces align with tabletop outer faces
        inset = leg_size / 2.0
    
        # --- Step 1: Create tabletop as a rectangular prism, centered on XY ---
        top = cq.Workplane("XY").box(table_len, table_wid, top_thk, centered=True)
    
        # --- Step 2: Create four legs as square posts, starting at tabletop bottom and extruding downward ---
        x = table_len / 2.0 - inset
        y = table_wid / 2.0 - inset
        leg_points = [( x,  y), ( x, -y), (-x,  y), (-x, -y)]
    
        # Workplane positioned at the bottom of the tabletop (z = -top_thk/2)
        legs = (
            cq.Workplane("XY", origin=(0, 0, -top_thk / 2.0))
            .pushPoints(leg_points)
            .rect(leg_size, leg_size)
            .extrude(-leg_len, combine=False)
        )
    
        # Fuse into one solid table
        result = top.union(legs)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - table_len) < TOL, f"Overall X length: expected {table_len}, got {bb.xlen}"
        assert abs(bb.ylen - table_wid) < TOL, f"Overall Y length: expected {table_wid}, got {bb.ylen}"
    
        expected_z = top_thk + leg_len
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z length: expected {expected_z}, got {bb.zlen}"
    
        # Z min/max positions: tabletop spans [-top_thk/2, +top_thk/2], legs extend downward from -top_thk/2
        assert abs(bb.zmax - (top_thk / 2.0)) < TOL, f"Z max: expected {top_thk/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-(top_thk / 2.0 + leg_len))) < TOL, (
            f"Z min: expected {- (top_thk/2.0 + leg_len)}, got {bb.zmin}"
        )
    
        # Single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check: tabletop + 4 legs (shared interface is zero volume)
        expected_vol = (table_len * table_wid * top_thk) + 4.0 * (leg_size * leg_size * leg_len)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Ensure material exists down near the bottom for each leg center
        z_check = bb.zmin + 1.0  # 1mm above the very bottom
        for (px, py) in leg_points:
            assert solid.isInside((px, py, z_check), tolerance=1e-6), (
                f"Leg presence: expected solid at ({px},{py},{z_check}), but point is not inside"
            )
    
        # Ensure a point just outside each leg footprint near the bottom is empty (confirms legs are distinct posts)
        delta = leg_size / 2.0 + 1.0
        for sx in (-1, 1):
            for sy in (-1, 1):
                leg_cx = sx * (table_len / 2.0 - inset)
                leg_cy = sy * (table_wid / 2.0 - inset)
                testx = leg_cx - sx * delta
                testy = leg_cy - sy * delta
                assert not solid.isInside((testx, testy, z_check), tolerance=1e-6), (
                    f"Leg footprint: expected empty just outside leg at ({testx},{testy},{z_check}), but point is inside"
                )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00001817/gpt_generated.stl')
