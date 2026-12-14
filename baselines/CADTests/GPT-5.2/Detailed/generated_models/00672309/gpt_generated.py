import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given; treated as mm in CadQuery) ---
        h = 0.6
        od = 1.498046
        orad = od / 2.0
    
        hole_d = 0.748126
        hole_r = hole_d / 2.0
    
        # Channel (rectangular attachment)
        ch_len = 0.188827            # radial thickness (outward in +X)
        ch_w = od / 2.0              # width in Y direction
        pad = 0.142454               # gap from OD to channel inner face
        ch_h = h                     # equals cylinder height
    
        # Derived placement:
        x_inner = orad - pad                 # channel inner face plane
        x_center = x_inner + ch_len / 2.0    # channel box center
    
        # --- Step 1: Main cylinder ---
        cyl = cq.Workplane("XY").cylinder(h, orad)
    
        # --- Step 2: Through hole ---
        base = cyl.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Step 3: Attach rectangular channel block ---
        channel = (
            cq.Workplane("XY")
            .center(x_center, 0)
            .box(ch_len, ch_w, ch_h, centered=True)
        )
        result = base.union(channel)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        exp_xmax = max(orad, x_inner + ch_len)
        exp_xmin = -orad
        exp_ylen = od
        exp_zlen = h
    
        assert abs(bb.xmax - exp_xmax) < TOL, f"BB xmax: expected {exp_xmax}, got {bb.xmax}"
        assert abs(bb.xmin - exp_xmin) < TOL, f"BB xmin: expected {exp_xmin}, got {bb.xmin}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"BB ylen: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"BB zlen: expected {exp_zlen}, got {bb.zlen}"
        assert abs(bb.zmin + h / 2.0) < TOL and abs(bb.zmax - h / 2.0) < TOL, (
            f"BB z extents: expected zmin={-h/2.0}, zmax={h/2.0}, got zmin={bb.zmin}, zmax={bb.zmax}"
        )
    
        # Robust volume expectation with overlap correction:
        base_solid = base.val()
        channel_solid = channel.val()
        base_vol = base_solid.Volume()
        channel_vol = channel_solid.Volume()
        inter = cq.Workplane(obj=base_solid).intersect(cq.Workplane(obj=channel_solid))
        inter_vol = inter.val().Volume() if inter.solids().size() > 0 else 0.0
        exp_vol = base_vol + channel_vol - inter_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 2e-4, (
            f"Volume: expected {exp_vol}, got {actual_vol} (rel err {(abs(actual_vol-exp_vol)/exp_vol):.6f})"
        )
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Hole checks:
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), (
            "Hole check: expected center point to be in the hole (not inside solid)"
        )
        mid_r = (hole_r + orad) / 2.0
        assert solid.isInside((mid_r, 0, 0), tolerance=1e-6), (
            f"Material ring check: expected point at r={mid_r} to be inside solid"
        )
    
        # Padding gap check: point outside cylinder and outside channel
        x_gap = orad - pad / 2.0
        y_outside = 0.99 * orad
        assert (x_gap * x_gap + y_outside * y_outside) > (orad * orad), (
            "Test point construction failed: expected point to be outside cylinder radius"
        )
        assert not solid.isInside((x_gap, y_outside, 0), tolerance=1e-6), (
            f"Padding gap check: expected point ({x_gap},{y_outside},0) to be outside solid"
        )
    
        # Channel material check: pick a point beyond the cylinder OD but within channel X span
        x_in_channel = orad + ch_len / 2.0
        y_in_channel = 0.0
        assert x_in_channel > orad, "Channel test point construction failed: expected x_in_channel > orad"
        assert solid.isInside((x_in_channel, y_in_channel, 0), tolerance=1e-6), (
            f"Channel material check: expected point ({x_in_channel},{y_in_channel},0) to be inside solid"
        )
    
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 2, f"Cylindrical faces: expected >= 2 (OD + hole), got {cyl_face_count}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00672309/gpt_generated.stl')
