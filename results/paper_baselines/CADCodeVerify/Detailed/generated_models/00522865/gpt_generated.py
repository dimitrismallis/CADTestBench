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
        # Dimensions
        base_length = 1.5
        base_width = 1.2
        base_height = 0.147638
    
        hollow_length = 0.975
        hollow_width = 0.675
        hollow_depth = 0.11811
    
        second_length = 1.25274
        second_width = 0.982742
        second_height = 0.041339
    
        third_length = 0.059055
        third_width = 0.11811
        third_height = 0.088583
    
        # Offsets for third rectangle (from end and side of second rectangle)
        third_offset_x = 0.390573
        third_offset_y = 0.314204
    
        # 1. Create base
        base = cq.Workplane("XY").box(base_length, base_width, base_height, centered=True)
    
        # 2. Cut centered hollow from top of base
        base = (
            base
            .faces(">Z")
            .workplane()
            .center(0, 0)
            .rect(hollow_length, hollow_width)
            .cutBlind(-hollow_depth)
        )
    
        # 3. Add second rectangle on top of base, centered
        second_z = base_height / 2 + second_height / 2
        second = (
            cq.Workplane("XY")
            .box(second_length, second_width, second_height, centered=True)
            .translate((0, 0, second_z))
        )
    
        # 4. Add third rectangle on top of second rectangle, offset from end and side
        # The second rectangle is centered at (0,0,second_z)
        # Place third rectangle at (x, y, z):
        # x = -second_length/2 + third_offset_x + third_length/2
        # y = -second_width/2 + third_offset_y + third_width/2
        # z = second_z + second_height/2 + third_height/2
        third_x = -second_length/2 + third_offset_x + third_length/2
        third_y = -second_width/2 + third_offset_y + third_width/2
        third_z = second_z + second_height/2 + third_height/2
    
        third = (
            cq.Workplane("XY")
            .box(third_length, third_width, third_height, centered=True)
            .translate((third_x, third_y, third_z))
        )
    
        # 5. Mirror third rectangle to opposite side (mirror along Y axis)
        # The mirrored Y position:
        third_y_mirror = second_width/2 - third_offset_y - third_width/2
        third_mirror = (
            cq.Workplane("XY")
            .box(third_length, third_width, third_height, centered=True)
            .translate((third_x, third_y_mirror, third_z))
        )
    
        # 6. Combine all parts
        result = base.union(second).union(third).union(third_mirror)
    
        # 7. Translate so that the base is centered vertically at its half height
        # The base is currently centered at Z=0, so move up by base_height/2
        result = result.translate((0, 0, base_height/2))
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00522865/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00522865/gpt_generated.step')
