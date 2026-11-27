# Print maps, QR codes and charts

## Route map from a hand-annotated screenshot (fastest path the user accepted)
1. Detect strokes by saturation (`max-min > 40`), split orange (vehicle) and yellow (walk) by hue.
2. Inpaint the strokes away (OpenCV Telea), convert to greyscale, upscale ×3–×6.
3. Route each line along roads: A* on a cost image (road pixels cheap) between waypoints you read off the
   user's drawing; smooth with a Gaussian along the path. Strokes' own pixels count as road, because
   inpainting erased the road under them.
4. Vehicle = thick solid black line; walking = evenly spaced thick dots. Legend top-left over water.
5. Labels: bold serif matching the print template, a soft *blurred* halo (blur the map under the text and
   blend ~35% white) rather than a white box; cover the original screenshot label solidly so no ghost shows.
6. Put building markers (dark dot, white ring) where the user points; place each label where it collides with
   nothing (routes may pass under text; text never overlaps another label).
7. Outside the area of interest: remove small labels, fade the rest gently; never blank it to white.
8. Footer credit as the user words it; no © symbol if they say so; check the basemap's true source.

Size for the print slot: if the map is 6 cm wide, labels need ≥ 1.5 mm cap height — scale fonts ~2× and keep
fewer labels. Check by viewing the image at print size.

## QR
`qrcode` with error correction M or H, on solid white with quiet zone even if the card behind is translucent;
verify by decoding the final image downscaled to print size (`cv2.QRCodeDetector`).

## Year-on-year charts from slides
Read bar heights carefully and check them against the slide's stated total (the 2024 sum matched ₹4,36,061).
When a later year gives only percentages, plot shares, not rupees, and say so on the chart. Users preferred a
single grouped bar chart (one colour per year) over small multiples, and one dumbbell chart with a headline
("The chanda is spreading out: top 3 hostels 49% → 35%") as the discussion slide. Missing categories are a
data gap, not a zero — footnote them.

## Standalone map (one HTML file)
Data and logo inlined; Street | Satellite and Circles | Heatmap pills (Leaflet.heat, sqrt weights);
circle radius ∝ sqrt(amount); zero-amount buildings dashed; top-N list that flies to a building; register
baked in for a "+ Missing" overlay with CSV export; ⓘ Sources & credits panel.
