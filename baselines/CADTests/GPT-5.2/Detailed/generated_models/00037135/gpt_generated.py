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
        # --- Parameters (meters given; CadQuery uses mm by default, so convert m->mm) ---
        pts_m = [
            (-0.05430806,  0.05735744),
            (-0.05430806, -0.05851911),
            (-0.04704762, -0.05851911),
            (-0.0383351,  -0.00217813),
            ( 0.00232334, -0.00217813),
            ( 0.0116167,  -0.06200412),
            ( 0.01742505, -0.06200412),
            ( 0.01452087,  0.01030982),
            (-0.02875133,  0.01030982),
            (-0.0450147,   0.05735744),
            (-0.05430806,  0.05735744),
        ]
        extrude_m = 0.1016
        scale_factor = 7.38186180173805
    
        m_to_mm = 1000.0
        pts = [(x * m_to_mm, y * m_to_mm) for x, y in pts_m]
        extrude = extrude_m * m_to_mm
    
        # --- Step 1: Sketch the 'h'-like polyline on XY and close to a loop ---
        wp = cq.Workplane("XY").polyline(pts).close()
    
        # --- Step 2: Extrude along +Z by 0.1016 m (101.6 mm) to form the bench blank ---
        result = wp.extrude(extrude)
    
        # --- Step 3: Scale the entire object uniformly about origin ---
        scaled_shape = result.val().scale(scale_factor)
        result = cq.Workplane("XY").newObject([scaled_shape])
    
        # --- Step 4: Rotate -90 deg around X, then -90 deg around Z (both about origin) ---
        rotated_shape = (
            result.val()
            .rotate((0, 0, 0), (1, 0, 0), -90)
            .rotate((0, 0, 0), (0, 0, 1), -90)
        )
        result = cq.Workplane("XY").newObject([rotated_shape])
    
        # --- Final object verification ---
        TOL = 1e-2  # mm
    
        solid = result.val()
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Compute expected bounding box lengths after scale and rotations.
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        dx0 = max(xs) - min(xs)          # original sketch span X (mm)
        dy0 = max(ys) - min(ys)          # original sketch span Y (mm)
        dz0 = extrude                    # original thickness along Z (mm)
    
        dxs, dys, dzs = dx0 * scale_factor, dy0 * scale_factor, dz0 * scale_factor
    
        # After RotX -90: (X,Y,Z) spans -> (X,Z,Y)
        # After RotZ -90: (X,Y,Z) spans -> (Y,X,Z)
        # Combined: (dxs,dys,dzs) -> (dzs, dxs, dys)
        exp_xlen = dzs
        exp_ylen = dxs
        exp_zlen = dys
    
        bb = solid.BoundingBox()
        assert abs(bb.xlen - exp_xlen) < 0.5, f"BB X length: expected ~{exp_xlen:.3f} mm, got {bb.xlen:.3f} mm"
        assert abs(bb.ylen - exp_ylen) < 0.5, f"BB Y length: expected ~{exp_ylen:.3f} mm, got {bb.ylen:.3f} mm"
        assert abs(bb.zlen - exp_zlen) < 0.5, f"BB Z length: expected ~{exp_zlen:.3f} mm, got {bb.zlen:.3f} mm"
    
        # Volume check: volume scales by factor^3, rotations preserve volume.
        pts2 = pts[:]
        if pts2[0] == pts2[-1]:
            pts2 = pts2[:-1]
    
        area2 = 0.0
        for (x1, y1), (x2, y2) in zip(pts2, pts2[1:] + pts2[:1]):
            area2 += x1 * y2 - x2 * y1
        area0 = abs(area2) * 0.5  # mm^2
    
        vol0 = area0 * dz0  # mm^3
        exp_vol = vol0 * (scale_factor ** 3)
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 0.02, (
            f"Volume: expected ~{exp_vol:.3f} mm^3, got {got_vol:.3f} mm^3"
        )
    
        # Basic topology sanity: should be all planar faces from an extrusion (no cylinders expected)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 6, f"Planar faces: expected >=6 for an extruded profile, got {plane_faces}"
    
        # Center check: compute expected centroid of the *solid* after transforms.
        # 2D polygon centroid (Cx, Cy) using shoelace centroid formula.
        # Note: centroid depends on signed area; use the signed area (area2) directly.
        signed_area = area2 * 0.5
        assert abs(signed_area) > 1e-6, f"Polygon signed area too small/degenerate: {signed_area}"
    
        cx_num = 0.0
        cy_num = 0.0
        for (x1, y1), (x2, y2) in zip(pts2, pts2[1:] + pts2[:1]):
            cross = x1 * y2 - x2 * y1
            cx_num += (x1 + x2) * cross
            cy_num += (y1 + y2) * cross
        cx0 = cx_num / (6.0 * signed_area)
        cy0 = cy_num / (6.0 * signed_area)
    
        # Extruded prism centroid before transforms: (cx0, cy0, dz0/2)
        c0 = np.array([cx0, cy0, dz0 / 2.0], dtype=float)
    
        # Apply uniform scale about origin, then rotations: Rx(-90), Rz(-90)
        s = scale_factor
        c1 = s * c0
    
        # Rx(-90): x' = x, y' = z, z' = -y
        c2 = np.array([c1[0], c1[2], -c1[1]], dtype=float)
        # Rz(-90): x' = y, y' = -x, z' = z
        c3 = np.array([c2[1], -c2[0], c2[2]], dtype=float)
    
        c_actual = solid.Center()
        assert abs(c_actual.x - c3[0]) < 0.5 and abs(c_actual.y - c3[1]) < 0.5 and abs(c_actual.z - c3[2]) < 0.5, (
            "Center: expected transformed centroid "
            f"({c3[0]:.3f}, {c3[1]:.3f}, {c3[2]:.3f}) mm, "
            f"got ({c_actual.x:.3f}, {c_actual.y:.3f}, {c_actual.z:.3f}) mm"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00037135/gpt_generated.stl')
