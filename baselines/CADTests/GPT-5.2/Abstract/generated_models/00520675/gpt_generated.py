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
        outer_d = 100.0
        inner_d = 60.0
        height = 30.0
        bottom_thk = 5.0  # thickness of bottom "closing" disk
    
        assert inner_d < outer_d
        assert 0 < bottom_thk <= height
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # --- Step 1: Create annulus sketch and extrude to form a hollow cylinder (tube) ---
        tube = (
            cq.Workplane("XY")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(height)  # extrude +Z from z=0 to z=height
            .translate((0, 0, -height / 2.0))  # center about Z=0
        )
    
        # --- Step 2: Create a circle at the bottom and extrude it upward to close the bottom ---
        bottom = (
            cq.Workplane("XY", origin=(0, 0, -height / 2.0))
            .circle(outer_r)
            .extrude(bottom_thk)  # from z=-height/2 up
        )
    
        result = tube.union(bottom)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - (-height / 2.0)) < TOL, f"Z min: expected {-height/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - ( height / 2.0)) < TOL, f"Z max: expected {height/2.0}, got {bb.zmax}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check:
        # Union(bottom_disk, tube) = tube + disk - overlap
        # overlap region is the ring area for thickness bottom_thk.
        ring_area = math.pi * (outer_r**2 - inner_r**2)
        outer_disk_area = math.pi * (outer_r**2)
        expected_vol = ring_area * height + outer_disk_area * bottom_thk - ring_area * bottom_thk
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, (
            f"Volume: expected ~{expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Cylindrical faces: outer + inner
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (outer+inner), got {cyl_faces}"
    
        # Planar faces: top annulus + bottom outer disk + bottom inner circular face (disk top inside cavity)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 3, f"Planar faces: expected 3, got {plane_faces}"
    
        # Centering
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL and abs(cbb.z) < TOL, (
            f"CenterOfBoundBox: expected near (0,0,0), got ({cbb.x:.4f},{cbb.y:.4f},{cbb.z:.4f})"
        )
    
        # Containment sanity checks
        assert solid.isInside((0, 0, -height/2 + bottom_thk/2), tolerance=1e-6), (
            "Containment: expected point in bottom disk to be inside solid"
        )
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), (
            "Containment: expected center point in hollow core to be outside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520675/gpt_generated.stl')
