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
        # Parameters
        height = 0.75
        outer_d = 0.533654
        wall_thickness = 0.017308
        inner_d = outer_d - 2 * wall_thickness
        bottom_hole_d = 0.090144
        bottom_hole_depth = 0.034616
    
        # 1. Hollow cylinder (outer minus inner)
        outer = cq.Workplane("XY").cylinder(height, outer_d / 2)
        inner = cq.Workplane("XY").cylinder(height, inner_d / 2)
        hollow_cyl = outer.cut(inner)
    
        # 2. Close the bottom with a disk (at Z=0)
        bottom_disk = (
            cq.Workplane("XY")
            .circle(outer_d / 2)
            .circle(inner_d / 2)
            .extrude(wall_thickness)
        )
    
        # 3. Union the disk to the cylinder (disk at Z=0, cylinder starts at Z=0)
        cyl_with_bottom = hollow_cyl.union(bottom_disk)
    
        # 4. Cut a small shallow hole (not through) in the center of the bottom disk
        # Select the bottom face and cut a cylinder downward (negative Z)
        cyl_with_hole = (
            cyl_with_bottom
            .faces("<Z")
            .workplane()
            .center(0, 0)
            .circle(bottom_hole_d / 2)
            .cutBlind(-bottom_hole_depth)
        )
    
        return cyl_with_hole
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00522355/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00522355/gpt_generated.step')
