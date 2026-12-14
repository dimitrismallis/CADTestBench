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
        # Define dimensions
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
    
        # Distance from edges for third rectangle positioning
        distance_from_end = 0.390573
        distance_from_side = 0.314204
    
        # Create base
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Cut out central hollow
        hollow = cq.Workplane("XY").box(hollow_length, hollow_width, hollow_depth)
        base = base.cut(hollow)
    
        # Add second rectangle on top of base
        second_rect = cq.Workplane("XY").workplane(offset=base_height/2 + second_height/2).box(second_length, second_width, second_height)
        assembly = base.union(second_rect)
    
        # Calculate positions for third rectangles
        # Position relative to center of second rectangle
        # For x-position (along length): second_length/2 - distance_from_end
        x_offset_1 = second_length/2 - distance_from_end
        # Mirror position
        x_offset_2 = -x_offset_1
    
        # For y-position (along width): second_width/2 - distance_from_side
        y_offset = second_width/2 - distance_from_side
    
        # Height where third rectangles sit
        third_z_pos = base_height + second_height/2 + third_height/2
    
        # Create first third rectangle
        third_rect_1 = cq.Workplane("XY").workplane(offset=third_z_pos).center(x_offset_1, y_offset).box(third_length, third_width, third_height)
    
        # Create second third rectangle (mirrored)
        third_rect_2 = cq.Workplane("XY").workplane(offset=third_z_pos).center(x_offset_2, y_offset).box(third_length, third_width, third_height)
    
        # Combine everything
        assembly = assembly.union(third_rect_1).union(third_rect_2)
    
        # Translate entire assembly to center at half height
        total_height = base_height + second_height + third_height
        assembly = assembly.translate((0, 0, -total_height/2))
    
        return assembly
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00522865/gpt_generated.stl')
