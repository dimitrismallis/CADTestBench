import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        outer_d = 0.503822
        outer_r = outer_d / 2.0
        height = 0.75
    
        inner_d = 0.426316
        inner_r = inner_d / 2.0
        cavity_depth = 0.710526  # cut from top downward, leaving bottom thickness
    
        rod_d = 0.05921
        rod_r = rod_d / 2.0
        rod_len = 0.631579
        top_margin = 0.049342
    
        bottom_thickness = height - cavity_depth
        assert bottom_thickness > 0
    
        # For a normal extrude from XY, bucket spans z=[0, height]
        z_top = height
        z_bottom = 0.0
        rod_z = z_top - top_margin
    
        # --- Step 1: Outer cylinder (bucket body) ---
        bucket = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Step 2: Inner cavity cut from the top down (doesn't go through) ---
        bucket = (
            bucket
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(inner_r)
            .cutBlind(-cavity_depth)
        )
    
        # --- Step 3: Horizontal rod (explicit axis) ---
        rod_solid = cq.Solid.makeCylinder(
            rod_r,
            rod_len,
            pnt=cq.Vector(-rod_len / 2.0, 0, rod_z),
            dir=cq.Vector(1, 0, 0),
        )
        rod = cq.Workplane("XY").newObject([rod_solid])
    
        result = bucket.union(rod)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.zlen - height) < TOL, f"Overall Z height: expected {height}, got {bb.zlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y diameter: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.xlen - rod_len) < TOL, f"Overall X length (rod span): expected {rod_len}, got {bb.xlen}"
    
        # Z bounds should be [0, height]
        assert abs(bb.zmax - z_top) < TOL, f"Top Z: expected {z_top}, got {bb.zmax}"
        assert abs(bb.zmin - z_bottom) < TOL, f"Bottom Z: expected {z_bottom}, got {bb.zmin}"
    
        # Rod should extend beyond bucket OD
        assert bb.xlen > outer_d + 1e-6, f"Rod should extend beyond bucket OD: expected xlen>{outer_d}, got {bb.xlen}"
    
        # Hollow cavity checks
        cavity_bottom_z = z_top - cavity_depth  # end of cut
        assert not solid.isInside((0, 0, cavity_bottom_z + 1e-4)), (
            f"Interior point should be hollow at z={cavity_bottom_z + 1e-4}"
        )
        assert solid.isInside((0, 0, bottom_thickness / 2.0)), (
            f"Bottom region should be solid (bottom thickness {bottom_thickness})"
        )
    
        # Rod presence checks at its axis height, outside bucket OD in X
        test_x = outer_r + 0.01
        assert solid.isInside((test_x, 0, rod_z)), f"Point on +X rod should be inside solid at x={test_x}"
        assert solid.isInside((-test_x, 0, rod_z)), f"Point on -X rod should be inside solid at x={-test_x}"
        assert not solid.isInside((outer_r + 0.01, 0, height / 2.0)), "Outside point at mid-height should be outside solid"
    
        # Top margin check
        assert abs((bb.zmax - rod_z) - top_margin) < TOL, (
            f"Rod top margin: expected {top_margin}, got {bb.zmax - rod_z}"
        )
    
        # Single solid after union
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Cylindrical faces: outer wall, inner cavity wall, rod wall at minimum
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 3, f"Expected at least 3 cylindrical faces, got {cyl_faces}"
    
        # Volume bounds: bucket < final < bucket + rod (due to overlap)
        outer_vol = math.pi * outer_r**2 * height
        inner_cut_vol = math.pi * inner_r**2 * cavity_depth
        bucket_vol = outer_vol - inner_cut_vol
        rod_vol = math.pi * rod_r**2 * rod_len
        v = solid.Volume()
        assert v > bucket_vol, f"Volume should exceed bucket volume due to added rod: bucket={bucket_vol}, got {v}"
        assert v < bucket_vol + rod_vol, (
            f"Volume should be less than bucket+rod (overlap subtracts some): bucket+rod={bucket_vol + rod_vol}, got {v}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997428/gpt_generated.stl')
