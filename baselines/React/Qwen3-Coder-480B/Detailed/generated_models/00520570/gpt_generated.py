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
        # Convert meters to millimeters
        base_width = 0.767871 * 1000  # 767.871 mm
        top_width = 1.04978 * 1000    # 1049.78 mm
        height = 0.576632 * 1000      # 576.632 mm
        length = 0.012814 * 1000      # 12.814 mm
    
        # Create trapezoid profile using Sketch API
        # Place the trapezoid centered at origin in XZ plane
        sketch = cq.Sketch()
    
        # Define the trapezoid by drawing lines between points
        # Points going clockwise from bottom left:
        # (-base_width/2, 0) -> (base_width/2, 0) -> (top_width/2, height) -> (-top_width/2, height)
        sketch = (sketch
                  .segment((-base_width/2, 0), (base_width/2, 0))  # Bottom base
                  .segment((base_width/2, 0), (top_width/2, height))  # Right side
                  .segment((top_width/2, height), (-top_width/2, height))  # Top base
                  .segment((-top_width/2, height), (-base_width/2, 0))  # Left side
                  .assemble())  # Close the wire and create a face
    
        # Extrude the trapezoid profile along Y-axis to create the 3D shape
        # Extrude in both directions to center the shape at origin
        result = cq.Workplane("XZ").placeSketch(sketch).extrude(length/2, both=True)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00520570/gpt_generated.stl')
