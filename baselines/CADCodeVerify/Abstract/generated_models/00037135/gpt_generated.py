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
        # Parameters for the 'h' shape
        leg_width = 6
        leg_height = 30
        seat_height = 12
        seat_length = 40
        seat_thickness = 6
        right_leg_height = 18  # shorter than left leg
    
        # Left leg (vertical)
        left_leg = cq.Sketch().rect(leg_width, leg_height).moved((-seat_length/2 + leg_width/2, leg_height/2, 0))
        # Seat (horizontal)
        seat = cq.Sketch().rect(seat_length, seat_thickness).moved((0, leg_height - seat_thickness/2, 0))
        # Right leg (vertical, shorter)
        right_leg = cq.Sketch().rect(leg_width, right_leg_height).moved((seat_length/2 - leg_width/2, right_leg_height/2, 0))
    
        # Combine sketches
        h_sketch = left_leg + seat + right_leg
    
        # Extrude to make the bench 3D
        bench = cq.Workplane("XY").placeSketch(h_sketch).extrude(seat_height)
    
        return bench
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00037135/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00037135/gpt_generated.step')
