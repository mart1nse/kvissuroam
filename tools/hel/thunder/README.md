# Helsinki Thunder 1997

The street circuit of 1997 as a timed lap of the Helsinki page, set on today's streets and houses (Martin, 23 Dec 2026: "Lets use the 1997 verison.
Research as much as possible. use the same streets and barriers and logos etc and buidl them on the current houses/facades"). His recording of the race
is for looking at only: no frame of it is in the repository or the build, and no people stand beside the track.

Frame: EPSG:3067 and N2000, x = E - 386000, z = 6682000 - N, y = H (metres). The scripts run in a Python with `bpy`, numpy, scipy, shapely and pillow.

1. `course.json`: the course's two edges (`L` and `R`, the driver's left and right, a point a metre) and a rough middle, read off the City of Helsinki's own
   air photos of 1996 and 1998 and the race video, then drawn again corner by corner where a house or a bridge pillar of today stands in the way. The
   chicane by the metro goes between Työpajankatu 6 and 8, some 25 m west of where it was. Every edge is 0.8 m and more from any registered house.
2. `lap.py [heights.npz]` writes `src/race/thunder.json` (the lap) and `src/world/hel/thunder-shape.json` (both edges at each station, with their heights).
3. `boards.py` paints the boards, cloths and the big screen: `public/data/hel/bake/thunder-ads.jpg`, 1024 px. Then pack it:
   `basisu -ktx2 -mipmap -y_flip -q 255 -comp_level 2 public/data/hel/bake/thunder-ads.jpg -output_file public/data/hel/bake/thunder-ads.ktx2`.
4. `blender/things.py` models everything beside the track and writes `public/data/hel/bake/thunder.bin`; with names after it, only those, as `thunder-look`.
   `tools/bakelab.html?city=hel&file=thunder&ads=data/hel/bake/thunder-ads.jpg` shows one by itself.
