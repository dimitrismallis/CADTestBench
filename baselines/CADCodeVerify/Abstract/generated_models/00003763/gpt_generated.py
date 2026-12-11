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
        cyl1_radius = 15
        cyl1_height = 40
    
        cyl2_radius = 8
        cyl2_height = cyl1_height
    
        cyl3_radius = 20
        cyl3_height = 20
    
        hole_radius = 3
    
        # First cylinder (main)
        cyl1 = cq.Workplane("XY").cylinder(cyl1_height, cyl1_radius)
    
        # Second cylinder (smaller), attached to base of first
        # Place its base at z = -cyl2_height (so its top is at z=0)
        cyl2 = (
            cq.Workplane("XY", origin=(0, 0, -cyl2_height))
            .cylinder(cyl2_height, cyl2_radius)
        )
    
        # Third cylinder (larger, shorter), attached to bottom of second
        # Place its base at z = -cyl2_height - cyl3_height
        cyl3 = (
            cq.Workplane("XY", origin=(0, 0, -cyl2_height - cyl3_height))
            .cylinder(cyl3_height, cyl3_radius)
        )
    
        # Union all three
        combined = cyl1.union(cyl2).union(cyl3)
    
        # Cut-out: a through-hole along Z axis, spanning all three
        total_height = cyl1_height + cyl2_height + cyl3_height
        # The hole should start at the bottom of cyl3 and go up to the top of cyl1
        hole_start_z = -cyl2_height - cyl3_height
        combined = (
            combined
            .faces(">Z").workplane(centerOption="ProjectedOrigin")
            .hole(2 * hole_radius, total_height)
        )
    
        return combined
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00003763/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00003763/gpt_generated.step')
