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
        # --- Parameters from prompt ---
        horiz_len = 0.024896
        vert_curve_len = 0.752339
        extrude_depth = 0.018672
    
        # Small thickness to make a closed profile suitable for extrusion
        t = 0.010
    
        # Add a straight continuation after the curved section
        straight_extra = 0.200
        total_height = vert_curve_len + straight_extra
    
        # Slight curvature (bulge) on the inner edge
        bulge = 0.008
    
        # --- Step 1: Build closed L-shaped 2D profile (with a spline on the inner vertical edge) ---
        p0 = (0.0, 0.0)
        p1 = (horiz_len, 0.0)
        p2 = (horiz_len, total_height)
        p3 = (horiz_len - t, total_height)
    
        s0 = (horiz_len - t, t)
        s2 = (horiz_len - t, vert_curve_len)
        s1 = (horiz_len - t + bulge, vert_curve_len * 0.55)
    
        profile = (
            cq.Workplane("XY")
            .moveTo(*p0)
            .lineTo(*p1)                       # outer bottom horizontal
            .lineTo(*p2)                       # outer vertical
            .lineTo(*p3)                       # top edge back
            .lineTo(horiz_len - t, s2[1])      # inner straight down to curve start
            .spline([s1, s0])                  # curved inner edge down to y=t
            .lineTo(0.0, t)                    # top of bottom leg
            .close()
        )
    
        # --- Step 2: Extrude to depth ---
        result = profile.extrude(extrude_depth)
    
        # --- Final object verification ---
        TOL = 1e-3
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xmin - 0.0) < TOL, f"Xmin: expected ~0.0, got {bb.xmin}"
        assert bb.xmax > horiz_len - TOL, f"Xmax: expected >= {horiz_len}, got {bb.xmax}"
        assert bb.xmax < (horiz_len + bulge + 1e-6 + TOL), f"Xmax: expected <= {horiz_len + bulge}, got {bb.xmax}"
    
        assert abs(bb.ymin - 0.0) < TOL, f"Ymin: expected 0.0, got {bb.ymin}"
        assert abs(bb.ymax - total_height) < TOL, f"Ymax: expected {total_height}, got {bb.ymax}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"Zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zlen - extrude_depth) < TOL, f"Extrude depth (Z len): expected {extrude_depth}, got {bb.zlen}"
    
        # Topology sanity
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("|Z").size() == 2, f"Faces parallel to XY (|Z): expected 2, got {result.faces('|Z').size()}"
    
        # Non-planar face due to spline-extruded surface
        non_planar_faces = result.faces("not(%Plane)").size()
        assert non_planar_faces >= 1, f"Non-planar faces: expected >= 1, got {non_planar_faces}"
    
        # Volume check (bounded): cross-section area is approximately union of two rectangles:
        # vertical: t * total_height
        # horizontal: horiz_len * t
        # overlap at corner: t * t
        # spline slightly perturbs inner edge but area should stay close to this estimate.
        approx_area = (t * total_height) + (horiz_len * t) - (t * t)
        approx_vol = approx_area * extrude_depth
        actual_vol = solid.Volume()
    
        # Allow fairly wide band due to spline and potential small self-intersection avoidance in kernel
        low = approx_vol * 0.60
        high = approx_vol * 1.40
        assert low <= actual_vol <= high, (
            f"Volume: expected in [{low}, {high}] based on approx L-area, got {actual_vol} "
            f"(approx_area={approx_area}, depth={extrude_depth})"
        )
    
        # Center of mass Z should be at mid-depth for a prismatic extrusion
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.z - extrude_depth / 2) < TOL, f"COM.z: expected ~{extrude_depth/2}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00995733/gpt_generated.stl')
