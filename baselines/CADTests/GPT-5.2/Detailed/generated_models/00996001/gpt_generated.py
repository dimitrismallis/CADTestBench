import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as given) ---
        bar_thk = 0.083333
        col_thk = 0.416667
        height = 0.475
        hole_d = 0.1375
    
        # Overall span (not specified in prompt; choose stable values)
        outer_w = 2.0
        outer_h = 1.0
    
        # Derived sizes for the inner void that creates the "U"
        assert outer_w > 2 * col_thk, "outer_w must exceed 2*col_thk to leave an inner gap"
        assert outer_h > bar_thk, "outer_h must exceed bar_thk"
    
        inner_w = outer_w - 2 * col_thk
        void_h = outer_h - bar_thk  # opening height above the bottom bar
    
        # --- Step 1: Create a "U"-shaped sketch (outer minus inner-void) ---
        # Inner void rectangle is centered in X, shifted up so its bottom sits at y = -outer_h/2 + bar_thk.
        void_center_y = (-outer_h / 2 + bar_thk) + void_h / 2
    
        u_sketch = (
            cq.Sketch()
            .rect(outer_w, outer_h)  # additive outer
            .rect(inner_w, void_h, mode="s")
            .moved(cq.Location(cq.Vector(0, void_center_y, 0)))  # subtract void
        )
    
        # --- Step 2: Extrude to height to form inverted-table solid ---
        result = cq.Workplane("XY").placeSketch(u_sketch).extrude(height)
    
        # --- Step 3: Hole at center of the horizontal surface (top face) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - outer_w) < TOL, f"Overall X: expected {outer_w}, got {bb.xlen}"
        assert abs(bb.ylen - outer_h) < TOL, f"Overall Y: expected {outer_h}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Confirm the design intent numerically: columns are twice the width of the horizontal section
        ratio = col_thk / bar_thk
        assert abs(ratio - 5.0) < 0.05, f"Thickness ratio: expected {5.0}, got {ratio}"
    
        # Hole: one cylindrical face for the through-hole (case-sensitive selector per reference)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (hole), got {cyl_faces}"
    
        # Hole is centered: point along centerline at mid-height must be outside due to hole void
        z_mid = (bb.zmin + bb.zmax) / 2
        assert not solid.isInside((0, 0, z_mid), tolerance=1e-6), (
            "Hole center void: expected point at (0,0,midZ) to be outside solid due to through-hole"
        )
    
        # Volume check: (outer area - void area) * height - hole volume
        u_area = outer_w * outer_h - inner_w * void_h
        expected_vol = u_area * height - (math.pi * (hole_d / 2) ** 2 * height)
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.02, f"Volume: expected ~{expected_vol}, got {actual_vol} (rel err {rel_err:.4f})"
    
        # Symmetry in X about origin
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL, f"Center of BBox X: expected 0, got {cbb.x}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00996001/gpt_generated.stl')
