function draw_box(ax, x, y, z, dx, dy, dz, color, label_text, label_dz, font_size)
%DRAW_BOX Dibuja una caja 3D con etiqueta. Compartida por plano.m y rio-limpieza.m.
%   Esta en su propio archivo porque Octave no acepta funciones locales al final de
%   un script (MATLAB R2016b+ si). Asi los dos scripts corren en MATLAB y en Octave.
%   label_dz (altura de la etiqueta sobre la caja, default 0.8) y font_size
%   (default 8) son opcionales.
if nargin < 10, label_dz = 0.8; end
if nargin < 11, font_size = 8; end
vertices = [x y z; x+dx y z; x+dx y+dy z; x y+dy z; ...
            x y z+dz; x+dx y z+dz; x+dx y+dy z+dz; x y+dy z+dz];
faces = [1 2 6 5; 2 3 7 6; 3 4 8 7; 4 1 5 8; 1 2 3 4; 5 6 7 8];
patch('Parent', ax, 'Vertices', vertices, 'Faces', faces, ...
      'FaceColor', color, 'EdgeColor', 'w', 'FaceAlpha', 0.7);
if ~isempty(label_text)
    text(ax, x + dx/2, y + dy/2, z + dz + label_dz, label_text, ...
         'Color', 'w', 'FontWeight', 'bold', 'HorizontalAlignment', 'center', 'FontSize', font_size);
end
end
