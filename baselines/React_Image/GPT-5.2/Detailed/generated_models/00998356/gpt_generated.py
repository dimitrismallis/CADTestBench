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
        base = 1.19143
        tri_h = 0.85714
        thickness = 0.085714
    
        # Bottom corner rounding: outer diameter given
        outer_d = 0.214604
        bottom_fillet_r = outer_d / 2.0  # 0.107302
    
        # Top truncation (small flat below the tip)
        top_flat_y = tri_h - 0.08
        top_flat_y = max(0.0, min(tri_h - 1e-3, top_flat_y))
    
        # Corner holes
        hole_d = 0.094286
        corner_margin = 0.12
    
        # Refinement cuts
        top_notch_w = 0.20
        top_notch_h = 0.06
        base_center_hole_d = 0.12
    
        # Triangle vertices (isosceles, centered)
        left = (-base / 2.0, 0.0)
        right = (base / 2.0, 0.0)
        top = (0.0, tri_h)
    
        # --- Build 2D face using Sketch API (2D fillet supported) ---
        sk = cq.Sketch().polygon([left, right, top])
    
        # Fillet only bottom vertices (y ~ 0)
        sk = (
            sk.vertices()
            .filter(lambda v: abs(v.Y) < 1e-6)
            .fillet(bottom_fillet_r)
            .reset()
        )
    
        # Truncate top by subtracting a large rectangle above top_flat_y
        cut_w = base * 3.0
        cut_h = tri_h * 3.0
        sk = sk.rect(cut_w, cut_h, mode="s").moved(0, top_flat_y + cut_h / 2.0)
    
        # Convert sketch to a face (no pending-wire issues)
        face = sk.assemble().val()
    
        # --- Extrude ---
        solid = cq.Workplane("XY").add(face).extrude(thickness)
    
        # --- Holes near corners (through) ---
        holes_pts = [
            (left[0] + corner_margin, left[1] + corner_margin),
            (right[0] - corner_margin, right[1] + corner_margin),
            (0.0, tri_h - corner_margin),
        ]
        solid = solid.faces(">Z").workplane().pushPoints(holes_pts).hole(hole_d)
    
        # --- Top notch cut (through) ---
        # Use top face workplane and shift in Y to near the top flat;
        # bounding-box centerOption is stable.
        bb = solid.val().BoundingBox()
        y_center = (bb.ymin + bb.ymax) / 2.0
        y_shift = top_flat_y - y_center
    
        solid = (
            solid.faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(0, y_shift)
            .rect(top_notch_w, top_notch_h)
            .cutThruAll()
        )
    
        # --- Base-center cylindrical hole (through) ---
        # Place slightly above base (y=0) in original sketch coordinates.
        solid = (
            solid.faces(">Z")
            .workplane()
            .center(0, 0.12 - y_center)  # convert absolute-y to workplane relative using bbox center
            .hole(base_center_hole_d)
        )
    
        # --- Rotate and translate (simple alignment) ---
        solid = solid.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 0, thickness / 2.0))
    
        return solid
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998356/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00998356/gpt_generated.step')
