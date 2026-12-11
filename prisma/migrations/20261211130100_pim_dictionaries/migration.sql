BEGIN;

-- Reference vocabulary only. No catalog products are assigned by this migration.
INSERT INTO public.product_type (code, label) VALUES
    ('ACRYLIC_PAINT', 'Pintura acrílica'),
    ('OIL_PAINT', 'Pintura al óleo'),
    ('WATERCOLOR_PAINT', 'Acuarela'),
    ('PAINT_MARKER', 'Rotulador de pintura'),
    ('DRAWING_MARKER', 'Rotulador de dibujo'),
    ('BRUSH', 'Pincel'),
    ('ART_PAPER', 'Papel artístico'),
    ('MEDIUM', 'Médium'),
    ('VARNISH', 'Barniz'),
    ('SOLVENT', 'Disolvente'),
    ('PALETTE_KNIFE', 'Espátula'),
    ('PALETTE', 'Paleta'),
    ('BRUSH_CLEANER', 'Limpiador de pinceles'),
    ('ERASER', 'Goma'),
    ('SHARPENER', 'Afilalápices'),
    ('BLENDING_STUMP', 'Difumino'),
    ('PENCIL', 'Lápiz'),
    ('PAINTING_SUPPORT', 'Soporte de pintura')
ON CONFLICT (code) DO NOTHING;

INSERT INTO public.technique (code, label) VALUES
    ('ACRYLIC', 'Acrílico'),
    ('OIL', 'Óleo'),
    ('WATERCOLOR', 'Acuarela'),
    ('GOUACHE', 'Gouache'),
    ('DRAWING', 'Dibujo'),
    ('ILLUSTRATION', 'Ilustración'),
    ('MIXED_MEDIA', 'Técnica mixta')
ON CONFLICT (code) DO NOTHING;

INSERT INTO public.color_family (code, label) VALUES
    ('WHITE', 'Blanco'),
    ('YELLOW', 'Amarillo'),
    ('ORANGE', 'Naranja'),
    ('RED', 'Rojo'),
    ('PINK', 'Rosa'),
    ('PURPLE', 'Violeta'),
    ('BLUE', 'Azul'),
    ('GREEN', 'Verde'),
    ('BROWN', 'Marrón'),
    ('GRAY', 'Gris'),
    ('BLACK', 'Negro')
ON CONFLICT (code) DO NOTHING;

INSERT INTO public.attribute_definition (code, label, kind, magnitude, canonical_unit, erp_basis) VALUES
    ('volume', 'Volumen', 'DECIMAL', 'VOLUME', 'ml', 'FORMAT'),
    ('net_mass', 'Masa neta', 'DECIMAL', 'MASS', 'g', NULL),
    ('container_type', 'Envase', 'ENUM_ONE', NULL, NULL, NULL),
    ('unit_count', 'Unidades del surtido', 'INTEGER', NULL, NULL, NULL),
    ('unit_volume', 'Volumen por unidad', 'DECIMAL', 'VOLUME', 'ml', NULL),
    ('assortment', 'Surtido', 'TEXT', NULL, NULL, NULL),
    ('pigments', 'Pigmentos', 'TEXT_LIST', NULL, NULL, NULL),
    ('opacity', 'Opacidad', 'ENUM_ONE', NULL, NULL, NULL),
    ('lightfastness', 'Resistencia a la luz y escala', 'TEXT', NULL, NULL, NULL),
    ('binder', 'Aglutinantes', 'ENUM_MANY', NULL, NULL, NULL),
    ('viscosity', 'Viscosidad', 'ENUM_ONE', NULL, NULL, NULL),
    ('granulation', 'Granulación', 'BOOLEAN', NULL, NULL, NULL),
    ('finish', 'Acabado', 'ENUM_ONE', NULL, NULL, NULL),
    ('paper_weight', 'Gramaje', 'DECIMAL', 'AREAL_DENSITY', 'g/m²', NULL),
    ('paper_size', 'Formato nominal del papel', 'ENUM_ONE', NULL, NULL, 'FORMAT'),
    ('sheet_count', 'Número de hojas', 'INTEGER', NULL, NULL, NULL),
    ('orientation', 'Orientación', 'ENUM_ONE', NULL, NULL, NULL),
    ('cotton_content', 'Contenido de algodón', 'DECIMAL', 'MASS_FRACTION', '%', NULL),
    ('paper_grain', 'Grano del papel', 'ENUM_ONE', NULL, NULL, NULL),
    ('binding', 'Encuadernación', 'ENUM_ONE', NULL, NULL, NULL),
    ('brush_shape', 'Forma del pincel', 'ENUM_ONE', NULL, NULL, NULL),
    ('brush_fiber', 'Fibra del pincel', 'ENUM_ONE', NULL, NULL, NULL),
    ('brush_size', 'Talla nominal del pincel', 'TEXT', NULL, NULL, 'SIZE_CODE'),
    ('handle_length_class', 'Longitud nominal del mango', 'ENUM_ONE', NULL, NULL, NULL),
    ('bristle_width', 'Anchura del pelo', 'DECIMAL', 'LENGTH', 'mm', NULL),
    ('tip_shape', 'Forma de punta', 'ENUM_ONE', NULL, NULL, NULL),
    ('tip_size', 'Calibre nominal', 'TEXT', NULL, NULL, NULL),
    ('stroke_width', 'Anchura de trazo', 'NUMERIC_INTERVAL', 'LENGTH', 'mm', NULL),
    ('pencil_hardness', 'Dureza nominal del lápiz', 'TEXT', NULL, NULL, NULL),
    ('support_format', 'Formato nominal del soporte', 'TEXT', NULL, NULL, 'FORMAT'),
    ('support_material', 'Material del soporte', 'ENUM_ONE', NULL, NULL, NULL),
    ('support_length', 'Longitud del soporte', 'DECIMAL', 'LENGTH', 'mm', NULL),
    ('support_width', 'Anchura del soporte', 'DECIMAL', 'LENGTH', 'mm', NULL),
    ('material', 'Materiales', 'ENUM_MANY', NULL, NULL, NULL),
    ('blade_shape', 'Forma de la pala', 'ENUM_ONE', NULL, NULL, NULL),
    ('blade_length', 'Longitud de la pala', 'DECIMAL', 'LENGTH', 'mm', NULL),
    ('blade_width', 'Anchura de la pala', 'DECIMAL', 'LENGTH', 'mm', NULL),
    ('function', 'Función', 'TEXT', NULL, NULL, NULL),
    ('model_code', 'Código de modelo', 'TEXT', NULL, NULL, NULL)
ON CONFLICT (code) DO NOTHING;

WITH seeds (definition_code, code, label, aliases) AS (
    VALUES
    ('container_type', 'TUBE', 'Tubo', ARRAY[]::text[]),
    ('container_type', 'JAR', 'Bote', ARRAY[]::text[]),
    ('container_type', 'BOTTLE', 'Frasco', ARRAY[]::text[]),
    ('container_type', 'PAN', 'Godet', ARRAY[]::text[]),
    ('container_type', 'HALF_PAN', 'Medio godet', ARRAY[]::text[]),
    ('opacity', 'TRANSPARENT', 'Transparente', ARRAY[]::text[]),
    ('opacity', 'SEMI_TRANSPARENT', 'Semitransparente', ARRAY[]::text[]),
    ('opacity', 'OPAQUE', 'Opaco', ARRAY[]::text[]),
    ('binder', 'ACRYLIC', 'Acrílico', ARRAY[]::text[]),
    ('binder', 'OIL', 'Aceite', ARRAY[]::text[]),
    ('binder', 'GUM_ARABIC', 'Goma arábiga', ARRAY[]::text[]),
    ('viscosity', 'FLUID', 'Fluida', ARRAY[]::text[]),
    ('viscosity', 'HEAVY', 'Densa', ARRAY[]::text[]),
    ('finish', 'MATTE', 'Mate', ARRAY['Matt', 'Matte']::text[]),
    ('finish', 'SATIN', 'Satinado', ARRAY[]::text[]),
    ('finish', 'GLOSS', 'Brillante', ARRAY[]::text[]),
    ('paper_size', 'A2', 'A2', ARRAY[]::text[]),
    ('paper_size', 'A3', 'A3', ARRAY[]::text[]),
    ('paper_size', 'A4', 'A4', ARRAY[]::text[]),
    ('paper_size', 'A5', 'A5', ARRAY[]::text[]),
    ('orientation', 'PORTRAIT', 'Vertical', ARRAY['VERT']::text[]),
    ('orientation', 'LANDSCAPE', 'Horizontal', ARRAY['HORZ']::text[]),
    ('paper_grain', 'FINE', 'Fino', ARRAY[]::text[]),
    ('paper_grain', 'MEDIUM', 'Medio', ARRAY[]::text[]),
    ('paper_grain', 'COARSE', 'Grueso', ARRAY[]::text[]),
    ('binding', 'GLUED', 'Encolado', ARRAY[]::text[]),
    ('binding', 'SPIRAL', 'Espiral', ARRAY[]::text[]),
    ('brush_shape', 'ROUND', 'Redondo', ARRAY[]::text[]),
    ('brush_shape', 'FLAT', 'Plano', ARRAY[]::text[]),
    ('brush_shape', 'FILBERT', 'Lengua de gato', ARRAY[]::text[]),
    ('brush_fiber', 'SYNTHETIC', 'Sintética', ARRAY[]::text[]),
    ('brush_fiber', 'NATURAL', 'Natural', ARRAY[]::text[]),
    ('handle_length_class', 'SHORT', 'Corto', ARRAY[]::text[]),
    ('handle_length_class', 'LONG', 'Largo', ARRAY[]::text[]),
    ('tip_shape', 'ROUND', 'Redonda', ARRAY[]::text[]),
    ('tip_shape', 'CHISEL', 'Biselada', ARRAY[]::text[]),
    ('tip_shape', 'BRUSH', 'Pincel', ARRAY[]::text[]),
    ('support_material', 'CANVAS', 'Tela', ARRAY[]::text[]),
    ('support_material', 'PAPER', 'Papel', ARRAY[]::text[]),
    ('support_material', 'WOOD', 'Madera', ARRAY[]::text[]),
    ('material', 'METAL', 'Metal', ARRAY[]::text[]),
    ('material', 'PLASTIC', 'Plástico', ARRAY[]::text[]),
    ('material', 'WOOD', 'Madera', ARRAY[]::text[]),
    ('material', 'PAPER', 'Papel', ARRAY[]::text[]),
    ('blade_shape', 'STRAIGHT', 'Recta', ARRAY[]::text[]),
    ('blade_shape', 'ANGLED', 'Acodada', ARRAY[]::text[])
)
INSERT INTO public.attribute_option (definition_id, kind, code, label, aliases)
SELECT definition.id, definition.kind, seeds.code, seeds.label, seeds.aliases
FROM seeds JOIN public.attribute_definition AS definition ON definition.code = seeds.definition_code
ON CONFLICT (definition_id, code) DO NOTHING;

WITH seeds (type_codes, attribute_codes, priority) AS (
    VALUES
    ('ACRYLIC_PAINT OIL_PAINT WATERCOLOR_PAINT PAINT_MARKER DRAWING_MARKER BRUSH ART_PAPER MEDIUM VARNISH SOLVENT PALETTE_KNIFE PALETTE BRUSH_CLEANER ERASER SHARPENER BLENDING_STUMP PENCIL PAINTING_SUPPORT', 'unit_count assortment', 10),
    ('ACRYLIC_PAINT OIL_PAINT WATERCOLOR_PAINT', 'volume net_mass container_type unit_volume pigments opacity lightfastness binder viscosity finish', 30),
    ('WATERCOLOR_PAINT', 'granulation', 30),
    ('PAINT_MARKER DRAWING_MARKER', 'tip_shape tip_size stroke_width model_code', 30),
    ('BRUSH', 'brush_shape brush_fiber brush_size handle_length_class bristle_width model_code', 30),
    ('ART_PAPER', 'paper_weight paper_size sheet_count orientation cotton_content paper_grain binding', 30),
    ('MEDIUM VARNISH SOLVENT BRUSH_CLEANER', 'volume net_mass container_type unit_volume finish function', 30),
    ('PALETTE_KNIFE', 'material model_code blade_shape blade_length blade_width', 30),
    ('PALETTE ERASER SHARPENER BLENDING_STUMP', 'material model_code function', 30),
    ('PENCIL', 'pencil_hardness model_code', 30),
    ('PAINTING_SUPPORT', 'support_format support_material support_length support_width paper_weight sheet_count', 30)
)
INSERT INTO public.product_type_attribute (product_type_id, definition_id, priority)
SELECT type.id, definition.id, seeds.priority
FROM seeds
JOIN public.product_type AS type ON type.code = ANY (string_to_array(seeds.type_codes, ' '))
JOIN public.attribute_definition AS definition ON definition.code = ANY (string_to_array(seeds.attribute_codes, ' '))
ON CONFLICT (product_type_id, definition_id) DO NOTHING;

COMMIT;
