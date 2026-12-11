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
        # --- Parameters ---
        outer_r = 40.0
        wall_t = 3.0
        inner_r = outer_r - wall_t
        angle_deg = 60.0
        height = 20.0
    
        assert inner_r > 0 and inner_r < outer_r
        assert 0 < angle_deg < 180
    
        # --- Step 1: Outer minor sector sketch + extrude ---
        a = math.radians(angle_deg / 2.0)
        p1 = (outer_r * math.cos(-a), outer_r * math.sin(-a))
        p2 = (outer_r * math.cos(+a), outer_r * math.sin(+a))
    
        outer_sector = (
            cq.Workplane("XY")
            .moveTo(*p1)
            .radiusArc(p2, outer_r)
            .lineTo(0, 0)
            .close()
            .extrude(height)
        )
    
        # --- Step 2: Inner sector sketch (same center, same angle, smaller radius) on top face ---
        q1 = (inner_r * math.cos(-a), inner_r * math.sin(-a))
        q2 = (inner_r * math.cos(+a), inner_r * math.sin(+a))
    
        # --- Step 3: Cut inner sector through full height (negative extrude from top) ---
        result = (
            outer_sector
            .faces(">Z")
            # Keep origin projected from global (0,0,0) => stays at sector center (0,0)
            .workplane(centerOption="ProjectedOrigin")
            .moveTo(*q1)
            .radiusArc(q2, inner_r)
            .lineTo(0, 0)
            .close()
            .cutBlind(-height)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box Z
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Bounding box X/Y extents
        expected_xmin = 0.0
        expected_xmax = outer_r * math.cos(a)
        expected_yext = outer_r * math.sin(a)
        assert bb.xmin > -TOL, f"BB xmin: expected >= {expected_xmin}, got {bb.xmin}"
        assert abs(bb.xmax - expected_xmax) < 0.05, f"BB xmax: expected {expected_xmax}, got {bb.xmax}"
        assert abs(bb.ymax - expected_yext) < 0.05, f"BB ymax: expected {expected_yext}, got {bb.ymax}"
        assert abs(bb.ymin + expected_yext) < 0.05, f"BB ymin: expected {-expected_yext}, got {bb.ymin}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check
        theta = math.radians(angle_deg)
        outer_area = 0.5 * theta * (outer_r ** 2)
        inner_area = 0.5 * theta * (inner_r ** 2)
        expected_vol = (outer_area - inner_area) * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Symmetry about XZ plane
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-6, f"COM y: expected 0 (symmetry), got {com.y}"
    
        # Curved faces: inner + outer
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
    
        # Top + bottom planar faces
        z_planar = result.faces("%Plane and |Z").size()
        assert z_planar == 2, f"Planar faces |Z: expected 2 (top+bottom), got {z_planar}"
    
        # Containment checks
        midz = bb.zmin + height / 2.0
        test_hollow = (inner_r * 0.5, 0.0, midz)
        assert not solid.isInside(test_hollow, tolerance=1e-6), (
            f"Hollow check: point {test_hollow} expected outside, but isInside=True"
        )
        test_wall = (inner_r + wall_t * 0.5, 0.0, midz)
        assert solid.isInside(test_wall, tolerance=1e-6), (
            f"Wall check: point {test_wall} expected inside, but isInside=False"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00684841/gpt_generated.stl')
