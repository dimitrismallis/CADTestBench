import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        H = 60.0          # overall letter height
        t_stem = 10.0     # stem thickness
        t = 8.0           # extrusion thickness (Z)
    
        # Bowl geometry (upper loop of the R)
        cy_outer_r = 16.0
        cy_inner_r = 9.0
        cy_center_y = 40.0  # absolute Y in a 0..H framing before centering
    
        # A top bar to flatten/square the top
        top_bar_h = 10.0
        top_bar_w = 40.0
    
        # Mid connector bar
        mid_bar_w = 26.0
        mid_bar_h = 10.0
        mid_bar_y = 10.0
    
        # Diagonal leg cut (subtract a rotated rectangle from lower-right)
        leg_cut_w = 24.0
        leg_cut_h = 28.0
        leg_cut_angle_deg = -35.0
        leg_cut_center = (22.0, -14.0)
    
        # Derived bowl center relative to stem
        bowl_center_x = t_stem / 2 + cy_outer_r - 1.0
        bowl_center_y = cy_center_y - H / 2
    
        # --- Step 1: Build 2D "R" sketch from additive parts then subtract voids ---
        stem_sk = cq.Sketch().rect(t_stem, H)
        bowl_outer_sk = cq.Sketch().circle(cy_outer_r).moved(x=bowl_center_x, y=bowl_center_y)
        top_bar_sk = cq.Sketch().rect(top_bar_w, top_bar_h).moved(
            x=top_bar_w / 2 - t_stem / 2,
            y=H / 2 - top_bar_h / 2
        )
        mid_bar_sk = cq.Sketch().rect(mid_bar_w, mid_bar_h).moved(
            x=mid_bar_w / 2 - t_stem / 2,
            y=mid_bar_y
        )
    
        bowl_inner_sk = cq.Sketch().circle(cy_inner_r).moved(x=bowl_center_x, y=bowl_center_y)
    
        leg_cut_sk = (
            cq.Sketch()
            .rect(leg_cut_w, leg_cut_h, angle=leg_cut_angle_deg)
            .moved(x=leg_cut_center[0], y=leg_cut_center[1])
        )
    
        r_sketch = (
            cq.Sketch()
            .face(stem_sk, mode="a")
            .face(bowl_outer_sk, mode="a")
            .face(top_bar_sk, mode="a")
            .face(mid_bar_sk, mode="a")
            .face(bowl_inner_sk, mode="s")
            .face(leg_cut_sk, mode="s")
        )
    
        # --- Step 2: Extrude to thickness ---
        result = cq.Workplane("XY").placeSketch(r_sketch).extrude(t)
    
        # --- Final object verification ---
        TOL = 0.05
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Thickness checks
        assert abs(bb.zlen - t) < TOL, f"Z thickness: expected {t}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected ~0.0, got {bb.zmin}"
        assert abs(bb.zmax - t) < TOL, f"Z max: expected {t}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Top/bottom faces (extrusion from a single planar face)
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
    
        # Height sanity (stem defines H)
        assert bb.ylen >= H - TOL, f"Overall Y length: expected >= {H}, got {bb.ylen}"
        assert bb.ylen <= H + 2 * cy_outer_r + TOL, (
            f"Overall Y length: expected <= {H + 2*cy_outer_r}, got {bb.ylen}"
        )
    
        # Inner bowl should produce at least one cylindrical face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Cylindrical faces: expected >= 1 (inner bowl wall), got {cyl_faces}"
    
        # Containment sanity checks
        inside_stem_pt = (-(t_stem/2 - 1.0), 0.0, t/2)
        assert solid.isInside(inside_stem_pt, tolerance=1e-6), (
            f"Containment: expected inside stem at {inside_stem_pt}, but was outside"
        )
    
        bowl_void_pt = (bowl_center_x, bowl_center_y, t/2)
        assert not solid.isInside(bowl_void_pt, tolerance=1e-6), (
            f"Containment: expected bowl center to be void at {bowl_void_pt}, but was inside"
        )
    
        leg_void_pt = (leg_cut_center[0] + 2.0, leg_cut_center[1] - 2.0, t/2)
        assert not solid.isInside(leg_void_pt, tolerance=1e-6), (
            f"Containment: expected outside due to leg cut at {leg_void_pt}, but was inside"
        )
    
        # Volume bounds vs bounding box volume (broad but catches degenerate results)
        vol = solid.Volume()
        bbox_vol = bb.xlen * bb.ylen * bb.zlen
        assert vol > 0.03 * bbox_vol, f"Volume: expected >3% of bbox ({0.03*bbox_vol:.1f}), got {vol:.1f}"
        assert vol < 0.75 * bbox_vol, f"Volume: expected <75% of bbox ({0.75*bbox_vol:.1f}), got {vol:.1f}"
    
        # COM should be left of the bounding box center in X (stem biases mass to left)
        com = cq.Shape.centerOfMass(solid)
        bb_center_x = (bb.xmin + bb.xmax) / 2.0
        assert com.x < bb_center_x + 1e-6, (
            f"Center of mass X: expected < bbox center x ({bb_center_x:.3f}), got {com.x:.3f}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520638/gpt_generated.stl')
