import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (inches -> mm) ---
        INCH = 25.4
    
        # Given / interpreted dimensions
        inner_d_in = 0.70248        # inner bore diameter
        outer_d_in = 0.825          # outer diameter (also flange OD)
        pipe_h_in  = 0.75           # pipe height
        flange_t_in = 0.01125       # flange thickness (thin)
    
        inner_d = inner_d_in * INCH
        outer_d = outer_d_in * INCH
        pipe_h = pipe_h_in * INCH
        flange_t = flange_t_in * INCH
    
        inner_r = inner_d / 2.0
        outer_r = outer_d / 2.0
    
        # --- Step 1: Pipe body as an annulus extruded to full height ---
        # Outer minus inner yields a hollow pipe
        body = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(pipe_h)
        )
    
        # --- Step 2: Thin flange at the base (same OD/ID, small thickness) ---
        flange = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(flange_t)
        )
    
        result = body.union(flange)
    
        # --- Final object verification ---
        TOL = 1e-2  # 0.01 mm typical modeling tolerance for assertions
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: flange doesn't change OD/ID; it only adds thickness at base,
        # but it's unioned to the same base plane, so total Z should remain pipe_h (not pipe_h+flange_t).
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X length: expected {outer_d:.5f} mm, got {bb.xlen:.5f} mm"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y length: expected {outer_d:.5f} mm, got {bb.ylen:.5f} mm"
        assert abs(bb.zlen - pipe_h) < TOL, f"Overall Z height: expected {pipe_h:.5f} mm, got {bb.zlen:.5f} mm"
    
        # Model should sit on the XY plane (base at Z=0) and be centered in X/Y
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom Z (zmin): expected 0.00000 mm, got {bb.zmin:.5f} mm"
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2.0:.5f} mm"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2.0:.5f} mm"
    
        # Volume check: union of body + flange, but flange overlaps body for thickness flange_t
        # so effective added volume is zero (same annulus already exists there).
        # Therefore volume should equal the annulus volume for height pipe_h.
        expected_vol = math.pi * (outer_r**2 - inner_r**2) * pipe_h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol:.5f} mm^3, got {actual_vol:.5f} mm^3"
        )
    
        # Topology: should be a single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: outer wall + inner bore = 2 cylinder faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (OD+ID), got {cyl_faces}"
    
        # Planar faces: top annulus, bottom annulus. Flange doesn't add new external planar faces
        # because it's coincident with the body bottom and has same OD/ID.
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 2, f"Planar faces: expected 2 (top+bottom), got {planar_faces}"
    
        # Sanity: points inside/outside
        # Inside material (between radii) at mid-height should be inside.
        mid_z = pipe_h / 2.0
        assert solid.isInside(( (inner_r + outer_r) / 2.0, 0, mid_z ), tolerance=1e-6), (
            "Containment: expected point in wall to be inside solid, but it was outside"
        )
        # Point in the bore should be outside (hollow).
        assert not solid.isInside((0, 0, mid_z), tolerance=1e-6), (
            "Containment: expected point on axis (bore) to be outside solid, but it was inside"
        )
        # Point outside OD should be outside.
        assert not solid.isInside((outer_r + 1.0, 0, mid_z), tolerance=1e-6), (
            "Containment: expected point outside OD to be outside solid, but it was inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00039012/gpt_generated.stl')
