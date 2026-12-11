import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _wp_stats(wp: cq.Workplane, label: str, expected_dims=None):
        obj = wp.val()
        bb = obj.BoundingBox()
        vol = obj.Volume()
        faces = wp.faces().size()
        solids = wp.solids().size()
        cyl_faces = wp.faces("%Cylinder").size()
    
        print(f"{label} BoundingBox (x,y,z): ({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})")
        print(f"{label} BoundingBox min/max X: ({bb.xmin:.6f}, {bb.xmax:.6f})")
        print(f"{label} BoundingBox min/max Y: ({bb.ymin:.6f}, {bb.ymax:.6f})")
        print(f"{label} BoundingBox min/max Z: ({bb.zmin:.6f}, {bb.zmax:.6f})")
        print(f"{label} Volume: {vol:.9f}")
        print(f"{label} Solids count: {solids}")
        print(f"{label} Faces count: {faces}")
        print(f"{label} Cylindrical faces: {cyl_faces}")
    
        if expected_dims is not None:
            ex, ey, ez = expected_dims
            ok = (abs(bb.xlen - ex) < 1e-4) and (abs(bb.ylen - ey) < 1e-4) and (abs(bb.zlen - ez) < 1e-4)
            print(f"{label} Expected dims (x,y,z): ({ex:.6f}, {ey:.6f}, {ez:.6f})")
            print(f"{label} {'PASS' if ok else 'MISMATCH: overall dims differ from expected'}")
    
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt)
        L1 = 1.40217
        W1 = 0.062517
        H1 = 0.75
    
        L2 = 1.27174
        W2 = 0.103421
        H2 = 0.75
    
        trap_base = 1.33696      # along X in sketch
        trap_height_2d = 0.75    # along Y in sketch
        trap_extrude = 0.75      # along +Z
        leg_angle_deg = 72.0
    
        # Compute top width from leg angle and 2D height (isosceles trapezoid)
        d = trap_height_2d / math.tan(math.radians(leg_angle_deg))
        trap_top = trap_base - 2.0 * d
        if trap_top <= 0:
            trap_top = trap_base * 0.8  # fallback, should not trigger with given values
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L1, W1, H1, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        _wp_stats(result, "[Step 1 - Base box]", expected_dims=(L1, W1, H1))
        expected_vol1 = L1 * W1 * H1
        print(f"[Step 1 - Base box] Expected volume: {expected_vol1:.9f}")
        print(
            f"[Step 1 - Base box] "
            f"{'PASS' if abs(result.val().Volume()-expected_vol1)/expected_vol1 < 1e-6 else 'MISMATCH: volume'}"
        )
    
        # --- Step 2: Second rectangular prism on top of base ---
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .rect(L2, W2)
            .extrude(H2)
        )
    
        # --- Debug: Step 2 ---
        exp_x2 = max(L1, L2)
        exp_y2 = max(W1, W2)
        exp_z2 = H1 + H2
        _wp_stats(result, "[Step 2 - Add top box]", expected_dims=(exp_x2, exp_y2, exp_z2))
        expected_vol2 = expected_vol1 + (L2 * W2 * H2)
        print(f"[Step 2 - Add top box] Expected volume: {expected_vol2:.9f}")
        print(
            f"[Step 2 - Add top box] "
            f"{'PASS' if abs(result.val().Volume()-expected_vol2)/expected_vol2 < 5e-6 else 'MISMATCH: volume'}"
        )
    
        # --- Step 3: Trapezoid prism on top of second box ---
        # Build trapezoid as *pending wire* directly on the top workplane, then extrude.
        x_bot = trap_base / 2.0
        x_top = trap_top / 2.0
        y0 = -trap_height_2d / 2.0
        y1 = +trap_height_2d / 2.0
    
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .moveTo(-x_bot, y0)
            .lineTo(x_bot, y0)
            .lineTo(x_top, y1)
            .lineTo(-x_top, y1)
            .close()
            .extrude(trap_extrude)
        )
    
        # --- Debug: Step 3 ---
        exp_x3 = max(exp_x2, trap_base)
        exp_y3 = max(exp_y2, trap_height_2d)
        exp_z3 = exp_z2 + trap_extrude
        _wp_stats(result, "[Step 3 - Add trapezoid prism]", expected_dims=(exp_x3, exp_y3, exp_z3))
        expected_vol3 = expected_vol2 + ((trap_base + trap_top) / 2.0) * trap_height_2d * trap_extrude
        print(f"[Step 3 - Add trapezoid prism] trap_top computed: {trap_top:.6f} (base {trap_base:.6f}, angle {leg_angle_deg}°, 2D height {trap_height_2d})")
        print(f"[Step 3 - Add trapezoid prism] Expected volume: {expected_vol3:.9f}")
        print(
            f"[Step 3 - Add trapezoid prism] "
            f"{'PASS' if abs(result.val().Volume()-expected_vol3)/expected_vol3 < 5e-5 else 'MISMATCH: volume'}"
        )
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        expected_x = max(L1, trap_base)
        expected_y = max(W2, trap_height_2d)
        expected_z = H1 + H2 + trap_extrude
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z height: expected {expected_z}, got {bb.zlen}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"Overall zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z) < TOL, f"Overall zmax: expected {expected_z}, got {bb.zmax}"
    
        vol = result.val().Volume()
        assert abs(vol - expected_vol3) / expected_vol3 < 8e-5, f"Volume: expected {expected_vol3}, got {vol}"
    
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Top face at max Z
        assert result.faces(">Z").size() >= 1, f"Top faces selection size: expected >=1, got {result.faces('>Z').size()}"
        top_face = result.faces(">Z").val()
        top_bb = top_face.BoundingBox()
        assert abs(top_bb.zmax - expected_z) < TOL, f"Top face z: expected {expected_z}, got {top_bb.zmax}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00009843/gpt_generated.stl')
