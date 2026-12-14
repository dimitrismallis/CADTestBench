import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    INCH = 25.4
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (inches) ---
        plate_xy_in = 1.3125
        plate_h_in = 0.0625
    
        hole_d_in = 0.05
        hole_inset_in = 0.1  # near corner inset
    
        ring_od_in = 1.0
        ring_id_in = 0.9375
        ring_h_in = 0.6875
    
        z_shift_in = 0.03125
    
        # --- Convert to mm ---
        plate_xy = plate_xy_in * INCH
        plate_h = plate_h_in * INCH
    
        hole_d = hole_d_in * INCH
        hole_r = hole_d / 2.0
        hole_inset = hole_inset_in * INCH
    
        ring_od = ring_od_in * INCH
        ring_id = ring_id_in * INCH
        ring_h = ring_h_in * INCH
    
        z_shift = z_shift_in * INCH
    
        # --- Step 1: Base square plate ---
        result = cq.Workplane("XY").box(plate_xy, plate_xy, plate_h, centered=True)
    
        # --- Step 2: Four corner through holes ---
        half = plate_xy / 2.0
        d = half - hole_inset
        hole_pts = [(-d, -d), (-d, d), (d, -d), (d, d)]
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints(hole_pts)
            .hole(hole_d)
        )
    
        # --- Step 3: Hollow cylinder (ring): extrude OD then cut ID ---
        ring = (
            cq.Workplane("XY")
            .circle(ring_od / 2.0)
            .extrude(ring_h, combine=False)
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .hole(ring_id)  # cut through entire ring height (depth=None => thru)
            .translate((0, 0, -ring_h / 2.0))  # center on z=0
        )
    
        # --- Step 4: Union plate + ring ---
        result = result.union(ring)
    
        # --- Step 5: Translate assembly in Z ---
        result = result.translate((0, 0, z_shift))
    
        # --- Final object verification ---
        TOL = 0.02  # mm
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - plate_xy) < TOL, f"Overall X: expected {plate_xy:.4f}mm, got {bb.xlen:.4f}mm"
        assert abs(bb.ylen - plate_xy) < TOL, f"Overall Y: expected {plate_xy:.4f}mm, got {bb.ylen:.4f}mm"
        assert abs(bb.zlen - ring_h) < TOL, f"Overall Z: expected {ring_h:.4f}mm, got {bb.zlen:.4f}mm"
    
        # Z location after translation
        exp_zmin = z_shift - ring_h / 2.0
        exp_zmax = z_shift + ring_h / 2.0
        assert abs(bb.zmin - exp_zmin) < TOL, f"Z min: expected {exp_zmin:.4f}mm, got {bb.zmin:.4f}mm"
        assert abs(bb.zmax - exp_zmax) < TOL, f"Z max: expected {exp_zmax:.4f}mm, got {bb.zmax:.4f}mm"
    
        # Volume (union)
        plate_vol = plate_xy * plate_xy * plate_h
        ring_area = math.pi * ((ring_od / 2.0) ** 2 - (ring_id / 2.0) ** 2)
        ring_vol = ring_area * ring_h
        overlap_vol = ring_area * plate_h
        hole_vol = 4.0 * math.pi * (hole_r ** 2) * plate_h
        expected_vol = (plate_vol - hole_vol) + ring_vol - overlap_vol
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected {expected_vol:.2f}mm^3, got {actual_vol:.2f}mm^3"
        )
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Ring bore check: center axis point should be void
        assert not solid.isInside((0, 0, z_shift), tolerance=1e-6), (
            "Ring bore: expected center point to be outside solid (hollow), but isInside returned True"
        )
    
        # Hole checks (void at hole centers at plate midplane; plus line intersection from material)
        z_in_plate = z_shift  # plate midplane after translation
        for (x, y) in hole_pts:
            assert not solid.isInside((x, y, z_in_plate), tolerance=1e-6), (
                f"Hole void check: expected hole center ({x:.2f},{y:.2f},{z_in_plate:.2f})mm to be outside solid"
            )
            x_start = x + (hole_r * 3.0)
            faces_hit = solid.facesIntersectedByLine((x_start, y, z_in_plate), (-1, 0, 0))
            assert len(faces_hit) >= 2, (
                f"Hole line intersection near ({x:.2f},{y:.2f})mm: expected >=2 faces hit, got {len(faces_hit)}"
            )
    
        # Cylindrical faces: at least ring inner+outer + 4 holes (may be split by booleans)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 6, f"Cylindrical faces: expected >=6, got {cyl_faces}"
    
        # Circular edges radii presence for OD/ID/hole
        circ_edges = result.edges("%Circle").vals()
        radii = []
        for e in circ_edges:
            try:
                radii.append(e.radius())
            except Exception:
                pass
        assert len(radii) >= 6, f"Circular edge radii: expected >=6 measurable radii, got {len(radii)}"
    
        def has_radius(target, tol):
            return any(abs(r - target) <= tol for r in radii)
    
        assert has_radius(ring_od / 2.0, TOL), f"Ring OD radius: expected ~{ring_od/2.0:.4f}mm present, got none within tol"
        assert has_radius(ring_id / 2.0, TOL), f"Ring ID radius: expected ~{ring_id/2.0:.4f}mm present, got none within tol"
        assert has_radius(hole_d / 2.0, TOL), f"Hole radius: expected ~{hole_d/2.0:.4f}mm present, got none within tol"
    
        # Center of bounding box
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL, (
            f"CenterOfBoundBox XY: expected (0,0), got ({cbb.x:.4f},{cbb.y:.4f})"
        )
        assert abs(cbb.z - z_shift) < TOL, (
            f"CenterOfBoundBox Z: expected {z_shift:.4f}mm, got {cbb.z:.4f}mm"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00983173/gpt_generated.stl')
