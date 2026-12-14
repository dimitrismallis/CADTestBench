import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        base_angle_deg = 70.0          # base angle at the bottom corners
        bottom_base = 80.0             # bottom width of trapezoid
        height = 30.0                  # trapezoid height
        thickness = 3.0                # plate thickness (small amount)
    
        # Derived geometry:
        # For an isosceles trapezoid: horizontal inset on each side = height / tan(base_angle)
        inset = height / math.tan(math.radians(base_angle_deg))
        top_base = bottom_base - 2.0 * inset
    
        # Choose coordinates centered about X=0 for symmetry.
        # Bottom edge at y=0, top edge at y=height.
        x0 = -bottom_base / 2.0
        x1 =  bottom_base / 2.0
        xt0 = -top_base / 2.0
        xt1 =  top_base / 2.0
    
        # --- Step 1: Create trapezium sketch (closed wire) ---
        sketch = (
            cq.Workplane("XY")
            .moveTo(x0, 0)
            .lineTo(x1, 0)
            .lineTo(xt1, height)
            .lineTo(xt0, height)
            .close()
        )
    
        # --- Debug: Step 1 ---
        # At this stage we expect: a single closed wire on the stack
        wp1 = sketch
        print("[Step 1 - Trapezium wire] Workplane stack size:", wp1.size(), "(expected: 1 wire)")
        try:
            w = wp1.val()
            bb = w.BoundingBox()
            print(f"[Step 1 - Trapezium wire] BoundingBox xlen={bb.xlen:.2f}, ylen={bb.ylen:.2f}, zlen={bb.zlen:.2f}")
            print(f"[Step 1 - Trapezium wire] Expected xlen~{bottom_base:.2f}, ylen~{height:.2f}, zlen~0.00")
            print(f"[Step 1 - Trapezium wire] Edges: {wp1.edges().size()} (expected: 4)")
            pass_cond = (abs(bb.xlen - bottom_base) < 0.05 and abs(bb.ylen - height) < 0.05 and wp1.edges().size() == 4)
            print(f"[Step 1 - Trapezium wire] {'PASS' if pass_cond else 'MISMATCH: wire dims/edges not as expected'}")
            print(f"[Step 1 - Trapezium wire] base_angle={base_angle_deg:.1f}deg, inset={inset:.3f}, top_base={top_base:.3f}")
        except Exception as e:
            print("[Step 1 - Trapezium wire] MISMATCH: could not inspect wire:", repr(e))
    
        # --- Step 2: Extrude into plate ---
        result = sketch.extrude(thickness)
    
        # --- Debug: Step 2 ---
        s = result.val()
        bb2 = s.BoundingBox()
        vol2 = s.Volume()
        print(f"[Step 2 - Extrude] BoundingBox xlen={bb2.xlen:.2f}, ylen={bb2.ylen:.2f}, zlen={bb2.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: xlen~{bottom_base:.2f}, ylen~{height:.2f}, zlen~{thickness:.2f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()} (expected: 6 for an extruded quadrilateral)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
        # Trapezoid area = (h/2)*(a+b)
        expected_area = 0.5 * height * (bottom_base + top_base)
        expected_vol = expected_area * thickness
        print(f"[Step 2 - Extrude] Volume: {vol2:.2f}, expected ~{expected_vol:.2f}")
        pass_cond2 = (
            abs(bb2.xlen - bottom_base) < 0.05
            and abs(bb2.ylen - height) < 0.05
            and abs(bb2.zlen - thickness) < 0.05
            and abs(vol2 - expected_vol) / expected_vol < 0.02
        )
        print(f"[Step 2 - Extrude] {'PASS' if pass_cond2 else 'MISMATCH: solid dims/volume not as expected'}")
    
        # --- Final object verification ---
        TOL = 1e-2
    
        bb = result.val().BoundingBox()
        assert abs(bb.zlen - thickness) < TOL, f"Thickness: expected {thickness}, got {bb.zlen}"
        assert abs(bb.ylen - height) < 5e-2, f"Overall Y: expected {height}, got {bb.ylen}"
        assert abs(bb.xlen - bottom_base) < 5e-2, f"Overall X: expected {bottom_base}, got {bb.xlen}"
    
        # Check trapezoid top width indirectly by intersecting faces at max Y:
        # We can check that the max-Y vertices span equals top_base.
        # Select vertices at maximum Y and measure X span.
        verts_top = result.vertices(">Y").vals()
        assert len(verts_top) >= 2, f"Top vertices: expected at least 2, got {len(verts_top)}"
        xs = [v.Center().x for v in verts_top]
        top_span = max(xs) - min(xs)
        assert abs(top_span - top_base) < 1e-1, f"Top base span: expected ~{top_base:.3f}, got {top_span:.3f}"
    
        # Volume close to analytic prism volume
        expected_area = 0.5 * height * (bottom_base + top_base)
        expected_vol = expected_area * thickness
        vol = result.val().Volume()
        assert abs(vol - expected_vol) / expected_vol < 0.02, f"Volume: expected ~{expected_vol:.3f}, got {vol:.3f}"
    
        # Face sanity checks
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00999141/gpt_generated.stl')
