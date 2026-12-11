import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        h1 = 20.0
        top1 = 30.0
        bot1 = 50.0
        extr1 = 30.0
    
        scale2 = 1.12
        h2 = h1 * scale2
        top2 = top1 * scale2
        bot2 = bot1 * scale2
        extr2 = 8.0  # shallow extrusion along X
    
        z_thickness2 = 28.0  # width of the attached trapezoid profile in Z (in YZ plane)
    
        # --- Step 1: First right trapezoid on XY, extrude tall in Z ---
        yb1 = -h1 / 2.0
        yt1 =  h1 / 2.0
        trap1_pts = [
            (-bot1 / 2.0, yb1),
            ( bot1 / 2.0, yb1),
            ( top1 / 2.0, yt1),
            (-bot1 / 2.0, yt1),
        ]
    
        base = (
            cq.Workplane("XY")
            .polyline(trap1_pts).close()
            .extrude(extr1)
        )
    
        # Determine the base's maximum X so we can place the attached part flush to that side
        base_solid = base.val()
        base_bb = base_solid.BoundingBox()
        x_attach = base_bb.xmax  # flush at the outermost X of the first shape
    
        # --- Step 2: Second (slightly larger) right trapezoid on YZ, placed at x_attach, extrude a short distance in +X ---
        # Create right trapezoid in YZ plane (workplane normal = +X), so extrude goes along +X.
        yb2 = -h2 / 2.0
        yt2 =  h2 / 2.0
        botZ = z_thickness2
        topZ = z_thickness2 * (top2 / bot2)
    
        # In YZ workplane coordinates: x=Y, y=Z
        trap2_pts_yz = [
            (yb2, -botZ / 2.0),
            (yb2,  botZ / 2.0),
            (yt2,  topZ / 2.0),
            (yt2, -botZ / 2.0),
        ]
    
        attach = (
            cq.Workplane("YZ", origin=(x_attach, 0, extr1 / 2.0))  # center in Z within the tall extrusion
            .polyline(trap2_pts_yz).close()
            .extrude(extr2)
        )
    
        # --- Step 3: Union ---
        result = base.union(attach)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Overall dimensions
        exp_x = base_bb.xlen + extr2  # base already has its own x-span; attached adds extr2 further in +X
        exp_y = max(h1, h2)
        exp_z = extr1  # attached kept within base's Z span by centering at extr1/2 and using botZ < extr1
    
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
    
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extr1) < TOL, f"Z max: expected {extr1}, got {bb.zmax}"
    
        # Ensure planar-only faces (no holes)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
        plane_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        assert plane_faces == total_faces, f"Planar faces: expected all planar ({total_faces}), got {plane_faces} planar"
    
        # Volume check: no overlap (attach starts at x_attach==base_bb.xmax), so sum volumes
        area1 = (top1 + bot1) * h1 / 2.0
        vol1 = area1 * extr1
    
        area2 = (topZ + botZ) * h2 / 2.0
        vol2 = area2 * extr2
    
        exp_vol = vol1 + vol2
        got_vol = solid.Volume()
        assert abs(got_vol - exp_vol) / exp_vol < 0.02, f"Volume: expected ~{exp_vol:.3f}, got {got_vol:.3f}"
    
        # COM sanity: shift +X due to attachment; keep Y near 0 due to symmetric placement about Y
        com = cq.Shape.centerOfMass(solid)
        assert com.x > 0.5, f"Center of mass X shift: expected > 0.5 due to +X attachment, got {com.x:.3f}"
        assert abs(com.y) < 0.2, f"Center of mass Y: expected near 0, got {com.y:.3f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00523882/gpt_generated.stl')
