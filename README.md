# Engineering visuals

Short, interactive explanations of engineering concepts.

## 01 · What is a winding number?

Open [the 2D model](winding-number/planar.html) to trace a square. Open [the 3D model](winding-number/index.html) in a browser. Drag to rotate the cube. Select Play to trace a straight edge on a sphere.

[English transcript](winding-number/script.txt) · [Captions](winding-number/winding.srt) · [Renderer](winding-number/render.py)

The example uses an outward-oriented cube. A point on its surface needs a separate boundary test. The equal sixths apply only at the center. The model explains the geometry of a winding number. It does not implement a general solid classifier.

See [Jacobson et al., 2013](https://igl.ethz.ch/projects/winding-number/) for the general method.

## Build on Windows

Use Python 3 with NumPy, Pillow and imageio-ffmpeg. The renderer uses Segoe UI. From the winding-number directory run:

~~~powershell
python -m pip install numpy pillow imageio-ffmpeg
python render.py
~~~

The animation output is silent.mp4 with embedded English text and no audio. The separate SRT file contains the same text. The published winding.mp4 adds separately produced AI narration.
