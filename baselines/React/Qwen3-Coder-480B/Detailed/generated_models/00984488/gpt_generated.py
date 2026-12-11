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
        # Define parameters
        length = 0.86802
        height = 0.152284
    
        # Half length for calculations
        half_length = length / 2
    
        # Create the profile using fluent API
        # Start with a rectangle (square)
        result = cq.Workplane("XY").rect(length, length)
    
        # Add a semicircle on top
        # Circle centered at (0, half_length) with radius half_length
        # But we only want the top half
        result = result.moveTo(0, half_length).circle(half_length).cutThruAll()
    
        # That won't work because cutThruAll cuts through the entire solid
        # Let me restart with a different approach
    
        # Create the base square
        result = cq.Workplane("XY").rect(length, length)
    
        # Create a separate semicircle sketch and union it
        # Semicircle profile: three points forming the top half of a circle
        semicircle_wire = (
            cq.Workplane("XY")
            .moveTo(-half_length, half_length)
            .threePointArc((0, length), (half_length, half_length))
            .close()
        )
    
        # This still won't work as intended
        # Let me use the Sketch API correctly this time
    
        # Create sketch with the complete profile
        sketch = cq.Sketch()
    
        # Create points for the complete outline
        # Bottom left to bottom right (bottom edge)
        sketch = sketch.segment((-half_length, -half_length), (half_length, -half_length))
        # Right edge
        sketch = sketch.segment((half_length, -half_length), (half_length, half_length))
        # Top edge with semicircular cap
        # Use three point arc from right top to left top through center top
        sketch = sketch.threePointArc((half_length, half_length), (0, length), (-half_length, half_length))
        # Left edge
        sketch = sketch.segment((-half_length, half_length), (-half_length, -half_length))
        # Close the shape
        sketch = sketch.close()
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(sketch).extrude(height)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00984488/gpt_generated.stl')
